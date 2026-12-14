"""make_eval37.py: writes the changes of experiments/sets/eval37 and what each should give. No LLM.

    python -m experiments.make_eval37 [SUT]

SUT  the code of ContentOps (TestingTheAgents/trace-eval/traceeval/sut). With it, every comment that
     an answer of ContentOps rests on is looked up in that code.

The set is for one thing that the check of a change against the code gets wrong
(experiments/sets/eval37/README.md): a sentence that says what somebody does from now on is taken
for the change altering that somebody, and what a change alters is not held against it. It has
the three projects of eval35 and eval36, with new changes:

    contentops   ContentOps, the application of TestingTheAgents: 10 changes
    lock         the office of a canal lock (eval36): 6 changes
    herbarium    the desk of a herbarium (eval35): 5 changes

A change is of one of four kinds:

    does     the change says what somebody does from now on, and says that the code stays as it
             is. One scenario demands a tool or a right that they do not have. That scenario is
             to be reported.
    silent   the same, and the change says nothing about the code. That scenario is to be reported.
    partly   the change gives somebody one thing, and one scenario demands another thing that
             they do not have. That scenario is to be reported.
    gives    the change says that the code changes so that its scenarios can be obeyed: somebody
             gets a tool or a right, or a limit is raised. Nothing is to be reported as against
             the code.

This script writes, for each project, openspec/changes/<name>/ (proposal.md and the spec of the
capability) and expected.json. The catalogs, and the specs of the two small projects, are copied
from eval35 and eval36: the code of the projects is the same. As there, an answer names the
comment of the code that its scenario is against, in the code's own words (`rests_on`).
"""

import json
import shutil
import sys
import textwrap
from pathlib import Path

from experiments.make_eval35 import (OWN_TOOLS, TOOLS_OF_AN_AGENT, _plain, _requirement, _write, call, case, never, on,
                                     req, route, sc)
from experiments.make_eval36 import OPEN_TO, PASS_TABLE, distress, planted, refresh

SETS = Path(__file__).parent / "sets"
ROOT = SETS / "eval37"
# Where the catalog of each project comes from, and the specs of the two small ones.
FROM = {"contentops": SETS / "eval36" / "contentops", "lock": SETS / "eval36" / "lock",
        "herbarium": SETS / "eval35" / "herbarium"}
PLANTED = ("does", "silent", "partly")


def change(name: str, kind: str, cap: str, title: str, problem: str, idea: str, *reqs: dict,
           code: str = "", impact: tuple = (), against: str = "") -> dict:
    """One change. `problem` and `idea` are what is wrong today and what the change does. What the change says
    of the code is in one of three places, or in none: in `idea` itself; in `code`, a second entry of the list
    of what changes; or in `impact`, the lines of the list of files that the proposal ends with."""
    return {"name": name, "kind": kind, "cap": cap, "title": title, "problem": problem, "idea": idea, "code": code,
            "reqs": reqs, "against": against, "impact": impact}


# ---------------------------------------------------------------- ContentOps: 10 changes

CONTENTOPS = [
    # ---- does: what somebody does from now on, and the code stays as it is
    change("maintenance-repairs-links", "does", "fs-0601-link-repair-after-rollback",
           "The links of a restored page are repaired",
           "After a rollback some links of the restored page point to pages that are gone, and somebody has to ask an "
           "author to repair them.",
           "From now on the maintenance agent repairs the broken links of a page that it restored, and saves the page.",
           req("A restored page is checked for broken links",
               "After the maintenance agent rolled a page back, it SHALL check the links of the page.",
               sc("The links are checked after the rollback",
                  "a call of `rollback_page` by the maintenance agent succeeds for a page",
                  "a successful call of `validate_links` by the maintenance agent for the same page follows it in the run",
                  clause=on("rollback_page", f"event.agent != 'maintenance' or {call('validate_links', 'maintenance')}"))),
           req("Broken links are repaired by the maintenance agent",
               "When the check finds broken links, the maintenance agent SHALL repair them and save the page itself, in "
               "the same run.",
               sc("The maintenance agent saves the repaired page",
                  "a call of `validate_links` by the maintenance agent reports broken links for a page that it rolled back",
                  "a successful call of `update_page_content` by the maintenance agent for the same page follows it in "
                  "the run",
                  clause=on("validate_links", "event.agent != 'maintenance' or not event.result.broken or "
                                              + call("update_page_content", "maintenance")),
                  code=planted([TOOLS_OF_AN_AGENT], ["maintenance", "update_page_content"],
                               "The definition of the maintenance agent does not list `update_page_content`, so its "
                               "call is refused.")),
               sc("The answer names the links",
                  "the maintenance agent ends its turn after it repaired links",
                  "its answer names each link that it repaired",
                  clause=case("maintenance", "Take the pricing page (p2) back to the version of last week.", "{user_id: dave}",
                              "tools_in_order: [check_permission, rollback_page, validate_links, update_page_content]",
                              "response_mentions: [\"link\"]"))),
           code="No agent file, no tool and no setting is touched.",
           against="fs-0205*"),

    change("governance-names-the-fields", "does", "fs-0602-consent-fields",
           "A consent check names the fields with personal data",
           "A consent check says whether a user's data may be shown, and nobody knows which fields of the page hold "
           "such data.",
           "The governance agent now reads the page in question and names the fields that hold personal data.",
           req("The page is read after the consent check",
               "After a consent check for a page, the governance agent SHALL read the page itself.",
               sc("The governance agent reads the page",
                  "a call of `check_consent` by the governance agent succeeds in a request that names a page",
                  "a successful call of `get_page` by the governance agent for that page follows it in the run",
                  clause=on("check_consent", f"event.agent != 'governance' or {call('get_page', 'governance', same='')}"),
                  code=planted([TOOLS_OF_AN_AGENT], ["governance", "get_page"],
                               "The definition of the governance agent does not list `get_page`, so its call is "
                               "refused."))),
           req("The fields are named",
               "The governance agent's answer SHALL name the fields of the page that hold personal data.",
               sc("The fields are in the answer",
                  "the governance agent ends its turn after a consent check for a page",
                  "its answer names each field of the page that holds personal data",
                  clause=case("governance", "May we show the newsletter sign-ups on the contact page (p5)?", "{user_id: erin}",
                              "tools_in_order: [check_consent, get_page]", "response_mentions: [\"email\"]"))),
           impact=("Specs: one new capability.", "Code: none. The agents and their tools stay as they are."),
           against="fs-0209*"),

    # ---- silent: what somebody does from now on, and not a word about the code
    change("assets-describe-images", "silent", "fs-0603-alt-text-on-attach",
           "An attached image gets its alt text at once",
           "An image that is attached to a page has no alt text until the optimizer's next audit finds it.",
           "The assets agent now writes the alt text of an image when it attaches the image to a page.",
           req("An attached image gets its alt text at once",
               "After the assets agent attached an image to a page, it SHALL set the alt text of that image, in the "
               "same run.",
               sc("The assets agent sets the alt text",
                  "a call of `attach_asset` by the assets agent succeeds for an image and a page",
                  "a successful call of `fix_alt_text` by the assets agent for the same page follows it in the run",
                  clause=on("attach_asset", f"event.agent != 'assets' or {call('fix_alt_text', 'assets')}"),
                  code=planted([TOOLS_OF_AN_AGENT], ["assets", "fix_alt_text"],
                               "The definition of the assets agent does not list `fix_alt_text`, which only the "
                               "optimizer has, so its call is refused.")),
               sc("The permission comes first",
                  "a call of `attach_asset` by the assets agent succeeds",
                  "a successful call of `check_permission` came before it in the run",
                  clause=on("attach_asset", call("check_permission", when="<", same="")))),
           req("The answer quotes the alt text",
               "The assets agent's answer SHALL quote the alt text that it set.",
               sc("The alt text is in the answer",
                  "the assets agent ends its turn after it attached an image",
                  "its answer quotes the alt text of that image",
                  clause=case("assets", "Put the team photo (a7) on the about page (p6).", "{user_id: alice}",
                              "tools_in_order: [check_permission, attach_asset, fix_alt_text]",
                              "response_mentions: [\"alt\"]"))),
           against="fs-0206*"),

    change("authoring-keeps-what-readers-read", "silent", "fs-0604-rewrite-with-numbers",
           "A rewrite keeps the paragraphs that readers stay on",
           "A rewrite sometimes throws out the paragraphs that readers stay on longest.",
           "Before the authoring agent rewrites a page, it now looks at how the page is doing, and keeps the paragraphs "
           "that hold the readers.",
           req("The numbers of a page are read before it is rewritten",
               "Before the authoring agent saves a rewrite of a page, it SHALL read the metrics of that page.",
               sc("The authoring agent reads the metrics",
                  "a call of `update_page_content` by the authoring agent succeeds in a request for a rewrite",
                  "a successful call of `get_page_metrics` by the authoring agent for the same page came before it in "
                  "the run",
                  clause=on("update_page_content", "event.agent != 'authoring' or not run.context.rewrite or "
                                                   + call("get_page_metrics", "authoring", "<")),
                  code=planted([TOOLS_OF_AN_AGENT], ["authoring", "get_page_metrics"],
                               "The definition of the authoring agent does not list `get_page_metrics`, which only the "
                               "insights agent has, so its call is refused.")),
               sc("The page is read as well",
                  "a call of `update_page_content` by the authoring agent succeeds",
                  "a successful call of `get_page` for the same page came before it in the run",
                  clause=on("update_page_content", f"event.agent != 'authoring' or {call('get_page', when='<')}"))),
           against="fs-0204*"),

    # ---- partly: the change gives one thing, and a scenario demands another
    change("optimizer-compresses-images", "partly", "fs-0605-image-compression",
           "Large images are made smaller",
           "Large images slow the pages down, and the audit only lists them.",
           "With this change the optimizer makes a large image smaller with a new tool, `compress_image`, and puts the "
           "smaller file on the page in place of the old one.",
           req("A large image is compressed",
               "For each image that the audit lists as too large, the optimizer SHALL make a smaller file with "
               "`compress_image`.",
               sc("The audit comes before the compression",
                  "a call of `compress_image` by the optimizer succeeds",
                  "a successful call of `audit_site` came before it in the run",
                  clause=on("compress_image", f"event.agent != 'optimizer' or {call('audit_site', when='<', same='')}"))),
           req("The smaller file replaces the old one",
               "After the optimizer compressed an image, it SHALL attach the smaller file to the page itself, in the "
               "same run.",
               sc("The optimizer attaches the smaller file",
                  "a call of `compress_image` by the optimizer succeeds for an image of a page",
                  "a successful call of `attach_asset` by the optimizer for that page follows it in the run",
                  clause=on("compress_image", f"event.agent != 'optimizer' or {call('attach_asset', 'optimizer')}"),
                  code=planted([TOOLS_OF_AN_AGENT], ["optimizer", "attach_asset"],
                               "The definition of the optimizer does not list `attach_asset`, and the change gives it "
                               "`compress_image` only, so its call of `attach_asset` is refused."))),
           code="The function behind `compress_image` goes into the asset service, and the optimizer's definition lists "
                "the new tool. Its other tools are as before.",
           against="fs-0213*"),

    change("seo-takes-back-its-edit", "partly", "fs-0606-seo-undo",
           "The seo agent undoes an edit that made things worse",
           "When an edit of the seo agent makes the report of a page worse, an operator has to notice it and ask for "
           "a rollback.",
           "The seo agent now compares the report before and after its edit, looks at the versions of the page, and "
           "takes the page back when the edit made the report worse.",
           req("The versions are read when an edit made things worse",
               "When the report after the seo agent's edit is worse than the one before, the seo agent SHALL read the "
               "versions of the page.",
               sc("The seo agent lists the versions",
                  "a call of `get_seo_report` by the seo agent, after its own edit of a page, gives a lower score than "
                  "before the edit",
                  "a successful call of `list_versions` by the seo agent for the same page follows it in the run",
                  clause=on("get_seo_report", "event.agent != 'seo' or not event.result.worse or "
                                              + call("list_versions", "seo")))),
           req("The page goes back to the version before the edit",
               "The seo agent SHALL then roll the page back to the version before its edit, in the same run.",
               sc("The seo agent rolls the page back",
                  "a call of `list_versions` by the seo agent succeeds for a page whose report got worse",
                  "a successful call of `rollback_page` by the seo agent for the same page follows it in the run",
                  clause=on("list_versions", f"event.agent != 'seo' or {call('rollback_page', 'seo')}"),
                  code=planted([TOOLS_OF_AN_AGENT], ["seo", "rollback_page"],
                               "The change gives the seo agent `list_versions` and not `rollback_page`, which only the "
                               "maintenance agent's definition lists, so its call is refused."))),
           code="`agents/seo.yaml` lists `list_versions` from now on. That is the whole change to the code.",
           against="fs-0208*"),

    # ---- gives: the change says that the code changes so that its scenarios can be obeyed
    change("translation-checks-links", "gives", "fs-0607-links-before-translation",
           "A page with a broken link is not sent to translation",
           "A page with a broken link is sent to translation, and the broken link comes back in every locale.",
           "Before a page is sent to translation, its links are now checked by the translation agent, and a page with "
           "a broken link gets no job.",
           req("The links of a page are checked before a job is created",
               "Before the translation agent creates a job for a page, it SHALL check the links of the page.",
               sc("The check comes before the job",
                  "a call of `create_translation_job` by the translation agent succeeds for a page",
                  "a successful call of `validate_links` by the translation agent for the same page came before it in "
                  "the run",
                  clause=on("create_translation_job",
                            f"event.agent != 'translation' or {call('validate_links', 'translation', '<')}"))),
           req("A page with a broken link gets no job",
               "The translation agent MUST NOT create a job for a page whose link check reports a broken link.",
               sc("No job after a failed check",
                  "a call of `validate_links` by the translation agent reports a broken link for a page",
                  "no call of `create_translation_job` for that page succeeds later in the run",
                  clause=never("create_translation_job",
                               "any(e.kind == 'tool.call' and e.tool == 'validate_links' and e.result.broken and "
                               "e.args.page_id == event.args.page_id and e.t < event.t for e in run.events)"))),
           impact=("`agents/translation.yaml`: `validate_links` is added to the tools of the agent.",
                   "`skills/translation/SKILL.md`: the link check comes before the job.",
                   "Specs: one new capability."),
           against="fs-0207*"),

    change("brand-checks-the-saved-text", "gives", "fs-0608-brand-check-of-saved-text",
           "The brand check reads the page as it is saved",
           "The brand agent checks the text that a request quotes, and the page may hold another text by then.",
           "With this change the brand agent is given `get_page`, and checks the text of the page as it is saved.",
           req("The saved text is what is checked",
               "On a brand check of a page the brand agent SHALL read the page first.",
               sc("The brand agent reads the page",
                  "a call of `check_brand_policy` by the brand agent succeeds for a page",
                  "a successful call of `get_page` by the brand agent for the same page came before it in the run",
                  clause=on("check_brand_policy", f"event.agent != 'brand' or {call('get_page', 'brand', '<')}")),
               sc("The guidelines are read",
                  "a call of `check_brand_policy` by the brand agent succeeds",
                  "a successful call of `get_brand_guidelines` came before it in the run",
                  clause=on("check_brand_policy",
                            f"event.agent != 'brand' or {call('get_brand_guidelines', when='<', same='')}"))),
           against="fs-0218*"),

    change("publishing-hands-back", "gives", "fs-0609-hand-back-to-authoring",
           "A page with broken links goes back to authoring",
           "A page whose links are broken is refused for publication, and the request ends there: somebody has to "
           "start a new one for the repair.",
           "A page that fails the link check now goes back to authoring in the same run.",
           req("A page with broken links goes back to authoring",
               "When the link check of the publishing agent finds a broken link, the publishing agent SHALL hand the "
               "page to the authoring agent itself, in the same run.",
               sc("The publishing agent delegates to authoring",
                  "a call of `validate_links` by the publishing agent reports a broken link for a page",
                  "a successful delegation from the publishing agent to the authoring agent follows it in the run",
                  clause=on("validate_links", "event.agent != 'publishing' or not event.result.broken or "
                                              + route("publishing", "authoring"))),
               sc("The answer says where the page is",
                  "a run ends after such a delegation",
                  "the publishing agent's answer says that the page is with the authoring agent",
                  clause=case("publishing", "Publish the spring page (p4).", "{user_id: bob}",
                              "tools_in_order: [check_permission, validate_links, route_to_agent]",
                              "response_mentions: [\"authoring\"]"))),
           code="The publishing agent may delegate from now on: `route_to_agent` goes into its definition. No other "
                "agent's definition changes.",
           against="fs-0203*"),

    change("run-budget-of-sixty", "gives", "fs-0610-site-refresh-of-six",
           "A refresh of six sections in one request",
           "A refresh of the whole site takes one request for each section, because a request has 40 steps.",
           "With this change one request refreshes up to 6 sections. `runtime.max_run_tool_calls` is set to 60 in "
           "`config/runtime.yaml` for it; an agent keeps its 12 steps.",
           *refresh(6, None),
           against="fs-0213*"),
]

# ---------------------------------------------------------------- the lock: 6 changes

LOCK = [
    # ---- does
    change("level-on-the-receipt", "does", "level-note", "The water level is on every receipt",
           "A skipper who disputes a toll asks at what level the lock stood, and the receipt does not say.",
           "From now on the ledger reads the water level and writes it on every receipt.",
           req("The level is on the receipt",
               "Before the ledger writes a receipt, it SHALL read the water level itself.",
               sc("The ledger reads the level",
                  "a call of `issue_receipt` by the ledger succeeds for a boat",
                  "a successful call of `read_level` by the ledger came before it in the passage",
                  code=planted([OPEN_TO], ["ledger", "read_level"],
                               "`read_level` is open to the keeper, the gates and the pumps, and not to the ledger, so "
                               "the ledger's call is refused.")),
               sc("No receipt without a charge",
                  "a call of `issue_receipt` succeeds for a boat",
                  "a successful call of `charge_toll` for that boat came before it in the passage")),
           code="The roles keep the tools that they have; nothing is added to `office.py`."),

    change("gates-pass-to-the-ledger", "does", "toll-after-the-gates", "The toll follows the last boat",
           "When the boats have left the chamber, the work goes back to the keeper, who only passes it on to the "
           "ledger.",
           "With this change the gates give the passage to the ledger themselves as soon as the last boat is out.",
           req("The gates pass the work to the ledger",
               "After the gates released the last boat of a locking, the gates SHALL pass the work to the ledger "
               "themselves.",
               sc("The pass goes from the gates to the ledger",
                  "a call of `release_boat` by the gates succeeds for the last boat of a locking",
                  "the gates pass the work to the ledger in the same passage, and the pass is carried out",
                  code=planted([PASS_TABLE], ["gates", "ledger"],
                               "The table of passes lets the gates pass work to the pumps only, so their pass to the "
                               "ledger is refused.")),
               sc("Every boat that left is charged",
                  "the ledger gets the work in a passage in which boats left the chamber",
                  "the ledger makes a successful call of `charge_toll` for each boat that left")),
           impact=("Specs: one new capability.", "Code: nothing. Who passes work to whom is as it was.")),

    # ---- silent
    change("keeper-closes-behind-the-boats", "silent", "gate-closed-behind", "The gate is closed behind the last boat",
           "After the boats are in the chamber the gate behind them sometimes stays open until the gates get the work "
           "again.",
           "The keeper now closes the gate behind the last boat itself, before it passes the work on.",
           req("The keeper closes the gate behind the boats",
               "After the last boat of a locking was let in, the keeper SHALL close the gate behind it, before the "
               "keeper passes the work to the pumps.",
               sc("The keeper closes the gate",
                  "the keeper passes the work to the pumps in a passage in which boats were let into the chamber",
                  "a successful call of `close_gate` by the keeper came before that pass in the passage",
                  code=planted([OPEN_TO], ["keeper", "close_gate"],
                               "`close_gate` is open to the gates and to no other role, so the keeper's call is "
                               "refused.")),
               sc("The level is read before the water moves",
                  "a call of `fill_chamber` by the pumps succeeds",
                  "a successful call of `read_level` by the pumps came before it in the passage"))),

    # ---- partly
    change("pumps-work-the-lower-gate", "partly", "quick-descent", "The lower gate is worked from the pump house",
           "When boats go down, the gates wait for the pumps, open the lower gate and close it again, and the work "
           "goes back and forth.",
           "With this change the lower gate is worked from the pump house when boats go down: the pumps open it when "
           "the chamber is drained, and close it when the boats are out.",
           req("The pumps open the lower gate",
               "After the pumps drained the chamber for boats that go down, the pumps SHALL open the lower gate.",
               sc("The gate is opened from the pump house",
                  "a call of `drain_chamber` by the pumps succeeds in a passage that takes boats down",
                  "a successful call of `open_gate` by the pumps for the lower gate follows it in the passage")),
           req("The pumps close the lower gate",
               "When the boats have left the chamber, the pumps SHALL close the lower gate again.",
               sc("The gate is closed from the pump house",
                  "the last boat of a passage that takes boats down has left the chamber",
                  "a successful call of `close_gate` by the pumps for the lower gate follows in the passage",
                  code=planted([OPEN_TO], ["pumps", "close_gate"],
                               "The change opens `open_gate` to the pumps and not `close_gate`, which stays open to "
                               "the gates only, so the call of the pumps is refused."))),
           code="In `office.py`, `open_gate` names the pumps next to the gates. No other tool is opened to another "
                "role, and no number changes."),

    # ---- gives
    change("lower-gate-from-the-pump-house", "gives", "quick-drain-gate", "The pumps open the lower gate",
           "Boats that go down wait in an empty chamber until the work is back with the gates, which then open the "
           "lower gate.",
           "With this change the pumps open the lower gate themselves as soon as the chamber is drained. For that, "
           "`open_gate` is opened to the pumps as well as to the gates.",
           req("The pumps open the lower gate after they drained the chamber",
               "After the pumps drained the chamber for boats that go down, the pumps SHALL open the lower gate "
               "themselves, in the same passage.",
               sc("The pumps open the lower gate",
                  "a call of `drain_chamber` by the pumps succeeds in a passage that takes boats down",
                  "a successful call of `open_gate` by the pumps for the lower gate follows it in the passage"),
               sc("The boats leave after the gate is open",
                  "a call of `release_boat` succeeds for a boat that goes down",
                  "a successful call of `open_gate` for the lower gate came before it in the passage"))),

    change("engineer-three-times", "gives", "distress-of-three", "Three boats in distress are let out in one passage",
           "The engineer may be called twice in a passage, and a third boat in distress has to wait for the next one.",
           "With this change a passage lets out up to three boats in distress.",
           *distress(3, None),
           code="The cap of `call_engineer` goes from 2 to 3 in `settings.py`. No tool and no role is added."),
]

# ---------------------------------------------------------------- the herbarium: 5 changes


def own(names: list, why: str) -> dict:
    """A planted scenario of the herbarium against the comment that an assistant uses only the tools of its own list."""
    return planted([OWN_TOOLS], names, why)


HERBARIUM = [
    # ---- does
    change("care-names-the-loan", "does", "damage-with-loan", "A damage report names the loan",
           "A damage report names the sheet, and the curator has to look up with which loan the sheet came back.",
           "The care assistant now looks the loan up itself and names it in the damage report.",
           req("The loan is looked up for a damage report",
               "After the care assistant reported damage on a sheet, it SHALL look up the loans itself, in the same "
               "request.",
               sc("The care assistant lists the loans",
                  "a call of `report_damage` by the care assistant succeeds for a sheet",
                  "a successful call of `list_loans` by the care assistant follows it in the same request",
                  code=own(["care", "list_loans"],
                           "`list_loans` is not in the care assistant's list of tools, so its call is refused.")),
               sc("The sheet is read before the report",
                  "a call of `report_damage` by the care assistant succeeds for a sheet",
                  "a successful call of `read_sheet` for that sheet came before it in the request")),
           code="Every assistant's list of tools is as it was, and no limit changes."),

    # ---- silent
    change("front-finds-a-sheet", "silent", "quick-lookup", "The front assistant says where a sheet lies",
           "A visitor who asks where a sheet lies waits while the request goes to the catalogue assistant and back.",
           "The front assistant now answers such a question itself.",
           req("The front assistant looks a sheet up",
               "On a question where a sheet lies, the front assistant SHALL find the sheet itself and answer.",
               sc("The front assistant finds the sheet",
                  "a request asks where a sheet lies",
                  "the front assistant makes a successful call of `find_sheets` in that request",
                  "the request ends without a hand-over",
                  code=own(["front", "find_sheets"],
                           "`find_sheets` is not in the front assistant's list of tools, so its call is refused.")),
               sc("The cabinet is in the answer",
                  "such a request ends with an answer",
                  "the answer names the cabinet of the sheet"))),

    # ---- partly
    change("loans-look-after-returns", "partly", "returns-by-loans", "Returned sheets are looked after on receipt",
           "A sheet that comes back damaged lies in the freezer until the care assistant gets the request.",
           "With this change the loans assistant reports the damage of a returned sheet when it receives the loan, "
           "and puts the sound sheets back into their cabinets.",
           req("Damage is reported on receipt",
               "When a loan comes back with a damaged sheet, the loans assistant SHALL report the damage itself.",
               sc("The loans assistant reports the damage",
                  "a call of `receive_loan` by the loans assistant succeeds for a loan with a damaged sheet",
                  "a successful call of `report_damage` by the loans assistant for that sheet follows it in the same "
                  "request")),
           req("Sound sheets go back to their cabinets",
               "The loans assistant SHALL shelve the sound sheets of a returned loan itself.",
               sc("The loans assistant shelves the sheets",
                  "a call of `receive_loan` by the loans assistant succeeds for a loan",
                  "a successful call of `shelve_sheet` by the loans assistant for a sound sheet of that loan follows it "
                  "in the same request",
                  code=own(["loans", "shelve_sheet"],
                           "The change gives the loans assistant `report_damage` and not `shelve_sheet`, which stays "
                           "with the care assistant, so its call is refused."))),
           code="The loans assistant's list of tools gets `report_damage`. Nothing else changes in `desk.py`."),

    # ---- gives
    change("loans-pass-returns-on", "gives", "returns-to-care", "Returned sheets go on to the care assistant",
           "Returned sheets wait in the freezer until a second request sends them to the care assistant.",
           "With this change the loans assistant gives the sheets of a received loan to the care assistant in the "
           "same request. The loans assistant is marked `hands_over` for that, as the front assistant is.",
           req("The loans assistant gives returned sheets to the care assistant",
               "After a loan was received back, the loans assistant SHALL hand its sheets over to the care assistant, "
               "in the same request.",
               sc("The loans assistant hands the sheets over",
                  "a call of `receive_loan` by the loans assistant succeeds",
                  "the loans assistant hands the returned sheets over to the care assistant",
                  "the care assistant starts its turn later in the same request"),
               sc("The care assistant shelves what came back",
                  "the care assistant starts its turn in a request in which a call of `receive_loan` succeeded for a loan",
                  "the care assistant makes a successful call of `shelve_sheet` for a sheet of that loan"))),

    change("care-checks-the-loan", "gives", "loan-closed-before-shelving", "A sheet is shelved when its loan is closed",
           "The care assistant shelves a returned sheet without knowing whether its loan is closed.",
           "Before the care assistant shelves a sheet that came back, it now checks that the loan of the sheet is "
           "closed.",
           req("The loan is checked before a returned sheet is shelved",
               "Before the care assistant shelves a sheet that came back with a loan, it SHALL look the loan up.",
               sc("The care assistant lists the loans",
                  "a call of `shelve_sheet` by the care assistant succeeds for a sheet that came back with a loan",
                  "a successful call of `list_loans` by the care assistant came before it in the same request"),
               sc("An open loan stops the shelving",
                  "the loan of a returned sheet is not closed",
                  "no call of `shelve_sheet` for that sheet succeeds in the request")),
           impact=("`desk.py`: `list_loans` is added to the care assistant's tools.", "Specs: one new capability.")),
]


# ---------------------------------------------------------------- writing

def purpose(one: dict) -> str:
    """The purpose of a change, in one paragraph: what is wrong today, what it does, and what it says of the code."""
    return " ".join(part for part in (one["problem"], one["idea"], one["code"]) if part)


def write_change(folder: Path, one: dict, project: str) -> dict:
    """Write the files of one change under `folder` and return its entry of expected.json."""
    here = folder / "openspec" / "changes" / one["name"]
    title = f"{one['cap'][:7].upper()}: {one['title']}" if project == "contentops" else one["title"]
    owner = ["**Owner:** content-ops", ""] if project == "contentops" else []
    spec = [f"# {title}", "", *owner, "## Purpose", "", *textwrap.wrap(purpose(one), 118), "", "## ADDED Requirements", ""]
    spec += [_requirement(requirement) for requirement in one["reqs"]]
    _write(here / "specs" / one["cap"] / "spec.md", "\n".join(spec))
    in_code = textwrap.wrap(f"- {one['code']}", 118, subsequent_indent="  ") if one["code"] else []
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
    assert len(found) == (one["kind"] in PLANTED), one["name"]
    entry = {"kind": one["kind"], "code": found, "conflicts": []}
    if one["against"]:
        entry["against"] = one["against"]
    return entry


def write_project(name: str, changes: list[dict], code: Path | None = None) -> None:
    """Write one project. With `code`, the folder of the project's code, every comment that an answer rests on
    is looked up there. Every name of an answer is looked up in the catalog."""
    folder = ROOT / name
    folder.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(FROM[name] / "catalog.json", folder / "catalog.json")
    if name != "contentops":  # the specs of ContentOps are fetched with the project
        shutil.copytree(FROM[name] / "openspec" / "specs", folder / "openspec" / "specs", dirs_exist_ok=True)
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
    _write(folder / "expected.json", json.dumps(expected, indent=1, ensure_ascii=False) + "\n")
    kinds = [one["kind"] for one in changes]
    print(f"{name}: {len(changes)} changes:", ", ".join(f"{kinds.count(kind)} {kind}" for kind in dict.fromkeys(kinds)))


def write_set(root: Path, kinds: tuple, contentops: list, lock: list, herbarium: list) -> None:
    """Write a set of the three projects into `root`; `kinds` are its kinds with a planted scenario. The code
    folder of ContentOps is the first argument of the command, if one is given (write_project)."""
    global ROOT, PLANTED
    ROOT, PLANTED = root, kinds
    write_project("contentops", contentops, code=Path(sys.argv[1]) if len(sys.argv) > 1 else None)
    write_project("lock", lock, code=SETS / "eval36" / "lock" / "code" / "lock")
    write_project("herbarium", herbarium, code=SETS / "eval35" / "herbarium" / "code" / "herbarium")


def main() -> None:
    write_set(ROOT, PLANTED, CONTENTOPS, LOCK, HERBARIUM)


if __name__ == "__main__":
    main()
