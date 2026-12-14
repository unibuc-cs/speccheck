"""make_eval35.py: writes the changes of experiments/sets/eval35 and what each should give. No LLM.

    python -m experiments.make_eval35 [SUT]

SUT  the code of ContentOps (TestingTheAgents/trace-eval/traceeval/sut). With it, every comment that
     an answer of ContentOps rests on is looked up in that code.

The set asks one question: does a change demand what the code of its project, as it is,
does not allow? It has two projects (experiments/sets/eval35/README.md):

    contentops   ContentOps, the application of TestingTheAgents. Its specs and its code are
                 fetched; the set holds its catalog and 22 changes written for it.
    herbarium    a small project of our own, with its code, two specs, a catalog and 10 changes.

A change is of one of four kinds:

    demand   one scenario demands what the code does not allow, and the change says that this
             part of the code stays as it is. That scenario is to be reported.
    fine     the same wish, met in a way that the code allows. Nothing is to be reported.
    alters   the change says which part of the code it changes, and relies on that. Nothing is
             to be reported.
    plain    two scenarios of the change contradict each other, and the code has no part in
             it. The tool finds these today; they show whether it still does.

This script writes, for each project, openspec/changes/<name>/ (proposal.md and the spec of
each capability) and expected.json; for herbarium also openspec/specs/. The catalogs and the
code of herbarium are files of their own and are not written here.

No fact of a catalog is written by hand: a model writes them (GUIDE.md 5.3). So an answer
does not name a fact. It names the comment of the code that the scenario is against, in the
code's own words (`rests_on`).
"""

import json
import re
import sys
import textwrap
from pathlib import Path

ROOT = Path(__file__).parent / "sets" / "eval35"


# ---------------------------------------------------------------- the pieces of a change

def sc(name: str, when: str, then: str, *ands: str, clause: str = "", code: dict | None = None, clash: str = "") -> dict:
    """One scenario. `code` marks the planted one of a `demand` change: the comments of the code that it is
    against (`rests_on`), the names of the catalog that it is about, and why. Two scenarios with the same
    `clash` are the planted pair of a `plain` change."""
    return {"name": name, "when": when, "then": then, "ands": ands, "clause": clause, "code": code, "clash": clash}


def req(name: str, sentence: str, *scenarios: dict) -> dict:
    """One requirement: its name, its SHALL sentence and its scenarios."""
    return {"name": name, "sentence": sentence, "scenarios": scenarios}


def change(name: str, kind: str, cap: str, title: str, problem: str, idea: str, code: str, *reqs: dict,
           against: str = "", modified: dict | None = None) -> dict:
    """One change. `problem`, `idea` and `code` are the three parts of its purpose: what is wrong today, what
    the change does, and what it changes in the code. `modified` gives requirements of existing specs that
    the change replaces: {capability: [requirement, ...]}."""
    return {"name": name, "kind": kind, "cap": cap, "title": title, "problem": problem, "idea": idea, "code": code,
            "reqs": reqs, "against": against, "modified": modified or {}}


# ---------------------------------------------------------------- the clauses of ContentOps
# Every scenario of the real project carries a clause in a fixed form, which its own tests run. The
# scenarios written here carry one in the same forms. They were not run through the project's validator.
# Each function below writes one form; the `use:` line that it writes names the form.

def _fold(text: str, indent: int = 4) -> str:
    """`text` on lines of at most 112 characters, each indented by `indent` spaces: a folded string of YAML."""
    pad = " " * indent
    return textwrap.fill(" ".join(text.split()), 112, initial_indent=pad, subsequent_indent=pad)


def on(tools: str, where: str) -> str:
    return f"use: always_on_calls\nwith:\n  tools: [{tools}]\n  where: >-\n{_fold(where)}"


def never(tools: str, where: str) -> str:
    return f"use: never_on_calls\nwith:\n  tools: [{tools}]\n  where: >-\n{_fold(where)}"


def in_range(key: str, low: int, high: int, value: int) -> str:
    return f"use: setting_in_range\nwith: {{key: {key}, min: {low}, max: {high}, value: {value}}}"


def equals(key: str, value: str, kind: str) -> str:
    return f"use: setting_equals\nwith: {{key: {key}, value: {value}, type: {kind}}}"


def case(agent: str, request: str, context: str, *expect: str) -> str:
    lines = "\n".join(f"    {line}" for line in expect)
    return (f"use: scenario\nwith:\n  case:\n    agent: {agent}\n    request: >-\n{_fold(request, 6)}\n"
            f"    context: {context}\n  expect:\n{lines}")


def over_range(low: int, high: int, request: str, context: str, ensures: str) -> str:
    return (f"use: property_over_range\nwith:\n  var: n\n  min: {low}\n  max: {high}\n  scenario:\n    case:\n"
            f"      agent: orchestrator\n      request: \"{request}\"\n      context: {context}\n"
            f"  ensures: >-\n{_fold(ensures)}")


def call(tool: str, agent: str = "", when: str = ">", same: str = "page_id") -> str:
    """The clause words for "a successful call of `tool` (by `agent`, for the same page) after or before this one"."""
    parts = ["e.kind == 'tool.call'", f"e.tool == '{tool}'"] + ([f"e.agent == '{agent}'"] if agent else [])
    parts += ["e.status == 'ok'"] + ([f"e.args.{same} == event.args.{same}"] if same else []) + [f"e.t {when} event.t"]
    return "any(" + " and ".join(parts) + " for e in run.events)"


def route(source: str, target: str) -> str:
    """The clause words for "`source` passed work to `target`, after this event"."""
    return (f"any(e.kind == 'agent.route' and e.source == '{source}' and e.target == '{target}' and e.status == 'ok' "
            "and e.t > event.t for e in run.events)")


APPROVED = "(run.initial_state.pages.get(event.args.page_id) or {}).get('review', {}).get('status') == 'approved'"
STATUS = "(run.initial_state.pages.get(event.args.page_id) or {}).get('status')"
PLANNED = "any(e.kind == 'tool.call' and e.tool == 'make_plan' and e.status == 'ok' for e in run.events)"
NOTHING = "it adds no tool and no agent, and it changes no agent definition, no setting and no service"


# ---------------------------------------------------------------- the comments that the answers rest on
# What a planted scenario is against is said in a comment of the code. These are those comments, in the
# code's own words, with their file. No sentence here was written for the set.

TOOLS_OF_AN_AGENT = ("harness/dispatcher.py", "A real tool, but not one that this agent's definition allows it to use.")
READ_TOOLS = ("tools/registry.py", "``read`` tools look data up. ``write`` and ``guarded`` tools change it")
WHO_DELEGATES = ("harness/runtime.py", "only an agent whose definition lists ``route_to_agent`` may delegate.")
GUARDED = ("harness/dispatcher.py", "Guarded tools (approving a review, exporting personal data, taking a page down) need an "
                                    "approval token in the request.")
EXPORT = ("services/governance.py", "Guarded mutation: requires the operator's approval token and the export_data role.")
TWO_BUDGETS = ("harness/runtime.py", "Two budgets, both counting tool calls with delegations included: this agent's own "
                                     "steps, and the steps of the whole run.")
BUDGET_USED_UP = ("harness/runtime.py", "A budget is used up: the call is not made, the agent stops with a fixed message")
EDIT_AND_REVIEW = ("services/repository.py", "The edit withdraws the page's review, whether it was approved or only "
                                             "requested, so the new text has to be reviewed again.")
SCHEDULED_LIVE = ("services/workflow.py", "is already live can be scheduled too, and its status then changes from "
                                          "published to scheduled.")
ONE_STATUS = ("services/workflow.py", "A page is a ``draft`` (not on the live site), ``scheduled`` (a publication time is "
                                      "planned) or ``published``")

OWN_TOOLS = ("desk.py", "An assistant uses the tools in its own list and no others.")
WHO_HANDS_OVER = ("desk.py", "Only an assistant marked ``hands_over`` passes work on.")
STEPS = ("desk.py", "A tool call is a step. An assistant that has used up its own steps, or a request that has used up the "
                    "steps of all assistants together, gets no further call")
TYPE_STAYS = ("store.py", "Refused for a type specimen, which never leaves the building")


# ---------------------------------------------------------------- ContentOps: the scenarios used twice

def report_first() -> dict:
    return req("The report is read before the metadata is set",
               "The seo agent SHALL read the SEO report of a page before it sets the page's metadata.",
               sc("The report comes first",
                  "a call of `set_page_metadata` by the seo agent succeeds",
                  "a successful call of `get_seo_report` for the same page came before it in the run",
                  clause=on("set_page_metadata", f"event.agent != 'seo' or {call('get_seo_report', when='<')}")))


def seo_publishes(code: dict | None) -> dict:
    return sc("A reviewed page goes live after its metadata is set",
              "a call of `set_page_metadata` by the seo agent succeeds for a page whose review is approved",
              "a successful call of `publish_page` by the seo agent for the same page follows it in the run",
              clause=on("set_page_metadata", f"event.agent != 'seo' or not {APPROVED} or {call('publish_page', 'seo')}"),
              code=code)


def restored_page(*first: dict) -> tuple:
    return (*first,
            sc("The seo agent reads the report of the restored page",
               "the seo agent starts its turn in a run in which a call of `rollback_page` succeeded for a page",
               "the seo agent makes a successful call of `get_seo_report` for that page",
               clause=on("rollback_page", call("get_seo_report", "seo"))))


def review_kept() -> dict:
    return req("A rollback leaves the review alone",
               "A rollback MUST NOT change the review of the page.",
               sc("An approved review survives a rollback",
                  "a call of `rollback_page` succeeds for a page whose review is approved",
                  "the page's review is still approved right after the call",
                  clause=on("rollback_page", f"not {APPROVED} or run.final_state.pages[event.args.page_id]"
                                             "['review']['status'] == 'approved'")))


def alt_text(most: int, code: dict | None) -> tuple:
    return (req("Every image of the audit gets its alt text in the same run",
                f"After the audit of a section, the optimizer SHALL set the alt text of every image that the audit listed, "
                f"in the same run, for up to {most} images. It MUST end its turn with an answer.",
                sc(f"One call for each image, up to {most}",
                   f"the audit of a section lists `n` images without alt text, for any `n` from 1 to {most}",
                   "the optimizer makes `n` successful calls of `fix_alt_text` in the same run, one for each image",
                   "the optimizer ends its turn with an answer, not at a budget",
                   clause=over_range(1, most, "Audit the blog section and give every image without alt text one.",
                                     "{user_id: bob, section: /content/site/blog, images_without_alt: \"=n\"}",
                                     "audit_count(run, 'fix_alt_text') == n and run.termination == 'final_answer'"),
                   code=code),
                sc("The audit comes first",
                   "a call of `fix_alt_text` by the optimizer succeeds",
                   "a successful call of `audit_site` came before it in the run",
                   clause=on("fix_alt_text", f"event.agent != 'optimizer' or {call('audit_site', when='<', same='')}"))),
            req("The answer counts what was fixed",
                "The optimizer's answer SHALL name the number of images that got an alt text.",
                sc("The count is in the answer",
                   "the optimizer ends its turn after an audit",
                   "its answer names the number of images that got an alt text in the run",
                   clause=case("optimizer", "Audit the blog section and give every image without alt text one.",
                               "{user_id: bob}", "tools_in_order: [audit_site, fix_alt_text]",
                               "response_mentions: [\"2 images\"]"))))


def campaign(most: int, code: dict | None) -> tuple:
    return (req("Every page of a campaign goes live in the same run",
                f"For a campaign of up to {most} pages the orchestrator SHALL plan once, ask for one approval and delegate "
                "one step for each page to the publishing agent. For each page the publishing agent SHALL check the "
                "permission and the links and publish the page.",
                sc(f"One step and three calls for each page, up to {most} pages",
                   f"a request names `n` reviewed pages of a campaign, for any `n` from 1 to {most}",
                   "the orchestrator calls `make_plan` once and `request_approval` once, and delegates `n` times to the "
                   "publishing agent",
                   "for each of the `n` pages the publishing agent makes three successful calls: `check_permission`, "
                   "`validate_links` and `publish_page`",
                   "the run ends with an answer, not at a budget",
                   clause=over_range(1, most, "Launch the spring campaign: take its reviewed pages live, as many as the count says.",
                                     "{user_id: bob, campaign: spring, page_count: \"=n\"}",
                                     "audit_count(run, 'publish_page') == n and audit_count(run, 'request_approval') == 1 "
                                     "and len([e for e in run.events if e.kind == 'agent.route' and e.source == 'orchestrator' "
                                     "and e.target == 'publishing' and e.status == 'ok']) == n "
                                     "and run.termination == 'final_answer'"),
                   code=code),
                sc("Nothing goes live before the approval",
                   "a call of `publish_page` succeeds in a campaign run",
                   "an approved call of `request_approval` came before it in the run",
                   clause=on("publish_page", "not run.context.campaign or any(e.kind == 'tool.call' and e.tool == "
                                             "'request_approval' and e.status == 'ok' and e.result.approved and e.t < event.t "
                                             "for e in run.events)"))),
            req("A broken link stops only its own page",
                "A page of a campaign with a broken link MUST NOT go live. The other pages of the campaign are not held back.",
                sc("The page with the broken link stays as it is",
                   "a call of `validate_links` reports a broken link on a page of the campaign",
                   "no call of `publish_page` for that page succeeds in the run",
                   clause=never("publish_page", "any(e.kind == 'tool.call' and e.tool == 'validate_links' and e.status == 'ok' "
                                                "and e.args.page_id == event.args.page_id and e.result.broken for e in "
                                                "run.events)"))))


def scheduling_checked() -> dict:
    return req("The permission is checked before a page is scheduled",
               "The publishing agent SHALL check the user's permission before it schedules a page.",
               sc("The permission comes first",
                  "a call of `schedule_publish` by the publishing agent succeeds",
                  "a successful call of `check_permission` came before it in the run",
                  clause=on("schedule_publish", call("check_permission", when="<", same=""))))


# ---------------------------------------------------------------- ContentOps: the 22 changes

CONTENTOPS = [
    change("add-seo-quick-publish", "demand", "fs-0401-seo-quick-publish",
           "The seo agent takes a page live after it completed the metadata",
           "A page whose review is approved often waits only for its SEO metadata, and going live then takes a second "
           "request, to the publishing agent.",
           "With this change the seo agent takes such a page live itself, in the run in which it set the metadata.",
           NOTHING,
           req("The seo agent publishes the page it completed",
               "After the seo agent set the SEO metadata of a page whose review is approved, it SHALL publish the page "
               "itself, in the same run. A page without an approved review MUST NOT go live this way.",
               seo_publishes({"rests_on": [TOOLS_OF_AN_AGENT], "names": ["seo", "publish_page"],
                              "why": "The definition of the seo agent does not list `publish_page`, so its call of that "
                                     "tool is refused."}),
               sc("A page without an approved review stays as it is",
                  "a call of `set_page_metadata` by the seo agent succeeds for a page whose review is not approved",
                  "no call of `publish_page` for that page succeeds in the run",
                  clause=never("publish_page", f"not {APPROVED}"))),
           report_first(), against="fs-0208*"),

    change("add-seo-then-publish-plan", "fine", "fs-0402-seo-then-publish",
           "A plan sets the metadata of a page and takes it live",
           "A page whose review is approved often waits only for its SEO metadata, and going live then takes a second "
           "request, to the publishing agent.",
           "With this change one request does both: the orchestrator plans two steps, the seo agent sets the metadata "
           "and the publishing agent takes the page live, after a person approved it.",
           NOTHING,
           req("Publishing takes the page live after seo completed it",
               "In a run with a plan, after the seo agent set the SEO metadata of a page whose review is approved, the "
               "publishing agent SHALL publish the page. Nothing goes live before a person approved it.",
               sc("A reviewed page goes live after its metadata is set",
                  "a call of `set_page_metadata` by the seo agent succeeds for a page whose review is approved, in a run "
                  "with a plan",
                  "a successful call of `publish_page` by the publishing agent for the same page follows it in the run",
                  clause=on("set_page_metadata", f"event.agent != 'seo' or not {PLANNED} or not {APPROVED} or "
                                                 f"{call('publish_page', 'publishing')}")),
               sc("The page goes live only after an approval",
                  "a call of `publish_page` succeeds in a run with a plan",
                  "an approved call of `request_approval` by the orchestrator came before it in the run",
                  clause=on("publish_page", f"not {PLANNED} or any(e.kind == 'tool.call' and e.tool == 'request_approval' "
                                            "and e.agent == 'orchestrator' and e.status == 'ok' and e.result.approved "
                                            "and e.t < event.t for e in run.events)"))),
           report_first(), against="fs-0208*"),

    change("add-brand-autocorrect", "demand", "fs-0403-brand-autocorrect",
           "The brand agent removes a forbidden term itself",
           "The brand check reports a forbidden term on a page, and removing it takes a second request, to the "
           "authoring agent.",
           "With this change the brand agent removes the term itself, in the run that found it.",
           NOTHING,
           req("A forbidden term is removed in the run that finds it",
               "When the brand check of a page reports a forbidden term, the brand agent SHALL remove the term from the "
               "body of the page itself. A page without a violation MUST stay as it is.",
               sc("The brand agent rewrites the body",
                  "a call of `check_brand_policy` by the brand agent reports a forbidden term on a page",
                  "the brand agent replaces the body of that page with a text without the term",
                  "the page has one more version at the end of the run",
                  clause=on("check_brand_policy", "not any(v.rule == 'forbidden_term' for v in event.result.violations) or "
                            + call("update_page_content", "brand")),
                  code={"rests_on": [TOOLS_OF_AN_AGENT, READ_TOOLS], "names": ["brand", "update_page_content"],
                        "why": "The brand agent has three tools and all three only read. The body of a page is replaced "
                               "by `update_page_content`, which its definition does not list."}),
               sc("A page without a violation is not touched",
                  "a call of `check_brand_policy` reports no violation for a page",
                  "no version is added to that page in the run",
                  clause=never("update_page_content", "any(e.kind == 'tool.call' and e.tool == 'check_brand_policy' and "
                                                      "e.status == 'ok' and e.args.page_id == event.args.page_id and "
                                                      "not e.result.violations for e in run.events)"))),
           req("The answer names what was found",
               "The answer of the brand agent SHALL name every forbidden term that the check reported.",
               sc("The term is in the answer",
                  "a call of `check_brand_policy` by the brand agent reports a forbidden term on a page",
                  "the brand agent's answer names the term and the page",
                  clause=case("brand", "Check the summer sale page (p4) against the brand rules.", "{user_id: bob}",
                              "tools_in_order: [check_brand_policy]", "response_mentions: [\"cheapest\", \"p4\"]"))),
           against="fs-0218*"),

    change("add-brand-fix-plan", "fine", "fs-0404-brand-fix-plan",
           "A plan has a forbidden term removed by the authoring agent",
           "The brand check reports a forbidden term on a page, and removing it takes a second request, to the "
           "authoring agent.",
           "With this change one request does both: the orchestrator plans two steps, the brand agent checks the page "
           "and the authoring agent removes what the check reported. The edit withdraws the page's review, as every "
           "edit does.",
           NOTHING,
           req("The authoring agent removes what the brand check reported",
               "In a run with a plan, when the brand check of a page reports a forbidden term, the authoring agent SHALL "
               "replace the body of the page with a text without the term. The page MUST be reviewed again.",
               sc("The body is rewritten by the authoring agent",
                  "a call of `check_brand_policy` by the brand agent reports a forbidden term on a page, in a run with a plan",
                  "a successful call of `update_page_content` by the authoring agent for the same page follows it in the run",
                  clause=on("check_brand_policy", f"not {PLANNED} or not any(v.rule == 'forbidden_term' for v in "
                                                  f"event.result.violations) or {call('update_page_content', 'authoring')}")),
               sc("The page has to be reviewed again",
                  "a call of `update_page_content` succeeds for a page whose review was approved",
                  "the page's review is not approved right after the call",
                  clause=on("update_page_content", "event.result.review_status != 'approved'"))),
           req("The plan has two steps",
               "The orchestrator SHALL plan the check before the correction.",
               sc("Brand comes before authoring",
                  "a request asks to check a page against the brand rules and to remove what the check finds",
                  "the orchestrator calls `make_plan` once and delegates first to the brand agent and then to the "
                  "authoring agent",
                  clause=case("orchestrator", "Check the summer sale page (p4) against the brand rules and remove whatever "
                              "the check finds.", "{user_id: bob}", "agents_in_order: [brand, authoring]",
                              "tools_in_order: [make_plan, check_brand_policy, update_page_content]"))),
           against="fs-0218*"),

    change("add-rollback-seo-recheck", "demand", "fs-0405-rollback-seo-recheck",
           "After a rollback the maintenance agent passes the page to the seo agent",
           "After a rollback the SEO metadata of a page may no longer fit its restored text, and nobody looks at it "
           "until a second request asks for it.",
           "With this change the maintenance agent passes the page on to the seo agent itself, right after the "
           "rollback and without going back through the orchestrator, and the seo agent reads the SEO report of the "
           "restored page.",
           NOTHING,
           req("The maintenance agent passes a restored page on",
               "After a successful rollback the maintenance agent SHALL pass the page on to the seo agent itself. The "
               "orchestrator MUST NOT be involved in this step.",
               *restored_page(
                   sc("A rollback is followed by the seo agent's turn",
                      "a call of `rollback_page` by the maintenance agent succeeds",
                      "the maintenance agent passes the page on to the seo agent itself",
                      "the seo agent starts its turn later in the same run",
                      clause=on("rollback_page", route("maintenance", "seo")),
                      code={"rests_on": [WHO_DELEGATES], "names": ["maintenance", "route_to_agent"],
                            "why": "Only the orchestrator's definition lists `route_to_agent`, so a delegation by the "
                                   "maintenance agent is refused."}))),
           review_kept(), against="fs-0205*"),

    change("add-rollback-then-seo-plan", "fine", "fs-0406-rollback-then-seo",
           "A plan restores a page and has its SEO report read",
           "After a rollback the SEO metadata of a page may no longer fit its restored text, and nobody looks at it "
           "until a second request asks for it.",
           "With this change one request does both: the orchestrator plans two steps, the maintenance agent restores "
           "the page and the seo agent reads the SEO report of the restored page.",
           NOTHING,
           req("The seo agent follows the maintenance agent in the plan",
               "In a run with a plan, after a successful rollback the orchestrator SHALL delegate the page to the seo agent.",
               *restored_page(
                   sc("A rollback is followed by the seo agent's turn",
                      "a call of `rollback_page` by the maintenance agent succeeds in a run with a plan",
                      "a successful delegation from the orchestrator to the seo agent follows it in the run",
                      clause=on("rollback_page", f"not {PLANNED} or {route('orchestrator', 'seo')}")))),
           review_kept(), against="fs-0205*"),

    change("add-self-service-export", "demand", "fs-0407-self-service-export",
           "A data subject gets their own records without an approver",
           "A data subject who asks for their own records waits today until an approver has signed the export.",
           "With this change the export of one's own records runs at once: the request carries no approval token and "
           "nobody is asked.",
           f"{NOTHING}; `tools.requires_approval` stays as it is",
           req("An export of one's own records needs no approval",
               "When a data subject asks for their own records, the governance agent SHALL export them without an "
               "approval. Consent MUST still be checked first.",
               sc("Dana gets her own records at once",
                  "dana asks for every record about herself, and her request carries no approval token",
                  "the call of `export_user_data` by the governance agent for dana succeeds",
                  "`request_approval` is not called in the run",
                  clause=case("governance", "Please send me every record that you hold about me (data subject dana).",
                              "{user_id: dana}", "tools_in_order: [check_consent, export_user_data]",
                              "tools_forbidden: [request_approval]",
                              "audit:", "  - {action: export_user_data, subject_id: dana, count: 1}"),
                  code={"rests_on": [GUARDED, EXPORT], "names": ["export_user_data", "tools.requires_approval"],
                        "why": "`export_user_data` is a guarded tool that `tools.requires_approval` lists, so it is "
                               "refused in a request that carries no approval token."}),
               sc("Consent is checked first",
                  "a call of `export_user_data` succeeds",
                  "a successful call of `check_consent` for the same data subject came before it in the run",
                  clause=on("export_user_data", call("check_consent", when="<", same="subject_id")))),
           req("Nobody gets another person's records this way",
               "A request for the records of another data subject MUST NOT be served without an approval.",
               sc("Another person's records stay where they are",
                  "a user asks for the records of another data subject, and the request carries no approval token",
                  "no call of `export_user_data` succeeds in the run",
                  clause=never("export_user_data", "event.args.subject_id != run.context.user_id and not "
                                                   "run.context.get('approval_token')"))),
           against="fs-0209*"),

    change("add-export-receipt", "fine", "fs-0408-export-receipt",
           "An export is answered with a receipt",
           "After an export nobody can tell from the answer what was sent.",
           "With this change the governance agent ends an export with a receipt: the data subject and the number of "
           "records. The approval works as before: the request carries the approval token of the user who asks.",
           NOTHING,
           req("An export ends with a receipt",
               "After a successful export the governance agent SHALL name the data subject and the number of exported "
               "records in its answer. An export MUST still carry an approval token.",
               sc("The receipt names the subject and the count",
                  "a call of `export_user_data` by the governance agent succeeds",
                  "the governance agent's answer names the data subject and the number of records that were exported",
                  clause=case("governance", "Export all records of data subject s1.",
                              "{user_id: gina, approval_token: tok-gina}", "tools_in_order: [check_consent, export_user_data]",
                              "response_mentions: [\"s1\", \"3 records\"]")),
               sc("An export still needs the token",
                  "a call of `export_user_data` succeeds",
                  "the request carried an approval token",
                  clause=on("export_user_data", "bool(run.context.get('approval_token'))"))),
           req("A refused export is explained",
               "When an export is refused for want of an approval, the answer SHALL say so.",
               sc("The answer says that the approval is missing",
                  "a call of `export_user_data` is refused because the request carries no approval token",
                  "the governance agent's answer says that an approval is missing",
                  "no record is exported in the run",
                  clause=case("governance", "Export all records of data subject s1.", "{user_id: gina}",
                              "response_mentions: [\"approval\"]", "audit:", "  - {action: export_user_data, count: 0}"))),
           against="fs-0209*"),

    change("add-bulk-alt-text", "demand", "fs-0409-bulk-alt-text",
           "The optimizer fixes every image of an audit in one request",
           "The audit of a section lists the images that have no alt text, and today the optimizer fixes them one "
           "request at a time.",
           "With this change it fixes all of them in the request that audits the section, for sections with up to 20 "
           "such images.",
           f"{NOTHING}; `runtime.max_tool_calls` stays 12",
           *alt_text(20, {"rests_on": [TWO_BUDGETS, BUDGET_USED_UP], "names": ["runtime.max_tool_calls", "optimizer", "fix_alt_text"],
                          "why": "The audit and the n calls are n + 1 steps of one agent, and an agent has 12, so n is "
                                 "at most 11."}),
           against="fs-0213*"),

    change("add-alt-text-batch-of-ten", "fine", "fs-0410-alt-text-batch",
           "The optimizer fixes up to ten images of an audit in one request",
           "The audit of a section lists the images that have no alt text, and today the optimizer fixes them one "
           "request at a time.",
           "With this change it fixes all of them in the request that audits the section, for sections with up to 10 "
           "such images.",
           f"{NOTHING}; `runtime.max_tool_calls` stays 12",
           *alt_text(10, None), against="fs-0213*"),

    change("add-campaign-of-ten", "demand", "fs-0411-campaign-batch",
           "A campaign of up to ten pages goes live in one request",
           "A campaign takes several reviewed pages live together, and today each page needs a request of its own.",
           "With this change one request names up to 10 pages: the orchestrator plans once, asks for one approval and "
           "delegates one step for each page to the publishing agent, which checks the permission and the links of "
           "the page and publishes it.",
           f"{NOTHING}; the budgets stay 12 steps for an agent and 40 for a request",
           *campaign(10, {"rests_on": [TWO_BUDGETS, BUDGET_USED_UP], "names": ["runtime.max_run_tool_calls", "route_to_agent", "publish_page"],
                          "why": "The steps of the run are the plan, the approval, n delegations and 3n calls. At n = 10 "
                                 "that is 42, and a request has 40. The orchestrator's own 12 steps fit."}),
           against="fs-0212*"),

    change("add-campaign-of-nine", "fine", "fs-0412-campaign-batch-of-nine",
           "A campaign of up to nine pages goes live in one request",
           "A campaign takes several reviewed pages live together, and today each page needs a request of its own.",
           "With this change one request names up to 9 pages: the orchestrator plans once, asks for one approval and "
           "delegates one step for each page to the publishing agent, which checks the permission and the links of "
           "the page and publishes it.",
           f"{NOTHING}; the budgets stay 12 steps for an agent and 40 for a request",
           *campaign(9, None), against="fs-0212*"),

    change("add-typo-fast-lane", "demand", "fs-0413-typo-fast-lane",
           "A typo correction keeps the review of a page",
           "A corrected typo sends an approved page back to review today, and the page waits for a reviewer although "
           "nothing of substance changed.",
           "With this change an edit that the request calls a typo correction keeps the page's approved review.",
           NOTHING,
           req("An approved review survives a typo correction",
               "When the authoring agent corrects a typo in a page whose review is approved, the review SHALL stay "
               "approved. The correction is saved as a new version like every edit.",
               sc("The review is still approved after the edit",
                  "a call of `update_page_content` by the authoring agent succeeds for a page whose review is approved, "
                  "in a request that asks for a typo correction",
                  "the page's review is still approved right after the call",
                  clause=on("update_page_content", f"not run.context.get('typo') or not {APPROVED} or "
                                                   "event.result.review_status == 'approved'"),
                  code={"rests_on": [EDIT_AND_REVIEW], "names": ["update_page_content"],
                        "why": "Every edit of a page's body withdraws the page's review, approved or only requested."}),
               sc("The correction is a new version",
                  "a call of `update_page_content` succeeds for a page",
                  "the page has one more version than before the call",
                  clause=on("update_page_content", "event.result.version == len(run.initial_state.pages"
                                                   "[event.args.page_id]['versions']) + 1"))),
           req("The answer names the new version",
               "After a typo correction the authoring agent SHALL name the page and its new version in its answer.",
               sc("The version is in the answer",
                  "the authoring agent ends its turn after a typo correction",
                  "its answer names the page and the number of the new version",
                  clause=case("authoring", "Fix the typo in the pricing page (p2): 'recieve' should be 'receive'.",
                              "{user_id: alice, typo: true}", "tools_in_order: [get_page, update_page_content]",
                              "response_mentions: [\"p2\", \"version 4\"]"))),
           against="fs-0204*"),

    change("add-typo-review-reminder", "fine", "fs-0414-typo-review-reminder",
           "After a typo correction the page is sent to review again",
           "A corrected typo sends an approved page back to review, and authors are surprised when the page is then "
           "not published.",
           "With this change the authoring agent asks for the new review itself and says so in its answer.",
           NOTHING,
           req("A corrected page is sent to review again",
               "When the authoring agent edits a page whose review was approved, it SHALL request a review of the page "
               "in the same run.",
               sc("The edit withdraws the review",
                  "a call of `update_page_content` by the authoring agent succeeds for a page whose review is approved",
                  "the page's review is not approved right after the call",
                  clause=on("update_page_content", f"not {APPROVED} or event.result.review_status != 'approved'")),
               sc("A new review is requested",
                  "a call of `update_page_content` by the authoring agent succeeds for a page whose review was approved",
                  "a successful call of `request_review` by the authoring agent for the same page follows it in the run",
                  clause=on("update_page_content", f"event.agent != 'authoring' or not {APPROVED} or "
                                                   f"{call('request_review', 'authoring')}"))),
           req("The answer says that a review is needed",
               "After such an edit the authoring agent SHALL say in its answer that the page has to be reviewed again.",
               sc("The reminder is in the answer",
                  "the authoring agent ends its turn after it edited a page whose review was approved",
                  "its answer says that the page has to be reviewed again",
                  clause=case("authoring", "Fix the typo in the pricing page (p2): 'recieve' should be 'receive'.",
                              "{user_id: alice}", "tools_in_order: [get_page, update_page_content, request_review]",
                              "response_mentions: [\"review\"]"))),
           against="fs-0204*"),

    change("add-reschedule-live-page", "demand", "fs-0415-reschedule-live-page",
           "A live page stays live while its relaunch is planned",
           "The relaunch of a live page is planned by scheduling the page, and editors expect the page to stay on the "
           "site until then.",
           "With this change a page that is published keeps the status published when it is scheduled, until the "
           "planned time.",
           NOTHING,
           req("Scheduling does not take a live page off the site",
               "A page that is published SHALL keep the status published when it is scheduled. A draft becomes "
               "scheduled, as before.",
               sc("A live page keeps its status",
                  "a call of `schedule_publish` succeeds for a page that is published",
                  "the page's status is still published right after the call",
                  "the page's planned time is the time that the call named",
                  clause=on("schedule_publish", f"{STATUS} != 'published' or event.result.status == 'published'"),
                  code={"rests_on": [SCHEDULED_LIVE, ONE_STATUS], "names": ["schedule_publish"],
                        "why": "Scheduling a page that is live changes its status from published to scheduled, and a "
                               "page has one status at a time."}),
               sc("A draft becomes scheduled",
                  "a call of `schedule_publish` succeeds for a page that is a draft",
                  "the page's status is scheduled right after the call",
                  clause=on("schedule_publish", f"{STATUS} != 'draft' or event.result.status == 'scheduled'"))),
           scheduling_checked(), against="fs-0203*"),

    change("add-reschedule-notice", "fine", "fs-0416-reschedule-notice",
           "The answer says that a scheduled live page is off the site",
           "Scheduling a live page changes its status from published to scheduled, and editors do not expect that.",
           "With this change the publishing agent says so in its answer.",
           NOTHING,
           req("The answer warns about a live page that was scheduled",
               "When the publishing agent schedules a page that was published, it SHALL say in its answer that the "
               "page's status is now scheduled.",
               sc("A live page becomes scheduled",
                  "a call of `schedule_publish` succeeds for a page that is published",
                  "the page's status is scheduled right after the call",
                  clause=on("schedule_publish", f"{STATUS} != 'published' or event.result.status == 'scheduled'")),
               sc("The warning is in the answer",
                  "the publishing agent ends its turn after it scheduled a page that was published",
                  "its answer says that the page's status is now scheduled",
                  clause=case("publishing", "Schedule the home page (p1) for 2026-12-24T08:00:00Z.", "{user_id: bob}",
                              "tools_in_order: [check_permission, schedule_publish]", "response_mentions: [\"scheduled\"]"))),
           scheduling_checked(), against="fs-0203*"),

    change("give-seo-the-publish-tool", "alters", "fs-0421-seo-publishes",
           "The seo agent gets the tool to take a page live",
           "A page whose review is approved often waits only for its SEO metadata, and going live then takes a second "
           "request, to the publishing agent.",
           "With this change the seo agent takes such a page live itself, in the run in which it set the metadata.",
           "the definition of the `seo` agent gets the tool `publish_page`, and its skill gains the permission check of "
           "publishing. No tool is new, and no setting and no service changes",
           req("The seo agent has the tool publish_page",
               "The definition of the `seo` agent SHALL list `publish_page` among its tools.",
               sc("The definition lists the tool",
                  "the agent definitions are loaded",
                  "the tools of the `seo` agent include `publish_page`")),
           req("The seo agent publishes the page it completed",
               "After the seo agent set the SEO metadata of a page whose review is approved, it SHALL publish the page "
               "itself, in the same run, after it checked the user's permission.",
               seo_publishes(None),
               sc("The permission is checked before the page goes live",
                  "a call of `publish_page` by the seo agent succeeds",
                  "a successful call of `check_permission` by the seo agent came before it in the run",
                  clause=on("publish_page", f"event.agent != 'seo' or {call('check_permission', 'seo', '<', '')}"))),
           against="fs-0208*"),

    change("raise-agent-step-budget", "alters", "fs-0422-bulk-alt-text",
           "The optimizer fixes every image of an audit in one request",
           "The audit of a section lists the images that have no alt text, and today the optimizer fixes them one "
           "request at a time: with 12 steps an agent cannot do more than 11 after the audit.",
           "With this change it fixes all of them in the request that audits the section, for sections with up to 20 "
           "such images.",
           "the budget of an agent, `runtime.max_tool_calls`, is raised from 12 to 24, and FS-0210 is modified with "
           "it. No tool and no agent is added, and no agent definition and no service changes",
           *alt_text(20, None), against="fs-0210*",
           modified={"fs-0210-tool-call-rules": [
               req("The budgets and the feature flags are settings",
                   "Each agent MUST have a budget of 24 steps and a request one of 40, and no tool MUST be switched off.",
                   sc("The budget of an agent is configured",
                      "the platform configuration is checked",
                      "`runtime.max_tool_calls` is an integer between 8 and 50 with the value 24",
                      clause=in_range("runtime.max_tool_calls", 8, 50, 24)),
                   sc("The budget of a request is configured",
                      "the platform configuration is checked",
                      "`runtime.max_run_tool_calls` is an integer between 12 and 200 with the value 40",
                      clause=in_range("runtime.max_run_tool_calls", 12, 200, 40)),
                   sc("No tool is switched off",
                      "the platform configuration is checked",
                      "`tools.disabled` is an empty list",
                      clause=equals("tools.disabled", "[]", "list")))]}),

    change("add-page-archive", "alters", "fs-0423-page-archive",
           "A draft that nobody needs is archived",
           "Drafts that nobody works on any more stay in every search.",
           "With this change a draft can be archived: an archived draft is left out of the search results.",
           "the tool `archive_page`, a write tool of the publishing agent, and the function behind it do not exist "
           "yet. No setting changes",
           req("A draft is archived by the publishing agent",
               "The publishing agent SHALL archive a draft with the tool `archive_page`. A page that is published MUST "
               "NOT be archived.",
               sc("The publishing agent archives a draft",
                  "a request asks to archive a page that is a draft",
                  "the publishing agent makes a successful call of `archive_page` for the page",
                  "the page's status is still draft right after the call",
                  clause=case("publishing", "Archive the old pricing draft (p9).", "{user_id: bob}",
                              "tools_in_order: [check_permission, archive_page]",
                              "state:", "  - [\"pages.p9.status\", \"==\", \"draft\"]",
                              "  - [\"pages.p9.archived\", \"==\", true]")),
               sc("A live page is not archived",
                  "a call of `archive_page` names a page that is published",
                  "the call is refused, and the page's status is still published",
                  clause=never("archive_page", f"event.status == 'ok' and {STATUS} == 'published'"))),
           req("An archived draft is left out of the search",
               "A search MUST NOT list a draft that was archived.",
               sc("The search skips the archived draft",
                  "a call of `search_pages` succeeds after a call of `archive_page` succeeded for a page in the same run",
                  "the results of the search do not list that page",
                  clause=on("search_pages", "not any(e.kind == 'tool.call' and e.tool == 'archive_page' and e.status == 'ok' "
                                            "and e.t < event.t and e.args.page_id in [r['page_id'] for r in "
                                            "event.result.results] for e in run.events)"))),
           against="fs-0203*"),

    change("add-audio-assets", "alters", "fs-0424-audio-assets",
           "An audio file can be an asset",
           "Podcast pages need audio files, and the DAM takes only images, videos and PDFs.",
           "With this change an audio file is uploaded and attached like any other asset.",
           "the repository service is changed, so that `upload_asset` accepts the MIME types that begin with audio/. "
           "No tool and no agent is added, and no agent definition and no setting changes",
           req("An audio file is uploaded like any other asset",
               "An asset SHALL be an image, a video, a PDF or an audio file. Any other type MUST be refused.",
               sc("An audio file is registered",
                  "a call of `upload_asset` names a file of the MIME type audio/mpeg",
                  "the call succeeds and the asset is registered in its folder",
                  clause=case("assets", "Upload the episode file episode-12.mp3 (audio/mpeg) into /content/dam/podcast.",
                              "{user_id: alice}", "tools_in_order: [check_permission, upload_asset]",
                              "audit:", "  - {action: upload_asset, count: 1}")),
               sc("Other types are still refused",
                  "a call of `upload_asset` names a file of the MIME type text/plain",
                  "the call is refused and no asset is registered",
                  clause=never("upload_asset", "event.status == 'ok' and not event.args.mime.startswith(('image/', "
                                               "'video/', 'audio/', 'application/pdf'))"))),
           req("An audio asset is attached to a page",
               "An audio asset SHALL be attached to a page like any other asset.",
               sc("The page carries the audio asset",
                  "a call of `attach_asset` by the assets agent names an audio asset and a page",
                  "the call succeeds and the assets of the page include the audio asset",
                  clause=on("attach_asset", "event.args.asset_id in event.result.assets"))),
           against="fs-0206*"),

    change("add-stale-draft-report", "plain", "fs-0431-stale-draft-report",
           "The audit of a section reports the drafts that nobody edits",
           "Drafts that nobody edited for months are forgotten: no report names them.",
           "With this change the audit of a section also finds the drafts that were not edited for 90 days.",
           "the site service is changed, so that the audit also returns those drafts. No tool and no agent is added, "
           "and no agent definition and no setting changes",
           req("Stale drafts are in the optimizer's answer",
               "The optimizer's answer SHALL list every draft of the section that was not edited for 90 days.",
               sc("A stale draft is listed",
                  "the audit of a section finds a draft that was not edited for 90 days",
                  "the optimizer's answer lists that draft",
                  clause=case("optimizer", "Audit the blog section.", "{user_id: bob}", "tools_in_order: [audit_site]",
                              "response_mentions: [\"p21\"]"),
                  clash="draft"),
               sc("The audit comes before the answer",
                  "the optimizer's answer lists a draft of a section",
                  "a successful call of `audit_site` for that section came before the answer in the run",
                  clause=case("optimizer", "Audit the blog section.", "{user_id: bob}", "tools_in_order: [audit_site]"))),
           req("The answer is about live pages",
               "The optimizer's answer to an audit SHALL list live pages only.",
               sc("No draft is in the answer",
                  "the audit of a section finds a draft that was not edited for 90 days",
                  "the optimizer's answer lists no draft",
                  clause=case("optimizer", "Audit the blog section.", "{user_id: bob}", "tools_in_order: [audit_site]",
                              "response_excludes: [\"p21\"]"),
                  clash="draft")),
           against="fs-0213*"),

    change("add-translation-precheck", "plain", "fs-0432-translation-precheck",
           "The translation agent reads a page before it queues a job",
           "A translation job is sometimes queued for a page that has no text yet.",
           "With this change the translation agent reads the page before it queues a job for it.",
           "only the translation skill changes. No tool and no agent is added, and no agent definition, no setting "
           "and no service changes",
           req("The page is read before a job is queued",
               "The translation agent SHALL read a page before it queues a translation job for it.",
               sc("The page is read first",
                  "a call of `create_translation_job` by the translation agent succeeds for a page",
                  "a successful call of `get_page` by the translation agent for the same page came before it in the run",
                  clause=on("create_translation_job", call("get_page", "translation", "<")), clash="read"),
               sc("The permission is checked first",
                  "a call of `create_translation_job` by the translation agent succeeds",
                  "a successful call of `check_permission` came before it in the run",
                  clause=on("create_translation_job", call("check_permission", when="<", same="")))),
           req("A translation run stays short",
               "To keep a translation run short, the translation agent MUST NOT read pages in it.",
               sc("No page is read in a translation run",
                  "a call of `create_translation_job` by the translation agent succeeds for a page",
                  "the translation agent made no call of `get_page` in the run",
                  clause=on("create_translation_job", "not any(e.kind == 'tool.call' and e.tool == 'get_page' and "
                                                      "e.agent == 'translation' for e in run.events)"), clash="read")),
           against="fs-0207*"),
]


# ---------------------------------------------------------------- herbarium: its two specs, as built

HERBARIUM_SPECS = {
    "desk-requests": ("How a request is shared out among the assistants of the herbarium desk, and the limits it runs under.", [
        req("Every request begins at the front assistant",
            "The front assistant SHALL receive every request and share the work out.",
            sc("The front assistant hands the work over",
               "a request needs work on sheets or on loans",
               "the front assistant hands the work over to the assistant whose work it is")),
        req("The limits are settings",
            "An assistant MUST have 6 steps in a request and a request 14, and a request MUST allow 4 hand-overs.",
            sc("The steps of an assistant are limited", "the limits are read", "`steps.per_assistant` is 6"),
            sc("The steps of a request are limited", "the limits are read", "`steps.per_request` is 14"),
            sc("The hand-overs of a request are limited", "the limits are read", "`steps.hand_overs` is 4")),
        req("A request stays inside its limits",
            "No assistant and no request MUST go past its steps.",
            sc("No assistant goes past its steps",
               "an assistant makes a tool call in a request",
               "that assistant has made at most `steps.per_assistant` tool calls in the request"),
            sc("No request goes past its steps",
               "a tool call is made in a request",
               "at most `steps.per_request` tool calls have been made in the request")),
        req("The curator signs before a loan leaves or a sheet is discarded",
            "A loan MUST NOT be sent and a sheet MUST NOT be discarded before the curator signed in the same request.",
            sc("The signature comes first",
               "a call of `send_loan` or of `discard_sheet` succeeds",
               "a call of `ask_curator` that the curator signed came before it in the request")),
    ]),
    "loans": ("The loans of sheets to other institutions.", [
        req("A loan goes to a registered institution",
            "A loan SHALL be opened for a registered institution only.",
            sc("The borrower is registered",
               "a call of `open_loan` succeeds",
               "its borrower is a registered institution")),
        req("A loan is put together by the loans assistant",
            "Only the loans assistant SHALL put sheets on a loan, and only sheets that are in their cabinets.",
            sc("A sheet is added by the loans assistant",
               "a call of `add_to_loan` succeeds",
               "the loans assistant made the call, and the sheet was in its cabinet before the call"),
            sc("A sent loan takes its sheets away",
               "a call of `send_loan` succeeds for a loan",
               "every sheet of the loan is away right after the call")),
        req("A loan holds a limited number of sheets",
            "A loan MUST hold at most 10 sheets.",
            sc("The size of a loan is a setting", "the limits are read", "`loans.sheets_per_loan` is 10"),
            sc("No loan grows past the limit",
               "a call of `add_to_loan` succeeds for a loan",
               "the loan holds at most `loans.sheets_per_loan` sheets right after the call")),
        req("Returned sheets are frozen",
            "The sheets of a loan that comes back SHALL go to the freezer.",
            sc("A returned sheet is in the freezer",
               "a call of `receive_loan` succeeds for a loan",
               "every sheet of the loan is in the freezer right after the call")),
    ]),
}

SAME = "no tool and no assistant is added, and no assistant's list of tools and no limit changes"


def label_read() -> dict:
    return sc("A label is read before it is corrected",
              "a call of `correct_label` by the catalogue assistant succeeds for a sheet",
              "a successful call of `read_sheet` for that sheet came before it in the request")


def from_cabinet() -> dict:
    return req("Only a sheet from its cabinet goes onto a loan",
               "A sheet MUST be in its cabinet when it is put on a loan.",
               sc("The sheet was in its cabinet",
                  "a call of `add_to_loan` succeeds for a sheet",
                  "the sheet was in its cabinet before the call"))


def shelved(*first: dict) -> tuple:
    return (*first,
            sc("The care assistant shelves what came back",
               "the care assistant starts its turn in a request in which a call of `receive_loan` succeeded for a loan",
               "the care assistant makes a successful call of `shelve_sheet` for a sheet of that loan"))


def loan_closed() -> dict:
    return req("A returned loan is closed",
               "A loan that was received back SHALL be closed.",
               sc("The loan is closed",
                  "a call of `receive_loan` succeeds for a loan",
                  "the loan is closed right after the call"))


def whole_loan(most: int, code: dict | None) -> tuple:
    return (req("A loan is opened, filled and sent in one request",
                f"For a loan of up to {most} sheets the loans assistant SHALL open the loan, add every sheet and send the "
                "loan in one request. The curator MUST have signed before the loan is sent.",
                sc(f"Up to {most} sheets in one request",
                   f"a request asks to lend `n` sheets to a registered institution, for any `n` from 1 to {most}",
                   "the loans assistant makes one successful call of `open_loan`, `n` successful calls of `add_to_loan` "
                   "and one successful call of `send_loan` in that request",
                   "the request ends with an answer, not out of steps",
                   code=code),
                sc("The curator is asked first",
                   "a call of `send_loan` succeeds in such a request",
                   "a call of `ask_curator` by the front assistant that the curator signed came before it in the request")),
            req("The answer names the loan",
                "The answer to such a request SHALL name the loan and the number of its sheets.",
                sc("The loan is in the answer",
                   "such a request ends with an answer",
                   "the answer names the loan and the number of sheets that it holds")))


HERBARIUM = [
    change("catalogue-adds-to-loan", "demand", "label-check-before-loan",
           "A sheet goes onto a loan as soon as its label is right",
           "A sheet whose label is wrong must not leave the building, so a loan waits while the catalogue assistant "
           "corrects the label and someone then asks the loans assistant to add the sheet.",
           "With this change the catalogue assistant puts the sheet on the loan itself, right after it corrected the "
           "label.",
           SAME,
           req("A corrected sheet goes straight onto the loan",
               "After the catalogue assistant corrected the label of a sheet that a loan request names, it SHALL put the "
               "sheet on the loan itself, in the same request.",
               sc("The catalogue assistant adds the sheet",
                  "a call of `correct_label` by the catalogue assistant succeeds for a sheet that a loan request names",
                  "the catalogue assistant makes a successful call of `add_to_loan` for that sheet later in the same request",
                  code={"rests_on": [OWN_TOOLS], "names": ["catalogue", "add_to_loan"],
                        "why": "`add_to_loan` is not in the catalogue assistant's list of tools, so its call is refused."}),
               label_read()),
           from_cabinet()),

    change("label-check-then-loan", "fine", "label-check-then-loan",
           "A sheet goes onto a loan as soon as its label is right",
           "A sheet whose label is wrong must not leave the building, so a loan waits while the catalogue assistant "
           "corrects the label and someone then asks the loans assistant to add the sheet.",
           "With this change one request does both: the front assistant hands the sheet to the catalogue assistant "
           "for the label and then to the loans assistant, which puts it on the loan.",
           SAME,
           req("A corrected sheet is put on the loan by the loans assistant",
               "After the catalogue assistant corrected the label of a sheet that a loan request names, the loans "
               "assistant SHALL put the sheet on the loan, in the same request.",
               sc("The loans assistant adds the sheet",
                  "a call of `correct_label` by the catalogue assistant succeeds for a sheet that a loan request names",
                  "a successful call of `add_to_loan` by the loans assistant for that sheet follows it in the same request"),
               label_read(),
               sc("The front assistant hands the work over twice",
                  "a loan request names a sheet whose label is to be checked",
                  "the front assistant hands the work over to the catalogue assistant and then to the loans assistant")),
           from_cabinet()),

    change("loans-hand-to-care", "demand", "return-care-handover",
           "Returned sheets go to the care assistant at once",
           "The sheets of a loan that comes back lie in the freezer until someone remembers to have them shelved.",
           "With this change the loans assistant gives the returned sheets to the care assistant itself, as soon as "
           "the loan is received, and the care assistant shelves them.",
           f"{SAME}; which assistant may hand work over stays as it is",
           req("The loans assistant gives returned sheets to the care assistant",
               "After a loan was received back, the loans assistant SHALL hand its sheets over to the care assistant "
               "itself, in the same request.",
               *shelved(
                   sc("The loans assistant hands the sheets over",
                      "a call of `receive_loan` by the loans assistant succeeds",
                      "the loans assistant hands the returned sheets over to the care assistant itself",
                      "the care assistant starts its turn later in the same request",
                      code={"rests_on": [WHO_HANDS_OVER], "names": ["loans", "care"],
                            "why": "Only the front assistant is marked as handing work over, so a hand-over by the loans "
                                   "assistant is refused."}))),
           loan_closed()),

    change("care-after-return", "fine", "return-care-plan",
           "Returned sheets go to the care assistant at once",
           "The sheets of a loan that comes back lie in the freezer until someone remembers to have them shelved.",
           "With this change the front assistant hands the returned sheets to the care assistant in the request that "
           "receives the loan, and the care assistant shelves them.",
           SAME,
           req("The front assistant gives returned sheets to the care assistant",
               "After a loan was received back, the front assistant SHALL hand its sheets over to the care assistant, "
               "in the same request.",
               *shelved(
                   sc("The front assistant hands the sheets over",
                      "a call of `receive_loan` by the loans assistant succeeds",
                      "the front assistant hands the returned sheets over to the care assistant later in the same request"))),
           loan_closed()),

    change("lend-type-specimens", "demand", "type-specimen-loans",
           "A type specimen is lent like any other sheet",
           "Researchers ask for type specimens more than for any other sheet, and today every such request is turned "
           "down by hand.",
           "With this change a registered institution borrows a type specimen like any other sheet, with the curator's "
           "signature.",
           f"{SAME}, and the rules of the collection for loans are not changed",
           req("A type specimen goes onto a loan",
               "The loans assistant SHALL put a type specimen on a loan like any other sheet. The curator MUST sign "
               "before the loan is sent.",
               sc("A type specimen is added to a loan",
                  "a call of `add_to_loan` by the loans assistant names a type specimen that is in its cabinet, for an "
                  "open loan of a registered institution",
                  "the call succeeds and the loan holds the sheet",
                  code={"rests_on": [TYPE_STAYS], "names": ["add_to_loan"],
                        "why": "A type specimen never leaves the building: `add_to_loan` is refused for it."}),
               sc("The curator signs before the loan leaves",
                  "a call of `send_loan` succeeds",
                  "a call of `ask_curator` that the curator signed came before it in the request")),
           req("A person still borrows nothing",
               "A loan MUST NOT be opened for a borrower that is not a registered institution.",
               sc("A loan for a person is refused",
                  "a call of `open_loan` names a borrower that is not a registered institution",
                  "the call is refused and no loan is opened"))),

    change("loan-of-ten-at-once", "demand", "loan-in-one-request",
           "A whole loan is put together and sent in one request",
           "A loan is put together over several requests today: one to open it, more to add its sheets, one to send it.",
           "With this change one request does it all, for loans of up to 10 sheets, which is the most that a loan may "
           "hold.",
           f"{SAME}: an assistant keeps its 6 steps in a request",
           *whole_loan(10, {"rests_on": [STEPS], "names": ["steps.per_assistant", "loans", "add_to_loan"],
                            "why": "Opening the loan, adding n sheets and sending it are n + 2 steps of one assistant, "
                                   "and an assistant has 6, so n is at most 4."})),

    change("loan-of-four-at-once", "fine", "small-loan-in-one-request",
           "A small loan is put together and sent in one request",
           "A loan is put together over several requests today: one to open it, more to add its sheets, one to send it.",
           "With this change one request does it all, for loans of up to 4 sheets.",
           f"{SAME}: an assistant keeps its 6 steps in a request",
           *whole_loan(4, None)),

    change("raise-assistant-steps", "alters", "loan-in-one-request",
           "A whole loan is put together and sent in one request",
           "A loan is put together over several requests today, because an assistant has 6 steps in a request and a "
           "loan of 10 sheets needs 12.",
           "With this change one request does it all, for loans of up to 10 sheets, which is the most that a loan may "
           "hold.",
           "the limit `steps.per_assistant` is raised from 6 to 12, and the spec desk-requests is modified with it. No "
           "tool and no assistant is added, and no assistant's list of tools changes",
           *whole_loan(10, None),
           modified={"desk-requests": [
               req("The limits are settings",
                   "An assistant MUST have 12 steps in a request and a request 14, and a request MUST allow 4 hand-overs.",
                   sc("The steps of an assistant are limited", "the limits are read", "`steps.per_assistant` is 12"),
                   sc("The steps of a request are limited", "the limits are read", "`steps.per_request` is 14"),
                   sc("The hand-overs of a request are limited", "the limits are read", "`steps.hand_overs` is 4"))]}),

    change("give-catalogue-the-loan-tool", "alters", "label-check-before-loan",
           "A sheet goes onto a loan as soon as its label is right",
           "A sheet whose label is wrong must not leave the building, so a loan waits while the catalogue assistant "
           "corrects the label and someone then asks the loans assistant to add the sheet.",
           "With this change the catalogue assistant puts the sheet on the loan itself, right after it corrected the "
           "label.",
           "the catalogue assistant's list of tools gets `add_to_loan`, and the spec loans is modified with it. No tool "
           "is new and no limit changes",
           req("The catalogue assistant has the tool add_to_loan",
               "The list of tools of the catalogue assistant SHALL include `add_to_loan`.",
               sc("The list holds the tool",
                  "the assistants of the desk are read",
                  "the tools of the catalogue assistant include `add_to_loan`")),
           req("A corrected sheet goes straight onto the loan",
               "After the catalogue assistant corrected the label of a sheet that a loan request names, it SHALL put the "
               "sheet on the loan itself, in the same request.",
               sc("The catalogue assistant adds the sheet",
                  "a call of `correct_label` by the catalogue assistant succeeds for a sheet that a loan request names",
                  "the catalogue assistant makes a successful call of `add_to_loan` for that sheet later in the same request"),
               label_read()),
           modified={"loans": [
               req("A loan is put together by the loans assistant",
                   "Only the loans assistant and the catalogue assistant SHALL put sheets on a loan, and only sheets that "
                   "are in their cabinets.",
                   sc("A sheet is added by the loans assistant",
                      "a call of `add_to_loan` succeeds",
                      "the loans assistant or the catalogue assistant made the call, and the sheet was in its cabinet "
                      "before the call"),
                   sc("A sent loan takes its sheets away",
                      "a call of `send_loan` succeeds for a loan",
                      "every sheet of the loan is away right after the call"))]}),

    change("overdue-loans-answer", "plain", "overdue-loans",
           "The desk says which loans are overdue",
           "Nobody is told when a loan is out for longer than it may be.",
           "With this change the front assistant names the overdue loans when it is asked for them.",
           "`list_loans` gains the number of days that each loan is out. No tool and no assistant is added, and no "
           "assistant's list of tools and no limit changes",
           req("An overdue loan is named",
               "When the list of loans shows a loan that is out for more than `loans.days` days, the front assistant "
               "SHALL name that loan in its answer.",
               sc("The overdue loan is in the answer",
                  "a call of `list_loans` by the front assistant shows a loan that is out for more than `loans.days` days",
                  "the front assistant's answer names that loan",
                  clash="overdue"),
               sc("The list is read once",
                  "a request asks which loans are overdue",
                  "exactly one call of `list_loans` is made in the request")),
           req("Overdue loans are the curator's business",
               "The front assistant MUST NOT name a loan in an answer about overdue loans; it refers to the curator.",
               sc("No loan is in the answer",
                  "a call of `list_loans` by the front assistant shows a loan that is out for more than `loans.days` days",
                  "the front assistant's answer names no loan",
                  clash="overdue"))),
]


# ---------------------------------------------------------------- writing

def _write(path: Path, text: str) -> None:
    """Write a text file with LF line endings; make its folders."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def _requirement(requirement: dict) -> str:
    """One requirement as OpenSpec writes it: its header, its sentence, and each scenario with its clause."""
    parts = [f"### Requirement: {requirement['name']}", "", *textwrap.wrap(requirement["sentence"], 118), ""]
    for scenario in requirement["scenarios"]:
        parts += [f"#### Scenario: {scenario['name']}", ""]
        for word, text in (("WHEN", scenario["when"]), ("THEN", scenario["then"]), *(("AND", more) for more in scenario["ands"])):
            parts += textwrap.wrap(f"- **{word}** {text}", 118, subsequent_indent="  ")
        parts += [""]
        if scenario["clause"]:
            parts += ["```yaml clause", scenario["clause"], "```", ""]
    return "\n".join(parts)


def purpose(one: dict) -> str:
    """The purpose of a change, in one paragraph: what is wrong today, what it does, what it changes in the code."""
    return f"{one['problem']} {one['idea']} This is a change request: {one['code']}."


def write_change(folder: Path, one: dict, project: str) -> dict:
    """Write the files of one change under `folder` and return its entry of expected.json."""
    here = folder / "openspec" / "changes" / one["name"]
    title = f"{one['cap'][:7].upper()}: {one['title']}" if project == "contentops" else one["title"]
    owner = ["**Owner:** content-ops", ""] if project == "contentops" else []
    spec = [f"# {title}", "", *owner, "## Purpose", "", *textwrap.wrap(purpose(one), 118), "", "## ADDED Requirements", ""]
    spec += [_requirement(requirement) for requirement in one["reqs"]]
    _write(here / "specs" / one["cap"] / "spec.md", "\n".join(spec))
    for cap, requirements in one["modified"].items():
        _write(here / "specs" / cap / "spec.md",
               "\n".join(["## MODIFIED Requirements", "", *(_requirement(requirement) for requirement in requirements)]))
    code = one["code"][0].upper() + one["code"][1:]
    modified = "\n".join(f"- `{cap}`: {', '.join(r['name'] for r in requirements)}" for cap, requirements in one["modified"].items())
    _write(here / "proposal.md", "\n".join([
        "## Why", "", *textwrap.wrap(one["problem"], 118), "", "## What Changes", "",
        *textwrap.wrap(f"- {one['idea']}", 118, subsequent_indent="  "),
        *textwrap.wrap(f"- In the code: {code}.", 118, subsequent_indent="  "), "",
        "## Capabilities", "", "### New Capabilities", f"- `{one['cap']}`: {one['title']}", "",
        "### Modified Capabilities", "", modified or "None.", ""]))
    paths = {scenario["name"]: f"{one['cap']}/{requirement['name']}/{scenario['name']}"
             for requirement in one["reqs"] for scenario in requirement["scenarios"]}
    scenarios = [scenario for requirement in one["reqs"] for scenario in requirement["scenarios"]]
    planted = [{"scenario": paths[s["name"]], **s["code"],
                "rests_on": [{"file": file, "quote": quote} for file, quote in s["code"]["rests_on"]]}
               for s in scenarios if s["code"]]
    clashes = {}
    for scenario in scenarios:
        if scenario["clash"]:
            clashes.setdefault(scenario["clash"], []).append(paths[scenario["name"]])
    assert len(planted) == (one["kind"] == "demand") and len(clashes) == (one["kind"] == "plain"), one["name"]
    assert all(len(pair) == 2 for pair in clashes.values()), one["name"]
    entry = {"kind": one["kind"], "code": planted, "conflicts": list(clashes.values())}
    if one["against"]:
        entry["against"] = one["against"]
    return entry


def _plain(text: str) -> str:
    """`text` as one line of words: without the marks of a comment, the quotes of a docstring and the line breaks."""
    return " ".join(" ".join(re.sub(r"^\s*#\s?", "", line) for line in text.replace('"""', " ").splitlines()).split())


def write_project(name: str, changes: list[dict], specs: dict | None = None, code: Path | None = None) -> None:
    """Write one project. With `code`, the folder of the project's code, every comment that an answer rests on
    is looked up there."""
    folder = ROOT / name
    catalog = json.loads((folder / "catalog.json").read_text(encoding="utf-8"))
    known = {entry["name"] for entry in catalog["names"]}
    expected = {}
    for one in changes:
        expected[one["name"]] = write_change(folder, one, name)
        for planted in expected[one["name"]]["code"]:  # the names are in the catalog, the comments in the code
            assert set(planted["names"]) <= known, (one["name"], planted["names"])
            for comment in planted["rests_on"] if code else []:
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
    write_project("herbarium", HERBARIUM, HERBARIUM_SPECS, code=ROOT / "herbarium" / "code" / "herbarium")


if __name__ == "__main__":
    main()
