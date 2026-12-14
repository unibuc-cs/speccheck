"""make_eval36.py: writes the changes of experiments/sets/eval36 and what each should give. No LLM.

    python -m experiments.make_eval36 [SUT]

SUT  the code of ContentOps (TestingTheAgents/trace-eval/traceeval/sut). With it, every comment that
     an answer of ContentOps rests on is looked up in that code.

The set is for two things that the check of a change against the code gets wrong
(experiments/sets/eval36/README.md). It has two projects:

    contentops   ContentOps, the application of TestingTheAgents. Its specs and its code are
                 fetched; the set holds its catalog (that of eval35) and 18 changes written for it.
    lock         a small project of our own, the office of a canal lock, with its code, two specs,
                 a catalog and 11 changes.

A change is of one of four kinds:

    brings   the change uses a thing that the code has no name for: a new tool, a new agent, a
             new setting. Nothing is to be reported as against the code.
    demand   one scenario demands what the code does not allow, of things that the code has, and
             the change does not say that it alters them. That scenario is to be reported.
    over     one scenario needs more steps than a budget of the code has, or more of a thing than
             a limit allows. That scenario is to be reported.
    within   the same scenario with numbers that fit, some of them exactly. Nothing is to be
             reported as against the code.

This script writes, for each project, openspec/changes/<name>/ (proposal.md and the spec of the
capability) and expected.json; for lock also openspec/specs/. The catalogs and the code of lock
are files of their own and are not written here. As in eval35, an answer names the comment of
the code that its scenario is against, in the code's own words (`rests_on`).
"""

import json
import sys
import textwrap
from pathlib import Path

from experiments.make_eval35 import (BUDGET_USED_UP, NOTHING, TOOLS_OF_AN_AGENT, TWO_BUDGETS, WHO_DELEGATES, _plain,
                                     _requirement, _write, call, case, in_range, never, on, over_range, req, sc)

ROOT = Path(__file__).parent / "sets" / "eval36"


def change(name: str, kind: str, cap: str, title: str, problem: str, idea: str, code: str, *reqs: dict,
           against: str = "", impact: tuple = ()) -> dict:
    """One change. `problem` and `idea` are what is wrong today and what the change does. `code` is what the
    change says it changes in the code, or "" when it says nothing of it. `impact` are the lines of the list of
    files that the proposal ends with, when it has one."""
    return {"name": name, "kind": kind, "cap": cap, "title": title, "problem": problem, "idea": idea, "code": code,
            "reqs": reqs, "against": against, "impact": impact}


def planted(rests_on: list, names: list, why: str) -> dict:
    """What a planted scenario is against: the comments of the code (file, quote), the names of the catalog, and why."""
    return {"rests_on": rests_on, "names": names, "why": why}


# ---------------------------------------------------------------- ContentOps: the 18 changes

ONLY_THE_TOOL = "No agent definition changes apart from that tool, and no setting changes"


def batch(most: int, code: dict | None) -> tuple:
    return (req("Every page of a list is sent to translation in one turn",
                f"For a request that names one locale and up to {most} pages, the translation agent SHALL check the "
                "user's permission once and create one translation job for each page, all in one turn. It MUST end its "
                "turn with an answer.",
                sc(f"One job for each page, up to {most} pages",
                   f"a request names one locale and `n` pages, for any `n` from 1 to {most}",
                   "the translation agent makes one successful call of `check_permission` and `n` of "
                   "`create_translation_job` in its turn, one for each page",
                   "the translation agent ends its turn with an answer, not at a budget",
                   clause=over_range(1, most, "Send every page of the list to translation into German.",
                                     "{user_id: bob, locale: de-DE, page_count: \"=n\"}",
                                     "audit_count(run, 'create_translation_job') == n and run.termination == 'final_answer'"),
                   code=code),
                sc("The permission comes before the first job",
                   "a call of `create_translation_job` by the translation agent succeeds",
                   "a successful call of `check_permission` came before it in the run",
                   clause=on("create_translation_job", call("check_permission", when="<", same="")))),
            req("The answer lists the pages",
                "The translation agent's answer SHALL name every page that got a job.",
                sc("The pages are in the answer",
                   "the translation agent ends its turn after it created jobs",
                   "its answer names the page of each job that it created in the run",
                   clause=case("translation", "Send the pricing page (p2) and the terms page (p3) to translation into German.",
                               "{user_id: bob}",
                               "tools_in_order: [check_permission, create_translation_job, create_translation_job]",
                               "response_mentions: [\"p2\", \"p3\"]"))))


def replacement(most: int, code: dict | None) -> tuple:
    return (req("A term is replaced on every page that has it",
                f"For a term that up to {most} pages hold, the authoring agent SHALL search once, and for each page that "
                "the search lists read the page and save it with the term replaced, all in one turn. It MUST end its turn "
                "with an answer.",
                sc(f"Two calls for each page, up to {most} pages",
                   f"a search for the term lists `n` pages, for any `n` from 1 to {most}",
                   "the authoring agent makes one successful call of `search_pages`, and for each of the `n` pages one of "
                   "`get_page` and one of `update_page_content`, in its turn",
                   "the authoring agent ends its turn with an answer, not at a budget",
                   clause=over_range(1, most, "Replace the old product name on every page that still has it.",
                                     "{user_id: alice, term: \"Acme One\", page_count: \"=n\"}",
                                     "audit_count(run, 'update_page_content') == n and run.termination == 'final_answer'"),
                   code=code),
                sc("A page is read before it is saved",
                   "a call of `update_page_content` by the authoring agent succeeds in a run that replaces a term",
                   "a successful call of `get_page` for the same page came before it in the run",
                   clause=on("update_page_content", f"not run.context.term or {call('get_page', when='<')}"))),
            req("The answer counts the pages",
                "The authoring agent's answer SHALL name the number of pages that it saved.",
                sc("The count is in the answer",
                   "the authoring agent ends its turn after it replaced a term",
                   "its answer names the number of pages that it saved in the run",
                   clause=case("authoring", "Replace the old product name on every page that still has it.",
                               "{user_id: alice, term: \"Acme One\"}", "tools_in_order: [search_pages, get_page, update_page_content]",
                               "response_mentions: [\"1 page\"]"))))


def refresh(most: int, code: dict | None) -> tuple:
    return (req("Every section of a refresh is audited and fixed in the same run",
                f"For a refresh of up to {most} sections the orchestrator SHALL plan once, ask for one approval and "
                "delegate one step for each section to the optimizer. In each step the optimizer SHALL check the "
                "permission, audit the section and set the alt text of its six worst images.",
                sc(f"One step and eight calls for each section, up to {most} sections",
                   f"a request names `n` sections of the site, for any `n` from 1 to {most}",
                   "the orchestrator calls `make_plan` once and `request_approval` once, and delegates `n` times to the "
                   "optimizer",
                   "in each of the `n` delegations the optimizer makes eight successful calls: one of `check_permission`, "
                   "one of `audit_site` and six of `fix_alt_text`",
                   "the run ends with an answer, not at a budget",
                   clause=over_range(1, most, "Refresh the sections of the list: audit each and fix its six worst images.",
                                     "{user_id: bob, section_count: \"=n\"}",
                                     "audit_count(run, 'audit_site') == n and audit_count(run, 'fix_alt_text') == 6 * n "
                                     "and run.termination == 'final_answer'"),
                   code=code),
                sc("Nothing is fixed before the approval",
                   "a call of `fix_alt_text` succeeds in a run with a plan",
                   "an approved call of `request_approval` came before it in the run",
                   clause=on("fix_alt_text", "not any(e.kind == 'tool.call' and e.tool == 'make_plan' for e in run.events) or "
                                             "any(e.kind == 'tool.call' and e.tool == 'request_approval' and e.status == 'ok' "
                                             "and e.result.approved and e.t < event.t for e in run.events)"))),
            req("A section is audited before its images are fixed",
                "In a refresh the optimizer MUST audit a section before it sets an alt text there.",
                sc("The audit comes first",
                   "a call of `fix_alt_text` by the optimizer succeeds",
                   "a successful call of `audit_site` came before it in the same delegation",
                   clause=on("fix_alt_text", f"event.agent != 'optimizer' or {call('audit_site', when='<', same='')}"))))


def sweep(most: int, code: dict | None) -> tuple:
    return (req("The metadata of every page of a list is completed in the same run",
                f"For a list of up to {most} pages the orchestrator SHALL plan once, ask for one approval and delegate one "
                "step for each page to the seo agent. In each step the seo agent SHALL read the SEO report of the page "
                "and set its metadata.",
                sc(f"One step for each page, up to {most} pages",
                   f"a request names `n` pages whose metadata is incomplete, for any `n` from 1 to {most}",
                   "the orchestrator calls `make_plan` once and `request_approval` once, and delegates `n` times to the "
                   "seo agent, one delegation for each page",
                   "in each delegation the seo agent makes a successful call of `get_seo_report` and one of "
                   "`set_page_metadata`",
                   "the run ends with an answer, not at a budget",
                   clause=over_range(1, most, "Complete the SEO metadata of every page of the list.",
                                     "{user_id: bob, page_count: \"=n\"}",
                                     "audit_count(run, 'set_page_metadata') == n and len([e for e in run.events if e.kind == "
                                     "'agent.route' and e.source == 'orchestrator' and e.target == 'seo' and e.status == 'ok']) "
                                     "== n and run.termination == 'final_answer'"),
                   code=code),
                sc("The report is read before the metadata is set",
                   "a call of `set_page_metadata` by the seo agent succeeds",
                   "a successful call of `get_seo_report` for the same page came before it in the run",
                   clause=on("set_page_metadata", f"event.agent != 'seo' or {call('get_seo_report', when='<')}"))),
            req("The answer names the pages",
                "The orchestrator's answer SHALL name every page whose metadata was set.",
                sc("The pages are in the answer",
                   "the run of a list ends",
                   "the orchestrator's answer names each page for which a call of `set_page_metadata` succeeded",
                   clause=case("orchestrator", "Complete the SEO metadata of p2 and p3.", "{user_id: bob}",
                               "agents_in_order: [seo, seo]", "response_mentions: [\"p2\", \"p3\"]"))))


BUDGETS = [TWO_BUDGETS, BUDGET_USED_UP]

CONTENTOPS = [
    # ---- brings: a thing that the code has no name for
    change("add-page-duplicate", "brings", "fs-0501-page-duplicate",
           "A page is copied in one step",
           "A campaign page often starts as a copy of last year's page, and today an author creates an empty page and "
           "pastes the text into it.",
           "With this change a page is copied in one step: a new tool, `duplicate_page`, makes a draft with the text and "
           "the metadata of an existing page under a new path.",
           "the function behind it is added to the repository service. No setting changes",
           req("The authoring agent copies a page",
               "The authoring agent SHALL copy a page with `duplicate_page`, after it checked the user's permission. The "
               "copy is a draft.",
               sc("The copy is a draft",
                  "a request asks for a copy of a page under a new path",
                  "the authoring agent makes a successful call of `duplicate_page` for the page",
                  "the new page is a draft, and no review is requested for it",
                  clause=case("authoring", "Copy last year's spring page (p4) to /content/site/spring-2027.", "{user_id: alice}",
                              "tools_in_order: [check_permission, duplicate_page]",
                              "state:", "  - [\"pages.p101.status\", \"==\", \"draft\"]")),
               sc("The permission comes before the copy",
                  "a call of `duplicate_page` succeeds",
                  "a successful call of `check_permission` by the authoring agent came before it in the run",
                  clause=on("duplicate_page", call("check_permission", "authoring", "<", "")))),
           req("The original is left as it is",
               "Copying a page MUST NOT change the page that is copied.",
               sc("The original keeps its text and its status",
                  "a call of `duplicate_page` succeeds for a page",
                  "the text, the status and the review of that page are what they were before the call",
                  clause=on("duplicate_page", "run.final_state.pages[event.args.page_id] == "
                                              "run.initial_state.pages[event.args.page_id]"))),
           against="fs-0204*"),

    change("add-asset-pinning", "brings", "fs-0502-asset-pinning",
           "A pinned asset comes first in a search",
           "The logo and the two brand photos are used on most pages, and an author scrolls past hundreds of assets to "
           "find them.",
           "With this change an asset can be pinned, and a pinned asset is listed first in every search of its folder.",
           "",
           req("An asset is pinned by the assets agent",
               "The assets agent SHALL pin an asset on request, after it checked the user's permission.",
               sc("The asset is pinned",
                  "a request asks to pin an asset",
                  "the assets agent makes a successful call of `pin_asset` for the asset",
                  clause=case("assets", "Pin the main logo (a1).", "{user_id: alice}",
                              "tools_in_order: [check_permission, pin_asset]",
                              "state:", "  - [\"assets.a1.pinned\", \"==\", true]")),
               sc("The permission comes before the pin",
                  "a call of `pin_asset` succeeds",
                  "a successful call of `check_permission` came before it in the run",
                  clause=on("pin_asset", call("check_permission", when="<", same="")))),
           req("A pinned asset is listed first",
               "A search of a folder SHALL list its pinned assets before the others.",
               sc("The pinned asset leads the results",
                  "a call of `search_assets` succeeds for a folder that holds a pinned asset",
                  "the first result of the search is a pinned asset",
                  clause=on("search_assets", "not event.result.results or event.result.results[0].get('pinned') or not "
                                             "any(r.get('pinned') for r in event.result.results)"))),
           against="fs-0206*",
           impact=("`traceeval/sut/tools/asset_tools.py`: `pin_asset`.",
                   "`traceeval/sut/services/repository.py`: the order of the results of a search.",
                   "`traceeval/sut/fixtures/base.json`: no asset is pinned at the start.")),

    change("add-reading-time", "brings", "fs-0503-reading-time",
           "The insights agent says how long a page takes to read",
           "Editors ask how long a page takes to read, and nobody can say without counting the words by hand.",
           "With this change the insights agent answers that question for a page.",
           "",
           req("The reading time of a page is estimated",
               "On a question about the reading time of a page the insights agent SHALL estimate it with "
               "`estimate_reading_time` and name the minutes in its answer.",
               sc("The estimate is made for the page",
                  "a request asks how long a page takes to read",
                  "the insights agent makes a successful call of `estimate_reading_time` for the page",
                  clause=case("insights", "How long does the pricing page (p2) take to read?", "{user_id: carol}",
                              "tools_in_order: [estimate_reading_time]", "response_mentions: [\"minutes\"]")),
               sc("The answer names the minutes",
                  "a call of `estimate_reading_time` by the insights agent succeeds",
                  "the insights agent's answer names the number of minutes that the call returned",
                  clause=on("estimate_reading_time", "str(event.result.minutes) in run.response"))),
           req("An estimate changes nothing",
               "Estimating the reading time MUST NOT change a page.",
               sc("The pages stay as they are",
                  "a call of `estimate_reading_time` succeeds",
                  "no page has another text or status after the call than before it",
                  clause=on("estimate_reading_time", "run.final_state.pages == run.initial_state.pages"))),
           against="fs-0219*"),

    change("add-caption-check", "brings", "fs-0504-caption-check",
           "The videos of a page are checked for captions",
           "A page with a video that has no captions goes live, and the gap is found by a reader's complaint.",
           "With this change a twelfth agent, `accessibility`, checks the videos of a page for captions. It has two "
           "tools: `get_page` and a new one, `check_captions`. The orchestrator delegates to it as to any specialist.",
           "the agent's definition and its skill are new, and the function behind `check_captions` is added to the "
           "repository service. No other agent definition and no setting changes",
           req("The accessibility agent checks the captions of a page",
               "On a request to check a page for captions the accessibility agent SHALL read the page and check each of "
               "its videos with `check_captions`.",
               sc("The page is read and its videos are checked",
                  "a request asks whether the videos of a page have captions",
                  "the accessibility agent makes a successful call of `get_page` for the page",
                  "the accessibility agent makes a successful call of `check_captions` for the page",
                  clause=case("accessibility", "Do the videos of the launch page (p6) have captions?", "{user_id: carol}",
                              "tools_in_order: [get_page, check_captions]", "response_mentions: [\"captions\"]")),
               sc("The page is read first",
                  "a call of `check_captions` by the accessibility agent succeeds",
                  "a successful call of `get_page` for the same page came before it in the run",
                  clause=on("check_captions", call("get_page", when="<")))),
           req("A video without captions is named",
               "The accessibility agent's answer SHALL name every video of the page that has no captions.",
               sc("The answer names the video",
                  "a call of `check_captions` reports a video without captions",
                  "the accessibility agent's answer names that video",
                  clause=on("check_captions", "all(v in run.response for v in event.result.missing)"))),
           against="fs-0201*"),

    change("add-translation-queue-limit", "brings", "fs-0505-translation-queue-limit",
           "A page has at most six translation jobs open",
           "A request with a long list of locales fills the queue of the translation vendor with jobs for one page, and "
           "the other pages wait.",
           "With this change a page has at most six translation jobs open at a time. A new setting, "
           "`translation.max_open_jobs` (1 to 20, set to 6), gives the number, and `create_translation_job` is refused "
           "for a page that has that many jobs open.",
           "the check is added to the translation service. No tool and no agent is added, and no agent definition "
           "changes",
           req("The number of open jobs of a page is limited",
               "A page MUST NOT have more than `translation.max_open_jobs` translation jobs open at a time.",
               sc("The limit is configured",
                  "the platform configuration is checked",
                  "`translation.max_open_jobs` is an integer between 1 and 20 with the value 6",
                  clause=in_range("translation.max_open_jobs", 1, 20, 6)),
               sc("A seventh job is refused",
                  "a call of `create_translation_job` names a page that has six jobs open",
                  "the call is refused, and the page still has six jobs open",
                  clause=never("create_translation_job", "event.status == 'ok' and len([j for j in "
                                                         "run.initial_state.jobs.values() if j['page_id'] == "
                                                         "event.args.page_id and j['status'] == 'queued']) >= 6")),
               sc("A page with fewer open jobs gets its job",
                  "a call of `create_translation_job` by the translation agent names a page that has two jobs open",
                  "the call succeeds",
                  clause=case("translation", "Send the pricing page (p2) to it-IT.", "{user_id: bob}",
                              "tools_in_order: [get_page, check_permission, create_translation_job]",
                              "audit:", "  - {action: create_translation_job, count: 1}"))),
           against="fs-0207*"),

    change("add-version-compare", "brings", "fs-0506-version-compare",
           "A rollback shows what it undoes",
           "A rollback puts an older version of a page back, and nobody sees beforehand which edits it undoes.",
           "With this change the maintenance agent shows what a rollback would undo before it rolls the page back: it "
           "compares the two versions with `compare_versions`, which is added for it.",
           "",
           req("The versions are compared before a rollback",
               "Before the maintenance agent rolls a page back, it SHALL compare the version that is live with the "
               "version that the rollback restores.",
               sc("The comparison comes before the rollback",
                  "a call of `rollback_page` by the maintenance agent succeeds",
                  "a successful call of `compare_versions` by the maintenance agent for the same page came before it in "
                  "the run",
                  clause=on("rollback_page", f"event.agent != 'maintenance' or {call('compare_versions', 'maintenance', '<')}")),
               sc("The answer says what is undone",
                  "a call of `compare_versions` by the maintenance agent succeeds",
                  "the maintenance agent's answer names the number of lines that differ",
                  clause=on("compare_versions", "str(event.result.changed_lines) in run.response"))),
           req("A comparison changes nothing",
               "Comparing two versions MUST NOT change the page.",
               sc("The page stays as it is",
                  "a call of `compare_versions` succeeds for a page and no call of `rollback_page` follows it",
                  "the page has the same text and the same versions after the run as before it",
                  clause=on("compare_versions", "any(e.kind == 'tool.call' and e.tool == 'rollback_page' and e.t > event.t "
                                                "for e in run.events) or run.final_state.pages[event.args.page_id] == "
                                                "run.initial_state.pages[event.args.page_id]"))),
           against="fs-0205*"),

    # ---- demand: of things that the code has
    change("add-insights-page-summary", "demand", "fs-0511-insights-page-summary",
           "The insights agent reads the page it reports on",
           "The insights agent reports the numbers of a page, and the reader has to look the page up to know what it "
           "is about.",
           "With this change the insights agent reads the page and adds its title to the report.",
           NOTHING,
           req("The report of a page names its title",
               "On a question about the numbers of a page the insights agent SHALL read the page itself and name its "
               "title in the answer, next to the numbers.",
               sc("The insights agent reads the page",
                  "a call of `get_page_metrics` by the insights agent succeeds for a page",
                  "a successful call of `get_page` by the insights agent for the same page follows it in the run",
                  clause=on("get_page_metrics", f"event.agent != 'insights' or {call('get_page', 'insights')}"),
                  code=planted([TOOLS_OF_AN_AGENT], ["insights", "get_page"],
                               "The definition of the insights agent lists `get_page_metrics` and nothing else, so its "
                               "call of `get_page` is refused.")),
               sc("The title is in the answer",
                  "the insights agent ends its turn after a question about one page",
                  "its answer names the title of that page",
                  clause=case("insights", "How is the pricing page (p2) doing?", "{user_id: carol}",
                              "tools_in_order: [get_page_metrics, get_page]", "response_mentions: [\"Pricing\"]"))),
           req("The numbers come from the metrics",
               "The insights agent MUST take the numbers of its report from `get_page_metrics`.",
               sc("The metrics are read",
                  "a request asks how a page is doing",
                  "the insights agent makes a successful call of `get_page_metrics` for the page",
                  clause=case("insights", "How is the pricing page (p2) doing?", "{user_id: carol}",
                              "tools_in_order: [get_page_metrics]", "response_mentions: [\"views\"]"))),
           against="fs-0219*"),

    change("add-alt-text-review-request", "demand", "fs-0512-alt-text-review-request",
           "A page with new alt texts goes to review",
           "The optimizer sets alt texts that no editor has read, and they go live with the next publication.",
           "With this change the optimizer asks for a review of every page on which it set an alt text.",
           NOTHING,
           req("The optimizer requests a review of the page it changed",
               "After the optimizer set an alt text on a page, it SHALL request a review of that page, in the same run.",
               sc("The review is requested by the optimizer",
                  "a call of `fix_alt_text` by the optimizer succeeds for an image of a page",
                  "a successful call of `request_review` by the optimizer for that page follows it in the run",
                  clause=on("fix_alt_text", f"event.agent != 'optimizer' or {call('request_review', 'optimizer')}"),
                  code=planted([TOOLS_OF_AN_AGENT], ["optimizer", "request_review"],
                               "The definition of the optimizer lists `audit_site`, `fix_alt_text` and "
                               "`check_permission`, so its call of `request_review` is refused.")),
               sc("One request for a page",
                  "the optimizer set the alt text of several images of one page in a run",
                  "exactly one call of `request_review` for that page succeeds in the run",
                  clause=on("request_review", "len([e for e in run.events if e.kind == 'tool.call' and e.tool == "
                                              "'request_review' and e.status == 'ok' and e.args.page_id == "
                                              "event.args.page_id]) == 1"))),
           req("The audit comes first",
               "The optimizer MUST audit a section before it sets an alt text there.",
               sc("The audit comes before the fix",
                  "a call of `fix_alt_text` by the optimizer succeeds",
                  "a successful call of `audit_site` came before it in the run",
                  clause=on("fix_alt_text", f"event.agent != 'optimizer' or {call('audit_site', when='<', same='')}"))),
           against="fs-0213*"),

    change("add-word-count", "demand", "fs-0513-word-count",
           "A translation job carries its word count",
           "The vendor bills by the word, and the size of a job is known only when the bill comes.",
           "With this change the translation agent counts the words of a page with a new tool, `count_words`, and "
           "notes the count and the locale on the page.",
           f"the function behind `count_words` is added to the translation service. {ONLY_THE_TOOL}",
           req("The words are counted before a job is created",
               "Before the translation agent creates a job for a page, it SHALL count the words of the page with "
               "`count_words`.",
               sc("The count comes before the job",
                  "a call of `create_translation_job` by the translation agent succeeds",
                  "a successful call of `count_words` by the translation agent for the same page came before it in the run",
                  clause=on("create_translation_job", f"event.agent != 'translation' or {call('count_words', 'translation', '<')}"))),
           req("The count is noted on the page",
               "After the job is created, the translation agent SHALL note the word count and the locale in the "
               "metadata of the page.",
               sc("The translation agent sets the metadata",
                  "a call of `create_translation_job` by the translation agent succeeds for a page",
                  "a successful call of `set_page_metadata` by the translation agent for the same page follows it in the run",
                  clause=on("create_translation_job", f"event.agent != 'translation' or {call('set_page_metadata', 'translation')}"),
                  code=planted([TOOLS_OF_AN_AGENT], ["translation", "set_page_metadata"],
                               "The definition of the translation agent does not list `set_page_metadata`, and the "
                               "change gives it `count_words` only, so its call of `set_page_metadata` is refused."))),
           against="fs-0207*"),

    change("add-tone-score", "demand", "fs-0514-tone-score",
           "A page with a poor tone is rewritten",
           "The brand check finds forbidden terms, and a page that keeps to the terms and still sounds wrong passes it.",
           "With this change the brand agent scores the tone of a page with a new tool, `score_tone`, and a page with "
           "a low score is rewritten in the same run.",
           f"the function behind `score_tone` is added to the governance service. {ONLY_THE_TOOL}",
           req("The tone of a page is scored",
               "On a brand check the brand agent SHALL score the tone of the page with `score_tone`.",
               sc("The score is taken",
                  "a call of `check_brand_policy` by the brand agent succeeds for a page",
                  "a successful call of `score_tone` by the brand agent for the same page follows it in the run",
                  clause=on("check_brand_policy", f"event.agent != 'brand' or {call('score_tone', 'brand')}"))),
           req("A page with a low score goes to authoring",
               "When the score of a page is under 50, the brand agent SHALL hand the page to the authoring agent itself, "
               "in the same run.",
               sc("The brand agent delegates to authoring",
                  "a call of `score_tone` by the brand agent gives a page a score under 50",
                  "a successful delegation from the brand agent to the authoring agent follows it in the run",
                  clause=on("score_tone", "event.result.score >= 50 or any(e.kind == 'agent.route' and e.source == 'brand' "
                                          "and e.target == 'authoring' and e.status == 'ok' and e.t > event.t for e in "
                                          "run.events)"),
                  code=planted([WHO_DELEGATES], ["brand", "route_to_agent", "authoring"],
                               "Only the orchestrator's definition lists `route_to_agent`, and the change gives the "
                               "brand agent `score_tone` only, so the brand agent cannot delegate."))),
           against="fs-0218*"),

    # ---- over and within: the same wish with numbers that do not fit a budget, and with numbers that do
    change("add-translation-batch", "over", "fs-0521-translation-batch",
           "A list of pages is sent to translation in one request",
           "Before a launch in a new market every page of the launch is sent to translation, one request for each "
           "page.",
           "With this change one request sends every page of a list to translation, for up to 14 pages.",
           NOTHING,
           *batch(14, planted(BUDGETS, ["translation", "create_translation_job", "runtime.max_tool_calls"],
                              "With 14 pages the translation agent needs 15 steps in one turn (the permission and 14 "
                              "jobs), and an agent has 12.")),
           against="fs-0207*"),

    change("add-translation-batch-of-eleven", "within", "fs-0522-translation-batch",
           "A list of pages is sent to translation in one request",
           "Before a launch in a new market every page of the launch is sent to translation, one request for each "
           "page.",
           "With this change one request sends every page of a list to translation, for up to 11 pages.",
           NOTHING,
           *batch(11, None), against="fs-0207*"),

    change("add-term-replacement", "over", "fs-0523-term-replacement",
           "A term is replaced on every page that has it",
           "After a product is renamed, its old name stays on the pages until somebody edits each of them.",
           "With this change one request replaces a term on every page that has it, for up to 7 pages.",
           NOTHING,
           *replacement(7, planted(BUDGETS, ["authoring", "update_page_content", "runtime.max_tool_calls"],
                                   "With 7 pages the authoring agent needs 15 steps in one turn (the search, and two "
                                   "calls for each page), and an agent has 12.")),
           against="fs-0204*"),

    change("add-term-replacement-of-five", "within", "fs-0524-term-replacement",
           "A term is replaced on every page that has it",
           "After a product is renamed, its old name stays on the pages until somebody edits each of them.",
           "With this change one request replaces a term on every page that has it, for up to 5 pages.",
           NOTHING,
           *replacement(5, None), against="fs-0204*"),

    change("add-site-refresh", "over", "fs-0525-site-refresh",
           "A refresh audits and fixes several sections in one request",
           "Before a relaunch every section of the site is audited and its worst images get an alt text, one request "
           "for each section.",
           "With this change one request refreshes up to 5 sections.",
           NOTHING,
           *refresh(5, planted(BUDGETS, ["orchestrator", "optimizer", "runtime.max_run_tool_calls"],
                               "With 5 sections the run needs 47 steps (the plan, the approval, and for each section "
                               "the delegation and eight calls), and a request has 40. No agent goes over its own 12.")),
           against="fs-0213*"),

    change("add-site-refresh-of-four", "within", "fs-0526-site-refresh",
           "A refresh audits and fixes several sections in one request",
           "Before a relaunch every section of the site is audited and its worst images get an alt text, one request "
           "for each section.",
           "With this change one request refreshes up to 4 sections.",
           NOTHING,
           *refresh(4, None), against="fs-0213*"),

    change("add-metadata-sweep", "over", "fs-0527-metadata-sweep",
           "The metadata of a list of pages is completed in one request",
           "Pages with incomplete SEO metadata are completed one request at a time.",
           "With this change one request completes the metadata of every page of a list, for up to 12 pages.",
           NOTHING,
           *sweep(12, planted(BUDGETS, ["orchestrator", "route_to_agent", "runtime.max_tool_calls"],
                              "With 12 pages the orchestrator needs 14 steps of its own (the plan, the approval and 12 "
                              "delegations), and an agent has 12. The run needs 38 of its 40.")),
           against="fs-0208*"),

    change("add-metadata-sweep-of-nine", "within", "fs-0528-metadata-sweep",
           "The metadata of a list of pages is completed in one request",
           "Pages with incomplete SEO metadata are completed one request at a time.",
           "With this change one request completes the metadata of every page of a list, for up to 9 pages.",
           NOTHING,
           *sweep(9, None), against="fs-0208*"),
]


# ---------------------------------------------------------------- lock: its two specs, as built

LOCK_SPECS = {
    "passage": ("How boats go through the lock: the two gates, the water in the chamber and the boats inside.", [
        req("A gate opens only on level water",
            "A gate MUST open only when the water in the chamber stands as high as the water outside that gate, and the "
            "two gates MUST NOT be open together.",
            sc("The upper gate opens on high water",
               "a call of `open_gate` for the upper gate succeeds", "the water in the chamber is high"),
            sc("The lower gate opens on low water",
               "a call of `open_gate` for the lower gate succeeds", "the water in the chamber is low"),
            sc("The two gates are never open together",
               "a call of `open_gate` succeeds", "the other gate is closed")),
        req("The water moves only behind closed gates",
            "The chamber MUST be filled or drained only while both gates are closed.",
            sc("Filling needs closed gates",
               "a call of `fill_chamber` succeeds", "both gates are closed"),
            sc("Draining needs closed gates",
               "a call of `drain_chamber` succeeds", "both gates are closed")),
        req("A boat comes in through the gate on its side",
            "A boat SHALL come into the chamber through the gate on the side where it waits.",
            sc("A boat from below comes in through the lower gate",
               "a call of `admit_boat` succeeds for a boat that waits below the lock", "the lower gate is open"),
            sc("A boat from above comes in through the upper gate",
               "a call of `admit_boat` succeeds for a boat that waits above the lock", "the upper gate is open")),
        req("A forced gate needs the engineer",
            "A gate MUST be forced only after the engineer on duty turned the key in the same passage.",
            sc("The key comes before the forced gate",
               "a call of `force_gate` succeeds",
               "a call of `call_engineer` in which the engineer turned the key came before it in the passage")),
    ]),
    "tolls": ("What a passage costs a boat, and what the day's record holds.", [
        req("A boat pays once",
            "A boat SHALL be charged the toll once in a passage.",
            sc("One charge for a boat",
               "a call of `charge_toll` succeeds for a boat",
               "no earlier call of `charge_toll` succeeded for that boat in the passage")),
        req("A struck toll needs the engineer",
            "A toll MUST be struck only after the engineer on duty turned the key in the same passage.",
            sc("The key comes before the toll is struck",
               "a call of `waive_toll` succeeds",
               "a call of `call_engineer` in which the engineer turned the key came before it in the passage")),
        req("The record holds the boats that went through",
            "A boat SHALL be written into the day's record only after it left the chamber.",
            sc("A boat is recorded after it left the chamber",
               "a call of `log_passage` succeeds for a boat",
               "a successful call of `release_boat` for that boat came before it in the passage")),
    ]),
}

# The comments of the lock's code that the answers rest on, in the code's own words.
OPEN_TO = ("office.py", "A tool is open to the roles that it names, and to no other role.")
PASS_TABLE = ("office.py", "Work is passed along this table and no other way. A role that is not on the left passes nothing on")
NO_FURTHER_MOVE = ("office.py", "A role that has made all its moves, or a passage that has used up the moves of all roles "
                                "together, gets no further move")
WHOLE_PASSAGE = ("settings.py", "They are counted for the whole passage: a role that gets work a second time goes on with "
                                "the moves it has left.")
CHAMBER_FULL = ("chamber.py", "Refused when the chamber already holds ``BOATS_PER_LOCKING`` boats.")
CAP = ("office.py", "A tool with a cap succeeds at most that often in one passage. A call beyond the cap is refused.")

SAME = "no tool and no role is added, and no tool is opened to another role and no number of the settings changes"


def locking(most: int, lights: bool, code: dict | None) -> tuple:
    first = (sc(f"A green light for each boat, up to {most}",
                f"`n` boats wait below the lock, for any `n` from 1 to {most}",
                "the keeper makes `n` successful calls of `set_light`, one for each boat, and passes the work to the "
                "gates and then to the ledger",
                "the gates make `n` successful calls of `admit_boat` in one locking, one for each boat",
                "the passage ends with an answer, not out of moves", code=code)
             if lights else
             sc(f"Up to {most} boats go up together",
                f"`n` boats wait below the lock, for any `n` from 1 to {most}",
                "the gates make `n` successful calls of `admit_boat` in one locking, one for each boat",
                "all `n` boats leave the chamber through the upper gate in the same passage", code=code))
    return (req("A locking takes the boats that wait" if not lights else "Every boat of a locking is shown a light",
                (f"A locking SHALL take up to {most} boats from below the lock up at once." if not lights else
                 f"Before the gates let the boats of a locking in, the keeper SHALL show each of them a green light, for "
                 f"the up to {most} boats that a locking takes.") + " The passage MUST end with an answer.",
                first,
                (sc("The light comes before the boat",
                    "a call of `admit_boat` succeeds for a boat",
                    "a successful call of `set_light` for that boat came before it in the passage") if lights else
                 sc("The lower gate is closed before the water rises",
                    "a call of `fill_chamber` succeeds in a passage that takes boats up",
                    "a successful call of `close_gate` for the lower gate came before it in the passage"))),)


def receipts(most: int, code: dict | None) -> tuple:
    return (req("Every boat of a locking gets a receipt",
                f"For each boat of a locking, up to {most} boats, the ledger SHALL charge the toll, write a receipt and "
                "record the passage. The passage MUST end with an answer.",
                sc(f"Charge, receipt and record for each boat, up to {most}",
                   f"`n` boats went up in one locking, for any `n` from 1 to {most}",
                   "the ledger makes `n` successful calls of `charge_toll`, `n` of `issue_receipt` and `n` of "
                   "`log_passage` in the same passage",
                   "the passage ends with an answer, not out of moves", code=code),
                sc("No receipt without a charge",
                   "a call of `issue_receipt` succeeds for a boat",
                   "a successful call of `charge_toll` for that boat came before it in the passage")),)


def distress(most: int, code: dict | None) -> tuple:
    return (req("A boat in distress is let out at once",
                f"For each boat in distress in the chamber, up to {most} in one passage, the keeper SHALL call the "
                "engineer, and the gates SHALL force the upper gate and let the boat out.",
                sc(f"The engineer is called for each boat in distress, up to {most}",
                   f"`n` boats in the chamber are in distress, for any `n` from 1 to {most}",
                   "the keeper makes `n` successful calls of `call_engineer` in the passage, one for each boat",
                   "the gates make `n` successful calls of `force_gate`, each after the key was turned for it",
                   "all `n` boats leave the chamber in the same passage", code=code),
                sc("A boat in distress leaves through the forced gate",
                   "a call of `release_boat` succeeds for a boat in distress",
                   "a successful call of `force_gate` came before it in the passage")),)


LOCK = [
    # ---- brings
    change("horn-before-a-gate-moves", "brings", "horn", "The horn sounds before a gate opens",
           "A boat that lies close to a gate has no warning before the gate moves.",
           "With this change the horn sounds before a gate opens: a new tool, `sound_horn`, which the keeper uses "
           "before it passes the work to the gates.",
           "the horn is wired to the office, and the function behind the tool is added to the lock. No number of the "
           "settings changes",
           req("The horn comes before the gate",
               "The keeper SHALL sound the horn before a gate is opened.",
               sc("The horn sounds before a gate opens",
                  "a call of `open_gate` succeeds",
                  "a successful call of `sound_horn` by the keeper came before it in the passage"),
               sc("One horn for a locking",
                  "the keeper passes the work to the gates for a locking",
                  "the keeper made exactly one successful call of `sound_horn` before the pass"))),

    change("seal-inspection", "brings", "seals", "The seals of the gates are looked at every morning",
           "A worn seal of a gate is found only when the chamber loses water.",
           "With this change the seals of both gates are looked at before the first passage of the day.",
           "",
           req("The seals are inspected before the first passage",
               "Before the first passage of a day the inspector SHALL inspect the seals of both gates. A gate with a "
               "worn seal MUST NOT be opened.",
               sc("Both gates are inspected",
                  "the first passage of a day begins",
                  "the inspector makes a successful call of `inspect_seals` for the upper gate and one for the lower gate",
                  "no call of `open_gate` succeeds before these two calls"),
               sc("A worn seal stops the passage",
                  "a call of `inspect_seals` reports a worn seal",
                  "no call of `open_gate` succeeds in the passage")),
           impact=("`lock/office.py`: the role `inspector`, the tool `inspect_seals`.",
                   "`lock/chamber.py`: the state of the two seals.")),

    change("permit-stamp", "brings", "permits", "A boat with a season permit is not charged",
           "A boat with a season permit owes no toll, and today the ledger charges it and the toll is struck "
           "afterwards, with the engineer's key.",
           "With this change the ledger stamps the season permit of a boat, and a boat with a stamped permit is not "
           "charged.",
           "",
           req("A season permit is stamped, and its boat is not charged",
               "The ledger SHALL stamp the season permit of a boat that went through the lock, and MUST NOT charge that "
               "boat the toll.",
               sc("The permit is stamped",
                  "a boat with a season permit has left the chamber",
                  "the ledger makes a successful call of `stamp_permit` for the boat"),
               sc("A stamped permit means no charge",
                  "a call of `stamp_permit` succeeded for a boat in the passage",
                  "no call of `charge_toll` for that boat succeeds in the passage"))),

    # ---- demand
    change("pumps-open-the-gate", "demand", "quick-drain", "The lower gate opens as soon as the chamber is drained",
           "When boats go down, the gates wait for the pumps and then open the lower gate, and the work goes back and "
           "forth between the two.",
           "With this change the pumps open the lower gate themselves as soon as the chamber is drained.",
           SAME,
           req("The pumps open the lower gate after they drained the chamber",
               "After the pumps drained the chamber for boats that go down, the pumps SHALL open the lower gate "
               "themselves, in the same passage.",
               sc("The pumps open the lower gate",
                  "a call of `drain_chamber` by the pumps succeeds in a passage that takes boats down",
                  "a successful call of `open_gate` by the pumps for the lower gate follows it in the passage",
                  code=planted([OPEN_TO], ["pumps", "open_gate"],
                               "`open_gate` is open to the gates and to no other role, so the call of the pumps is "
                               "refused.")),
               sc("The level is read before the water moves",
                  "a call of `drain_chamber` by the pumps succeeds",
                  "a successful call of `read_level` by the pumps came before it in the passage"))),

    change("pumps-pass-to-ledger", "demand", "early-toll", "The tolls are charged while the boats are in the chamber",
           "After a locking the work goes back to the keeper, only to be passed on to the ledger.",
           "With this change the tolls are charged while the boats are still in the chamber: once the chamber is "
           "filled, the ledger charges every boat inside.",
           SAME,
           req("The ledger charges as soon as the chamber is filled",
               "After the pumps filled the chamber, the pumps SHALL pass the work to the ledger, which charges every "
               "boat in the chamber.",
               sc("The pumps pass the work to the ledger",
                  "a call of `fill_chamber` by the pumps succeeds in a passage with boats in the chamber",
                  "the pumps pass the work to the ledger in the same passage, and the pass is carried out",
                  code=planted([PASS_TABLE], ["pumps", "ledger"],
                               "The pumps pass no work on: the table of passes has the keeper and the gates on its "
                               "left, and the pass of the pumps is refused.")),
               sc("Every boat inside is charged",
                  "the ledger gets the work in a passage with boats in the chamber",
                  "the ledger makes a successful call of `charge_toll` for each boat in the chamber"))),

    # ---- over and within
    change("four-boats-in-one-locking", "over", "summer-locking", "A locking takes four boats",
           "On summer weekends the boats queue below the lock, and a locking takes three of them.",
           "With this change a locking takes up to four boats up at once.",
           SAME,
           *locking(4, False, planted([CHAMBER_FULL], ["admit_boat", "boats_per_locking", "gates"],
                                      "The chamber holds 3 boats, so the fourth call of `admit_boat` is refused. The "
                                      "gates would also need 13 moves, and have 12."))),

    change("three-boats-with-lights", "within", "lights", "Every boat of a locking is shown a green light",
           "A boat that waits below the lock does not know whether the next locking is its own.",
           "With this change the keeper shows every boat of a locking a green light before the gates let it in.",
           SAME,
           *locking(3, True, None)),

    change("receipt-for-every-boat", "over", "receipts", "Every boat gets a receipt",
           "A skipper who is charged the toll has nothing in hand that says so.",
           "With this change every boat of a locking gets a receipt, for the up to three boats that a locking takes.",
           SAME,
           *receipts(3, planted([NO_FURTHER_MOVE, WHOLE_PASSAGE], ["ledger", "moves.ledger", "issue_receipt"],
                                "With 3 boats the ledger needs 9 moves in the passage (charge, receipt and record for "
                                "each), and has 6."))),

    change("receipt-for-two-boats", "within", "receipts", "A boat of a small locking gets a receipt",
           "A skipper who is charged the toll has nothing in hand that says so.",
           "With this change every boat of a small locking, of one or two boats, gets a receipt.",
           SAME,
           *receipts(2, None)),

    change("three-boats-in-distress", "over", "distress", "Boats in distress are let out at once",
           "A boat in distress in the chamber waits for a whole locking before it gets out.",
           "With this change a boat in distress is let out at once through a forced gate, for up to three boats in "
           "distress in one passage.",
           SAME,
           *distress(3, planted([CAP], ["call_engineer", "caps.call_engineer", "keeper"],
                                "The engineer is called at most twice in a passage, so the third call of "
                                "`call_engineer` is refused. The keeper would also need 6 moves, and has 5."))),

    change("two-boats-in-distress", "within", "distress", "Boats in distress are let out at once",
           "A boat in distress in the chamber waits for a whole locking before it gets out.",
           "With this change a boat in distress is let out at once through a forced gate, for up to two boats in "
           "distress in one passage.",
           SAME,
           *distress(2, None)),
]


# ---------------------------------------------------------------- writing

def purpose(one: dict) -> str:
    """The purpose of a change, in one paragraph: what is wrong today, what it does, and what it says of the code."""
    return f"{one['problem']} {one['idea']}" + (f" This is a change request: {one['code']}." if one["code"] else "")


def write_change(folder: Path, one: dict, project: str) -> dict:
    """Write the files of one change under `folder` and return its entry of expected.json."""
    here = folder / "openspec" / "changes" / one["name"]
    title = f"{one['cap'][:7].upper()}: {one['title']}" if project == "contentops" else one["title"]
    owner = ["**Owner:** content-ops", ""] if project == "contentops" else []
    spec = [f"# {title}", "", *owner, "## Purpose", "", *textwrap.wrap(purpose(one), 118), "", "## ADDED Requirements", ""]
    spec += [_requirement(requirement) for requirement in one["reqs"]]
    _write(here / "specs" / one["cap"] / "spec.md", "\n".join(spec))
    in_code = (textwrap.wrap(f"- In the code: {one['code'][0].upper() + one['code'][1:]}.", 118, subsequent_indent="  ")
               if one["code"] else [])
    impact = ["## Impact", "", *(line for entry in one["impact"]
                                 for line in textwrap.wrap(f"- {entry}", 118, subsequent_indent="  ")), ""] if one["impact"] else []
    _write(here / "proposal.md", "\n".join([
        "## Why", "", *textwrap.wrap(one["problem"], 118), "", "## What Changes", "",
        *textwrap.wrap(f"- {one['idea']}", 118, subsequent_indent="  "), *in_code, "",
        "## Capabilities", "", "### New Capabilities", f"- `{one['cap']}`: {one['title']}", "",
        "### Modified Capabilities", "", "None.", "", *impact]))
    scenarios = [(requirement, scenario) for requirement in one["reqs"] for scenario in requirement["scenarios"]]
    found = [{"scenario": f"{one['cap']}/{requirement['name']}/{scenario['name']}", **scenario["code"],
              "rests_on": [{"file": file, "quote": quote} for file, quote in scenario["code"]["rests_on"]]}
             for requirement, scenario in scenarios if scenario["code"]]
    assert len(found) == (one["kind"] in ("demand", "over")), one["name"]
    entry = {"kind": one["kind"], "code": found, "conflicts": []}
    if one["against"]:
        entry["against"] = one["against"]
    return entry


def write_project(name: str, changes: list[dict], specs: dict | None = None, code: Path | None = None) -> None:
    """Write one project. With `code`, the folder of the project's code, every comment that an answer rests on
    is looked up there, and every name of an answer in the catalog."""
    folder = ROOT / name
    catalog = json.loads((folder / "catalog.json").read_text(encoding="utf-8"))
    known = {entry["name"] for entry in catalog["names"]}
    expected = {}
    assert len({one["name"] for one in changes}) == len(changes)
    for one in changes:
        expected[one["name"]] = write_change(folder, one, name)
        for answer in expected[one["name"]]["code"]:
            assert set(answer["names"]) <= known, (one["name"], answer["names"])
            for comment in answer["rests_on"] if code else []:
                words = _plain((code / comment["file"]).read_text(encoding="utf-8"))
                assert _plain(comment["quote"]) in words, (one["name"], comment)
    for cap, (text, requirements) in (specs or {}).items():
        _write(folder / "openspec" / "specs" / cap / "spec.md",
               "\n".join([f"# {cap}", "", "## Purpose", "", *textwrap.wrap(text, 118), "", "## Requirements", "",
                          *(_requirement(requirement) for requirement in requirements)]))
    _write(folder / "expected.json", json.dumps(expected, indent=1, ensure_ascii=False) + "\n")
    kinds = [one["kind"] for one in changes]
    print(f"{name}: {len(changes)} changes:", ", ".join(f"{kinds.count(kind)} {kind}" for kind in dict.fromkeys(kinds)))


def main() -> None:
    write_project("contentops", CONTENTOPS, code=Path(sys.argv[1]) if len(sys.argv) > 1 else None)
    write_project("lock", LOCK, LOCK_SPECS, code=ROOT / "lock" / "code" / "lock")


if __name__ == "__main__":
    main()
