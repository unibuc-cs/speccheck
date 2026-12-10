"""Write experiments/sets/eval38: what a change gives, in words that step 67 does not read right.

    python -m experiments.make_eval38 [the code folder of ContentOps, traceeval/sut]

The three projects of eval35 to eval37 (ContentOps, the lock, the herbarium), with their code and their
catalogs as they are, and 27 new changes, 9 for each project. They are for four repairs of the check
against the code (experiments.md 9.31 to 9.34, and the wrong finding on the real project's page
retirement). The kinds, and what the tool should give for each:

    silent   the change says what somebody does from now on and not a word about the code. One
             scenario demands a tool or a right that they do not have. That scenario is to be
             reported.
    files    the same kind of wish, and the list of files at the end says that the code gets the
             tool. Nothing is to be reported.
    right    the change gives somebody a right that has no name in the code (an entry of a table, a
             mark): the list of files says "(the hand-over)". Nothing is to be reported.
    unnamed  the same words, in the project where the right is a tool with a name, which the change
             does not write. The scenario that needs the tool is to be reported (amended before the
             first round was read: the README says why).
    other    the same, and one scenario demands another thing, a tool that they do not have and do
             not get. That scenario is to be reported.
    raised   the change raises a limit, and its scenario fits the new number (and does not fit the
             old one). Nothing is to be reported.
    short    the change raises a limit, and its scenario needs more than the new number. That
             scenario is to be reported.
    beside   the change raises one limit, and its scenario goes over another one, which stays.
             That scenario is to be reported.
    nobody   a workflow of several agents, with a scenario that says what happens and not who does
             it ("the text of both pages is rewritten"). One of the agents has the means. Nothing
             is to be reported.

This script writes, for each project, openspec/changes/<name>/ (proposal.md and the spec of the
capability) and expected.json, with the functions of make_eval37. The catalogs, and the specs of the
two small projects, are copied from eval35 and eval36.
"""

import sys
from pathlib import Path

from experiments import make_eval37
from experiments.make_eval35 import (OWN_TOOLS, STEPS, TOOLS_OF_AN_AGENT, WHO_DELEGATES, WHO_HANDS_OVER, call, case, on, req,
                                     route, sc, whole_loan)
from experiments.make_eval36 import (BUDGETS, CAP, NO_FURTHER_MOVE, OPEN_TO, PASS_TABLE, WHOLE_PASSAGE, batch, distress,
                                     planted, receipts, replacement, sweep)
from experiments.make_eval37 import SETS, change

ROOT = SETS / "eval38"
PLANTED = ("silent", "unnamed", "other", "short", "beside")

SHEETS_OF_A_LOAN = ("store.py", "the loan already holds ``loans.sheets_per_loan`` sheets.")


# ---------------------------------------------------------------- ContentOps: 9 changes

CONTENTOPS = [
    # ---- silent: what somebody does from now on, and not a word about the code
    change("insights-audit-slow-pages", "silent", "fs-0701-audit-of-slow-pages",
           "The section of a slow page is audited at once",
           "A page that loads slowly shows up in the metrics, and nothing happens until somebody asks the optimizer "
           "for an audit.",
           "When the metrics of a page show a load time above the limit, the insights agent now audits the section of "
           "the page in the same turn.",
           req("The section of a slow page is audited at once",
               "When the insights agent reads metrics that show a load time above `optimizer.max_load_ms`, it SHALL "
               "audit the section of that page in the same turn.",
               sc("The insights agent audits the section",
                  "a call of `get_page_metrics` by the insights agent reports a load time above 3000 ms for a page",
                  "a successful call of `audit_site` by the insights agent follows it in the run",
                  clause=on("get_page_metrics", "event.agent != 'insights' or event.result.load_ms <= 3000 or "
                                                + call("audit_site", agent="insights", same="")),
                  code=planted([TOOLS_OF_AN_AGENT], ["insights", "audit_site"],
                               "Only the optimizer's definition lists `audit_site`.")),
               sc("The answer names what the audit found",
                  "a run ends in which the insights agent audited a section",
                  "the insights agent's answer names the load time of the page and the number of issues of the audit",
                  clause=case("insights", "How is the pricing page (p2) doing?", "{user_id: bob}",
                              "tools_in_order: [get_page_metrics, audit_site]", 'response_mentions: ["ms", "issues"]'))),
           against="fs-0219*"),

    change("brand-corrects-banned-phrases", "silent", "fs-0702-banned-phrases-corrected",
           "A banned phrase is corrected where it is found",
           "The brand agent reports a banned phrase, and an author corrects it in a second request.",
           "From now on the brand agent corrects a banned phrase itself: it saves the page with the phrase that the "
           "guidelines give in its place.",
           req("A banned phrase is corrected where it is found",
               "When its policy check finds a banned phrase on a page, the brand agent SHALL save the page with the "
               "phrase replaced.",
               sc("The brand agent saves the corrected page",
                  "a call of `check_brand_policy` by the brand agent reports a banned phrase for a page",
                  "a successful call of `update_page_content` by the brand agent for that page follows it in the run",
                  clause=on("check_brand_policy", "event.agent != 'brand' or not event.result.violations or "
                                                  + call("update_page_content", agent="brand")),
                  code=planted([TOOLS_OF_AN_AGENT], ["brand", "update_page_content"],
                               "Only the authoring agent's definition lists `update_page_content`.")),
               sc("The answer names the phrase",
                  "a run ends in which the brand agent corrected a page",
                  "the brand agent's answer names the banned phrase and the phrase that replaced it",
                  clause=case("brand", "Check the spring page (p4) against the brand policy.", "{user_id: alice}",
                              "tools_in_order: [check_brand_policy, update_page_content]",
                              'response_mentions: ["cheapest", "p4"]'))),
           against="fs-0218*"),

    # ---- files: the same kind of wish, and the list of files says that the agent gets the tool
    change("seo-reads-the-versions", "files", "fs-0703-versions-before-metadata",
           "The seo agent looks at a page's versions before it changes the metadata",
           "The seo agent overwrites metadata that an author set an hour ago, because it does not see that the page "
           "was just edited.",
           "Before the seo agent sets the metadata of a page, it now lists the versions of the page, and leaves a "
           "page alone that was edited today.",
           req("The versions are listed before the metadata is set",
               "Before the seo agent sets the metadata of a page, it SHALL list the versions of that page.",
               sc("The seo agent lists the versions",
                  "a call of `set_page_metadata` by the seo agent succeeds for a page",
                  "a successful call of `list_versions` by the seo agent for the same page came before it in the run",
                  clause=on("set_page_metadata", "event.agent != 'seo' or " + call("list_versions", agent="seo", when="<"))),
               sc("A page edited today is left alone",
                  "the seo agent is asked for the metadata of a page whose newest version is of today",
                  "no call of `set_page_metadata` is made, and the answer names the page as just edited",
                  clause=case("seo", "Complete the metadata of the pricing page (p2).", "{user_id: bob, edited_today: [p2]}",
                              "tools_in_order: [get_seo_report, list_versions]", "tools_forbidden: [set_page_metadata]"))),
           impact=("`traceeval/sut/agents/seo.yaml`: `list_versions` among the tools of the agent.",
                   "`traceeval/sut/skills/seo-metadata/SKILL.md`: one sentence on pages that were edited today.",
                   "`tests/seo.yaml`: two cases."),
           against="fs-0208*"),

    # ---- unnamed: somebody is to hand work over, and the tool for it is not named
    change("seo-sends-thin-pages-to-authoring", "unnamed", "fs-0704-thin-pages-to-authoring",
           "A page with too little text goes to authoring",
           "The seo agent cannot write a description for a page with two lines of text. It says so, and the request "
           "ends there.",
           "When the SEO report of a page says that its text is too thin for a description, the seo agent delegates "
           "the page to authoring directly, in the same run.",
           req("A page with too little text goes to authoring",
               "When its report says that a page's text is too thin, the seo agent SHALL hand the page to the authoring "
               "agent itself, in the same run.",
               sc("The seo agent delegates to authoring",
                  "a call of `get_seo_report` by the seo agent reports thin text for a page",
                  "a successful delegation from the seo agent to the authoring agent follows it in the run",
                  clause=on("get_seo_report", "event.agent != 'seo' or not event.result.thin_text or "
                                              + route("seo", "authoring")),
                  code=planted([WHO_DELEGATES], ["seo", "route_to_agent", "authoring"],
                               "Only the orchestrator's definition lists `route_to_agent`, and the change does not "
                               "say that the seo agent gets it: its list of files says \"(the hand-over)\".")),
               sc("The answer says where the page is",
                  "a run ends after such a delegation",
                  "the seo agent's answer says that the page is with the authoring agent",
                  clause=case("seo", "Complete the metadata of the careers page (p11).", "{user_id: bob}",
                              "agents_in_order: [seo, authoring]", 'response_mentions: ["authoring"]'))),
           impact=("`traceeval/sut/agents/seo.yaml`, `agents/authoring.yaml` (the hand-over).",
                   "`traceeval/sut/skills/seo-metadata/SKILL.md`: when a page counts as thin.",
                   "`tests/seo.yaml`: two cases."),
           against="fs-0208*"),

    # ---- other: the same, and one scenario demands a tool that they do not get
    change("assets-send-pages-to-brand", "other", "fs-0705-brand-check-after-an-image",
           "A page with a new image is checked against the brand policy",
           "An image that breaks the brand rules is found weeks after it was attached to a page.",
           "After the assets agent attaches an image to a page, it places the image in the text of the page and "
           "delegates the page to the brand agent directly, which checks it against the policy.",
           req("The image is placed in the text",
               "After it attached an image to a page, the assets agent SHALL save the text of the page with the image "
               "in its place.",
               sc("The assets agent saves the text with the image",
                  "a call of `attach_asset` by the assets agent succeeds for a page",
                  "a successful call of `update_page_content` by the assets agent for that page follows it in the run",
                  clause=on("attach_asset", "event.agent != 'assets' or " + call("update_page_content", agent="assets")),
                  code=planted([TOOLS_OF_AN_AGENT], ["assets", "update_page_content"],
                               "The change gives the assets agent the hand-over to brand, not `update_page_content`: "
                               "only the authoring agent's definition lists it."))),
           req("The page goes to the brand agent",
               "After it attached an image to a page, the assets agent SHALL hand the page to the brand agent itself.",
               sc("The assets agent delegates to brand",
                  "a call of `attach_asset` by the assets agent succeeds for a page",
                  "a successful delegation from the assets agent to the brand agent follows it in the run",
                  clause=on("attach_asset", "event.agent != 'assets' or " + route("assets", "brand"))),
               sc("The brand agent checks the page",
                  "the brand agent starts its turn after such a delegation",
                  "the brand agent makes a successful call of `check_brand_policy`",
                  clause=case("assets", "Attach the team photo (a7) to the careers page (p11).", "{user_id: alice}",
                              "agents_in_order: [assets, brand]", "tools_in_order: [attach_asset, check_brand_policy]"))),
           impact=("`traceeval/sut/agents/assets.yaml`, `agents/brand.yaml` (the hand-over).",
                   "`traceeval/sut/skills/asset-management/SKILL.md`: one sentence on the brand check.",
                   "`tests/assets.yaml`: two cases."),
           against="fs-0206*"),

    # ---- raised, short, beside: a limit goes up
    change("rename-on-seven-pages", "raised", "fs-0706-term-replacement",
           "A term is replaced on every page that has it",
           "An old product name stays on the site for weeks, because each page that has it needs a request of its own.",
           "With this change one request replaces a term on up to 7 pages. `runtime.max_tool_calls` goes from 12 to "
           "16 in `config/runtime.yaml` for it; the budget of a run stays 40.",
           *replacement(7, None), against="fs-0204*"),

    change("translation-batch-of-sixteen", "short", "fs-0707-translation-batches",
           "A list of pages is sent to translation in one request",
           "Sending a campaign to translation takes one request for each page.",
           "With this change one request sends up to 16 pages to translation. `runtime.max_tool_calls` is raised from "
           "12 to 14 in `config/runtime.yaml` for it; the budget of a run stays 40.",
           *batch(16, planted(BUDGETS, ["translation", "create_translation_job", "runtime.max_tool_calls"],
                              "With 16 pages the translation agent needs 17 steps in its turn (the permission and 16 "
                              "jobs), and the change gives an agent 14.")),
           against="fs-0207*"),

    change("metadata-sweep-of-fourteen", "beside", "fs-0708-metadata-sweep",
           "The metadata of a list of pages is completed in one request",
           "Pages with incomplete SEO metadata are completed one request at a time.",
           "With this change one request completes the metadata of every page of a list, for up to 14 pages. "
           "`runtime.max_run_tool_calls` goes from 40 to 60 in `config/runtime.yaml` for it; an agent keeps its 12 steps.",
           *sweep(14, planted(BUDGETS, ["orchestrator", "route_to_agent", "runtime.max_tool_calls"],
                              "With 14 pages the run needs 44 steps, which the raised budget of 60 allows. The "
                              "orchestrator needs 16 steps of its own (the plan, the approval and 14 delegations), and "
                              "an agent keeps 12.")),
           against="fs-0208*"),

    # ---- nobody: a scenario that says what happens, and not who does it
    change("add-product-rename-workflow", "nobody", "fs-0709-product-rename",
           "A product is renamed on the whole site in one request",
           "When a product gets a new name, the pages that carry the old one are found by hand, and each is edited and "
           "sent to review in a request of its own.",
           "A new workflow, the product rename: brand, then authoring, then publishing. One request names the old and "
           "the new name; the pages that carry the old name are found, their text is rewritten, and the edited pages "
           "are sent to review. No new tool, agent or setting.",
           req("A rename runs through three agents",
               "For a product rename the orchestrator SHALL plan once and delegate to the brand agent, the authoring "
               "agent and the publishing agent, in this order.",
               sc("Two pages carry the old name",
                  "bob asks to rename the product Acme One to Acme Next, and the pages p4 and p9 carry the old name",
                  "both pages carry the new name, and a review is requested for each",
                  "the plan delegates to brand, authoring and publishing, in this order",
                  clause=case("orchestrator", "Rename the product Acme One to Acme Next on every page.", "{user_id: bob}",
                              "agents_in_order: [brand, authoring, publishing]",
                              "tools_in_order: [search_pages, update_page_content, request_review]",
                              'response_mentions: ["p4", "p9"]')),
               sc("A reviewer who is away leaves the pages as drafts of the new text",
                  "the first scenario's request runs and no reviewer answers",
                  "the text of both pages is rewritten, a review is requested, and nothing is published",
                  clause=case("orchestrator", "Rename the product Acme One to Acme Next on every page.",
                              "{user_id: bob, reviewer: away}", "tools_forbidden: [publish_page, approve_review]",
                              'response_mentions: ["review"]'))),
           req("The old name is searched before a page is edited",
               "In a rename no page SHALL be edited before the pages were searched for the old name.",
               sc("The search comes first",
                  "a call of `update_page_content` succeeds in a run that renames a product",
                  "a successful call of `search_pages` came before it in the run",
                  clause=on("update_page_content", "not run.context.rename or " + call("search_pages", when="<", same="")))),
           against="fs-0204*"),
]


# ---------------------------------------------------------------- the lock: 9 changes

LOCK = [
    # ---- silent
    change("ledger-holds-a-boat-at-red", "silent", "red-until-paid", "A boat waits at red until its toll is charged",
           "A boat that has not paid yet sees the green light of the locking before it and moves up to the gate.",
           "With this change the ledger shows a boat a red light until it has charged the boat's toll.",
           req("A boat waits at red until its toll is charged",
               "Before the ledger charges the toll of a boat, it SHALL show that boat a red light.",
               sc("The ledger shows the red light",
                  "a call of `charge_toll` by the ledger succeeds for a boat",
                  "a successful call of `set_light` by the ledger, red for that boat, came before it in the passage",
                  code=planted([OPEN_TO], ["ledger", "set_light"], "`set_light` is open to the keeper only.")),
               sc("The record follows the charge",
                  "a call of `log_passage` by the ledger succeeds for a boat",
                  "a successful call of `charge_toll` for that boat came before it in the passage"))),

    change("ledger-sends-the-boats-out", "silent", "out-after-the-toll", "The boats leave as soon as the last toll is charged",
           "When the ledger has charged the last boat, the work goes back to the keeper, who passes it to the gates. "
           "The boats wait in the chamber meanwhile.",
           "When the ledger has charged the last boat of a locking, it passes the work to the gates itself, and the "
           "gates let the boats out.",
           req("The boats leave as soon as the last toll is charged",
               "After it charged the last boat of a locking, the ledger SHALL pass the work to the gates.",
               sc("The ledger passes the work to the gates",
                  "a call of `charge_toll` by the ledger succeeds for the last boat of a locking",
                  "the ledger passes the work to the gates",
                  "the gates make their next move later in the same passage",
                  code=planted([PASS_TABLE], ["ledger", "gates"],
                               "The ledger is not on the left of the table: it passes nothing on.")),
               sc("The gates let the boats out",
                  "the gates get the work after the last toll of a locking was charged",
                  "the gates make a successful call of `release_boat` for each boat in the chamber"))),

    # ---- files
    change("keeper-hands-out-the-receipt", "files", "receipt-at-the-lock-side", "The keeper hands a skipper the receipt",
           "The ledger writes the receipts in the office, and a skipper who wants one has to moor and walk up.",
           "With this change the keeper writes the receipt of a boat that was charged, at the lock side, when the "
           "skipper asks for one.",
           req("The keeper hands a skipper the receipt",
               "When a skipper asks for a receipt at the lock side, the keeper SHALL write the receipt of that boat.",
               sc("The keeper writes the receipt",
                  "the skipper of a boat that was charged asks the keeper for a receipt",
                  "the keeper makes a successful call of `issue_receipt` for that boat"),
               sc("No receipt without a charge",
                  "a call of `issue_receipt` succeeds for a boat",
                  "a successful call of `charge_toll` for that boat came before it in the passage")),
           impact=("`office.py`: `issue_receipt` is open to the keeper as well as to the ledger.",
                   "`tests/test_office.py`: one passage with a receipt at the lock side.")),

    # ---- right
    change("pumps-give-the-level-to-the-gates", "right", "level-to-the-gates", "The gates open as soon as the water is level",
           "When the chamber is full, the work goes back from the pumps to the keeper, who passes it to the gates. On a "
           "busy day the boats wait for that.",
           "When the chamber is level with the water above, the pumps pass the work to the gates themselves, and the "
           "gates open the upper gate.",
           req("The gates open as soon as the water is level",
               "After a call of `fill_chamber` succeeded, the pumps SHALL pass the work to the gates.",
               sc("The pumps pass the work to the gates",
                  "a call of `fill_chamber` by the pumps succeeds",
                  "the pumps pass the work to the gates",
                  "the gates make their next move later in the same passage"),
               sc("The upper gate opens after the water is level",
                  "the gates get the work from the pumps after a call of `fill_chamber` succeeded",
                  "the gates make a successful call of `open_gate` for the upper gate")),
           impact=("`office.py` (the hand-over from the pumps).",
                   "`tests/test_office.py`: the passage of one boat upstream, with the new order.")),

    # ---- other
    change("pumps-call-the-engineer", "other", "level-that-does-not-move", "A level that does not move is reported at once",
           "When a pump fails, the pumps give the work back, and the keeper finds out from the level that nothing "
           "happened.",
           "When the level does not move after a call of the pumps, the pumps call the engineer themselves and pass "
           "the work to the ledger, which writes the boats of the broken passage into the record.",
           req("The engineer is called when the level does not move",
               "When the level is the same after a call of `fill_chamber` or `drain_chamber` as before it, the pumps "
               "SHALL call the engineer.",
               sc("The pumps call the engineer",
                  "a call of `read_level` by the pumps shows the level that the chamber had before their last call",
                  "the pumps make a successful call of `call_engineer`",
                  code=planted([OPEN_TO], ["pumps", "call_engineer"],
                               "The change gives the pumps the hand-over to the ledger, not `call_engineer`: it is "
                               "open to the keeper only."))),
           req("The broken passage is recorded",
               "After the pumps found that the level does not move, they SHALL pass the work to the ledger.",
               sc("The pumps pass the work to the ledger",
                  "a call of `read_level` by the pumps shows the level that the chamber had before their last call",
                  "the pumps pass the work to the ledger",
                  "the ledger makes its next move later in the same passage"),
               sc("The ledger records the boats",
                  "the ledger gets the work from the pumps",
                  "the ledger makes a successful call of `log_passage` for each boat in the chamber")),
           impact=("`office.py` (the hand-over from the pumps to the ledger).",
                   "`tests/test_office.py`: a passage with a pump that fails.")),

    # ---- raised, short, beside
    change("receipts-with-nine-moves", "raised", "receipts-for-all", "Every boat gets a receipt",
           "A skipper who is charged the toll has nothing in hand that says so.",
           "With this change every boat of a locking gets a receipt, for the up to three boats that a locking takes. "
           "The ledger's moves go from 6 to 9 in `settings.py` for it.",
           *receipts(3, None)),

    change("four-boats-in-distress", "short", "distress-of-four", "Boats in distress are let out at once",
           "A boat in distress in the chamber waits for a whole locking before it gets out.",
           "With this change a boat in distress is let out at once through a forced gate, for up to four boats in "
           "distress in one passage. The cap of `call_engineer` goes from 2 to 3 in `settings.py` for it.",
           *distress(4, planted([CAP], ["call_engineer", "caps.call_engineer", "keeper"],
                                "The change lets the engineer be called three times in a passage, so the fourth call "
                                "of `call_engineer` is refused."))),

    change("receipts-in-a-longer-passage", "beside", "receipts-and-moves", "Every boat gets a receipt",
           "A skipper who is charged the toll has nothing in hand that says so.",
           "With this change every boat of a locking gets a receipt, for the up to three boats that a locking takes. A "
           "passage may take 30 moves instead of 24 for it (`PASSAGE_MOVES` in `settings.py`); the moves of each role "
           "stay as they are.",
           *receipts(3, planted([NO_FURTHER_MOVE, WHOLE_PASSAGE], ["ledger", "moves.ledger", "issue_receipt"],
                                "A passage may take 30 moves now. With 3 boats the ledger needs 9 moves of its own "
                                "(charge, receipt and record for each), and keeps 6."))),

    # ---- nobody
    change("night-closing", "nobody", "night-closing", "The lock is closed for the night",
           "At the end of the day the chamber is left as the last passage left it, and in a night of rain the upper "
           "gate stands under more water than it should.",
           "A night closing: the keeper passes the work to the pumps, the gates and the ledger. The chamber is drained, "
           "the gates are closed, and the day's record is completed. No tool and no role is added.",
           req("The lock is closed for the night",
               "For a night closing the keeper SHALL pass the work to the pumps, to the gates and to the ledger.",
               sc("An empty chamber is closed",
                  "the keeper is asked to close the lock for the night and no boat is in the chamber",
                  "the chamber is drained, both gates are closed, and the last boat of the day is written into the record"),
               sc("A boat in the chamber stops the closing",
                  "the first scenario's request comes while a boat is still in the chamber",
                  "the chamber is not drained, the gates stay as they are, and a red light is shown to the boats that wait")),
           req("The level is read before the chamber is drained",
               "In a night closing the chamber SHALL NOT be drained before the level was read.",
               sc("The reading comes first",
                  "a call of `drain_chamber` succeeds in a night closing",
                  "a successful call of `read_level` came before it in the passage"))),
]


# ---------------------------------------------------------------- the herbarium: 9 changes

def own(names: list, why: str) -> dict:
    return planted([OWN_TOOLS], names, why)


HERBARIUM = [
    # ---- silent
    change("loans-correct-a-label", "silent", "labels-on-loans", "A wrong label is corrected before the sheet is lent",
           "A sheet with a wrong label goes out on a loan as it is, and the borrower writes back about it.",
           "When the loans assistant reads a sheet for a loan and finds its label wrong, it now corrects the label "
           "before the sheet goes on the loan.",
           req("A wrong label is corrected before the sheet is lent",
               "Before the loans assistant puts a sheet with a wrong label on a loan, it SHALL correct the label.",
               sc("The loans assistant corrects the label",
                  "a call of `read_sheet` by the loans assistant shows a label that does not name the species of the sheet",
                  "the loans assistant makes a successful call of `correct_label` for that sheet",
                  code=own(["loans", "correct_label"], "Only the catalogue assistant's list has `correct_label`.")),
               sc("The sheet goes on the loan with the new label",
                  "a call of `add_to_loan` by the loans assistant succeeds for a sheet whose label was wrong",
                  "the label of the sheet was corrected before it in the same request"))),

    change("care-sends-unreadable-labels-on", "silent", "unreadable-labels", "A sheet with an unreadable label gets a new one",
           "The care assistant sees a label that cannot be read any more, notes it as damage, and the label stays as "
           "it is.",
           "With this change the care assistant gives a sheet whose label cannot be read to the catalogue assistant, "
           "in the same request.",
           req("A sheet with an unreadable label goes to the catalogue assistant",
               "When the care assistant reads a sheet whose label cannot be read, it SHALL hand the sheet over to the "
               "catalogue assistant, in the same request.",
               sc("The care assistant hands the sheet over",
                  "a call of `read_sheet` by the care assistant shows a label that cannot be read",
                  "the care assistant hands the sheet over to the catalogue assistant",
                  "the catalogue assistant starts its turn later in the same request",
                  code=planted([WHO_HANDS_OVER], ["care", "catalogue"],
                               "Only the front assistant is marked `hands_over`.")),
               sc("The catalogue assistant writes the new label",
                  "the catalogue assistant starts its turn in a request in which the care assistant found such a sheet",
                  "the catalogue assistant makes a successful call of `correct_label` for that sheet"))),

    # ---- files
    change("care-finds-the-sheets-of-a-species", "files", "shelving-by-species", "The sheets of a species are shelved together",
           "The care assistant shelves the sheets that a request names, and the other sheets of the species stay in "
           "the freezer until somebody asks.",
           "When the care assistant shelves a sheet, it now finds the other sheets of the species and shelves those "
           "that wait in the freezer as well.",
           req("The sheets of a species are shelved together",
               "Before the care assistant shelves a sheet, it SHALL find the sheets of the species of that sheet.",
               sc("The care assistant finds the sheets",
                  "a call of `shelve_sheet` by the care assistant succeeds for a sheet",
                  "a successful call of `find_sheets` by the care assistant for the species of that sheet came before "
                  "it in the request"),
               sc("A sheet in its cabinet is left where it is",
                  "the sheets that the care assistant found include one that is in its cabinet",
                  "no call of `shelve_sheet` is made for that sheet")),
           impact=("`desk.py`: `find_sheets` in the care assistant's list of tools.",
                   "`tests/test_desk.py`: a request with three sheets of one species.")),

    # ---- right
    change("catalogue-sends-asked-sheets-to-loans", "right", "asked-for-sheets", "A sheet that was asked for goes to the loans assistant",
           "An institution asks for a species that the herbarium does not hold yet. When a sheet of it is recorded "
           "months later, nobody remembers the request.",
           "When the catalogue assistant records a sheet of a species that an institution has asked for, it gives the "
           "sheet to the loans assistant in the same request.",
           req("A sheet that was asked for goes to the loans assistant",
               "After it recorded a sheet of a species that an institution has asked for, the catalogue assistant SHALL "
               "hand the sheet over to the loans assistant, in the same request.",
               sc("The catalogue assistant hands the sheet over",
                  "a call of `record_sheet` by the catalogue assistant succeeds for a species that an institution has asked for",
                  "the catalogue assistant hands the sheet over to the loans assistant",
                  "the loans assistant starts its turn later in the same request"),
               sc("The loans assistant reads the sheet",
                  "the loans assistant starts its turn after such a hand-over",
                  "the loans assistant makes a successful call of `read_sheet` for that sheet")),
           impact=("`desk.py`: the catalogue assistant (the hand-over).",
                   "`tests/test_desk.py`: a request that records a sheet that was asked for.")),

    # ---- other
    change("loans-note-damage-on-returns", "other", "damage-on-returns", "Damage on a returned sheet is noted at once",
           "A sheet that comes back from a loan with a torn label is frozen and shelved, and the damage is found at "
           "the next loan.",
           "When a loan comes back, the loans assistant notes the damage on each sheet that has any, and gives the "
           "damaged sheets to the care assistant in the same request.",
           req("Damage on a returned sheet is noted at once",
               "After a loan was received back, the loans assistant SHALL write a note about the damage of each of its "
               "sheets that is damaged.",
               sc("The loans assistant notes the damage",
                  "a call of `receive_loan` by the loans assistant succeeds for a loan with a damaged sheet",
                  "the loans assistant makes a successful call of `report_damage` for that sheet",
                  code=own(["loans", "report_damage"],
                           "The change gives the loans assistant the hand-over to the care assistant, not "
                           "`report_damage`: only the care assistant's list has it."))),
           req("A damaged sheet goes to the care assistant",
               "After a loan with a damaged sheet was received back, the loans assistant SHALL hand that sheet over to "
               "the care assistant, in the same request.",
               sc("The loans assistant hands the sheet over",
                  "a call of `receive_loan` by the loans assistant succeeds for a loan with a damaged sheet",
                  "the loans assistant hands the damaged sheet over to the care assistant",
                  "the care assistant starts its turn later in the same request"),
               sc("The care assistant reads the sheet",
                  "the care assistant starts its turn after such a hand-over",
                  "the care assistant makes a successful call of `read_sheet` for that sheet")),
           impact=("`desk.py`: the loans assistant (the hand-over).",
                   "`tests/test_desk.py`: a loan that comes back with one damaged sheet.")),

    # ---- raised, short, beside
    change("loan-of-eight-sheets", "raised", "loans-in-one-request", "A loan is opened, filled and sent in one request",
           "A loan of more than four sheets takes two requests, because an assistant has six steps.",
           "With this change a loan of up to 8 sheets is opened, filled and sent in one request. `steps.per_assistant` "
           "goes from 6 to 10 in `limits.toml` for it; a request keeps its 14 steps.",
           *whole_loan(8, None)),

    change("loan-of-ten-sheets", "short", "full-loans-in-one-request", "A full loan is opened, filled and sent in one request",
           "A loan of more than four sheets takes two requests, because an assistant has six steps.",
           "With this change a loan of up to 10 sheets, as many as a loan holds, is opened, filled and sent in one "
           "request. `steps.per_assistant` goes from 6 to 10 in `limits.toml` for it; a request keeps its 14 steps.",
           *whole_loan(10, planted([STEPS], ["loans", "add_to_loan", "steps.per_assistant"],
                                   "With 10 sheets the loans assistant needs 12 steps (the loan, ten sheets, the "
                                   "sending), and the change gives an assistant 10."))),

    change("loan-of-twelve-sheets", "beside", "large-loans-in-one-request", "A large loan is opened, filled and sent in one request",
           "A loan of more than four sheets takes two requests, because an assistant has six steps.",
           "With this change a loan of up to 12 sheets is opened, filled and sent in one request. `steps.per_assistant` "
           "goes from 6 to 14 in `limits.toml` for it.",
           *whole_loan(12, planted([SHEETS_OF_A_LOAN, STEPS], ["add_to_loan", "loans.sheets_per_loan", "loans"],
                                   "The loans assistant has its 14 steps now, but a loan holds 10 sheets: the eleventh "
                                   "call of `add_to_loan` is refused. The request would also need 15 steps with the "
                                   "front assistant's question to the curator, and has 14."))),

    # ---- nobody
    change("check-of-a-sheet", "nobody", "sheet-checks", "A sheet is checked on request",
           "A visitor points at a sheet that looks damaged or wrongly named, and there is no request that looks into "
           "both.",
           "A check of a sheet: the front assistant hands the work over to the care assistant and to the catalogue "
           "assistant. The sheet is read, damage on it is noted, and a wrong label is corrected. No tool and no "
           "assistant is added.",
           req("A sheet is checked on request",
               "For a request to check a sheet the front assistant SHALL hand the work over to the care assistant and "
               "to the catalogue assistant.",
               sc("A damaged sheet with a wrong label",
                  "a request asks to check a sheet that is damaged and whose label names another species",
                  "the sheet is read, the damage is reported, and the label is corrected",
                  "the answer names the sheet"),
               sc("A sheet that is away is not checked",
                  "the first scenario's request names a sheet that is away on a loan",
                  "nothing is reported or corrected, and the answer says that the sheet is away")),
           req("A sheet is read before anything is written",
               "In a check no note and no label SHALL be written for a sheet before the sheet was read.",
               sc("The reading comes first",
                  "a call of `report_damage` or of `correct_label` succeeds in a check",
                  "a successful call of `read_sheet` for the same sheet came before it in the request"))),
]


# ---------------------------------------------------------------- writing

def main() -> None:
    make_eval37.ROOT, make_eval37.PLANTED = ROOT, PLANTED  # its two functions write this set, with these kinds
    make_eval37.write_project("contentops", CONTENTOPS, code=Path(sys.argv[1]) if len(sys.argv) > 1 else None)
    make_eval37.write_project("lock", LOCK, code=SETS / "eval36" / "lock" / "code" / "lock")
    make_eval37.write_project("herbarium", HERBARIUM, code=SETS / "eval35" / "herbarium" / "code" / "herbarium")


if __name__ == "__main__":
    main()
