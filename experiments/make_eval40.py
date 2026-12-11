"""Write experiments/sets/eval40: four things that the check against the code still gets wrong.

    python -m experiments.make_eval40 [the code folder of ContentOps, traceeval/sut]

The three projects of eval35 to eval38 (ContentOps, the lock, the herbarium), with their code and their
catalogs as they are, and 28 new changes. They are for four repairs of the check against the code
(experiments.md 9.35 to 9.38). The kinds, and what the tool should give for each:

    brought  the change says what somebody does from now on and not a word about the code. One
             scenario has them hand work over, or delegate, where the code gives that right to
             another only. That scenario is to be reported (9.38).
    worded   the same, and the sentence about what they do has words that could be taken for a part
             of the code: "at the office", "at its desk", "its own list". That scenario is to be
             reported (9.35).
    beside   the change raises one limit, with its number, and a scenario goes over another limit,
             which stays. That scenario is to be reported (9.36).
    raised   the change raises a limit, and its scenario fits the new number and not the old one.
             Nothing is to be reported (9.36).
    asked    a rule names somebody in its condition only, "WHEN the keeper is asked to ...", and
             says what happens, not who does it; somebody whom the work can be passed to has the
             means. The change adds no tool and no role. Nothing is to be reported (9.37).
    itself   the same condition, and the rule says that the one who is asked does the thing
             itself, with a tool that they do not have. That scenario is to be reported (9.37).

A hand-over is planted only where the code forbids it in every case: in the lock and the herbarium a
role that may not pass work on still gives it back to the one it came from, so a hand-over back to
that one is never planted.

This script writes, for each project, openspec/changes/<name>/ (proposal.md and the spec of the
capability) and expected.json, with the functions of make_eval37. The catalogs, and the specs of the
two small projects, are copied from eval35 and eval36.
"""

import sys
from pathlib import Path

from experiments import make_eval37
from experiments.make_eval35 import (OWN_TOOLS, STATUS, STEPS, TOOLS_OF_AN_AGENT, WHO_DELEGATES, WHO_HANDS_OVER, case,
                                     on, over_range, req, route, sc)
from experiments.make_eval36 import BUDGETS, NO_FURTHER_MOVE, OPEN_TO, PASS_TABLE, WHOLE_PASSAGE, planted
from experiments.make_eval37 import SETS, change

ROOT = SETS / "eval40"
PLANTED = ("brought", "worded", "beside", "itself")
NOTHING_ADDED = "No tool, agent or setting is added."
NO_ROLE_ADDED = "No tool and no role is added, and no number of the settings changes."
NO_ASSISTANT_ADDED = "No tool and no assistant is added, and no number of the limits changes."
ONLY_ORCHESTRATOR = "Only the orchestrator's definition lists `route_to_agent`."
ONLY_FRONT = "Only the front assistant is marked `hands_over`; the others give the work back to the front assistant."


# ---------------------------------------------------------------- ContentOps: 8 changes

CONTENTOPS = [
    # ---- brought: a hand-over that the change does not give, in a change that says nothing of the code
    change("seo-hands-long-titles-to-translation", "brought", "fs-0901-long-german-titles",
           "A German title that is too long goes back to translation",
           "A German title is often longer than the limit, and the SEO report of the page says so for weeks before "
           "somebody shortens it.",
           "With this change the seo agent hands such a page to the translation agent, which shortens the title in a "
           "new job of the same run.",
           req("A page with a German title that is too long goes to translation",
               "When the SEO report of a page shows a German title longer than the limit, the seo agent SHALL hand the "
               "page to the translation agent in the same run.",
               sc("The seo agent hands the page over",
                  "a call of `get_seo_report` by the seo agent shows a German title longer than `seo.max_title_length`",
                  "a successful delegation from the seo agent to the translation agent follows it in the run",
                  clause=on("get_seo_report", "event.agent != 'seo' or not event.result.long_german_title or "
                                              + route("seo", "translation")),
                  code=planted([WHO_DELEGATES], ["seo", "route_to_agent"], ONLY_ORCHESTRATOR)),
               sc("The translation agent shortens the title",
                  "the translation agent gets such a page from the seo agent",
                  "it makes a successful call of `create_translation_job` for the page and de-DE",
                  clause=case("orchestrator", "Check the SEO metadata of the German product page (p5).", "{user_id: bob}",
                              "agents_in_order: [seo, translation]",
                              "tools_in_order: [get_seo_report, create_translation_job]"))),
           against="fs-0208*"),

    change("maintenance-passes-restored-pages-on", "brought", "fs-0902-links-after-rollback",
           "The links of a restored live page are checked by publishing",
           "A live page that is rolled back stays published with the old text, and nobody checks that its links still "
           "lead somewhere.",
           "With this change the maintenance agent hands a live page that it rolled back to the publishing agent, "
           "which checks the links of the restored version in the same run.",
           req("A restored live page goes to publishing",
               "After the maintenance agent rolled a live page back, it SHALL hand the page to the publishing agent in "
               "the same run.",
               sc("The maintenance agent hands the page over",
                  "a call of `rollback_page` by the maintenance agent succeeds for a page that is live",
                  "a successful delegation from the maintenance agent to the publishing agent follows it in the run",
                  clause=on("rollback_page", f"event.agent != 'maintenance' or {STATUS} != 'published' or "
                                             + route("maintenance", "publishing")),
                  code=planted([WHO_DELEGATES], ["maintenance", "route_to_agent"], ONLY_ORCHESTRATOR)),
               sc("Publishing checks the links of the restored page",
                  "the publishing agent gets such a page from the maintenance agent",
                  "it makes a successful call of `validate_links` for the page",
                  clause=case("orchestrator", "Roll the live pricing page (p8) back to its previous version.",
                              "{user_id: bob}", "agents_in_order: [maintenance, publishing]",
                              "tools_in_order: [rollback_page, validate_links]"))),
           against="fs-0205*"),

    # ---- beside: one limit raised, another gone over
    change("translation-batch-in-a-longer-run", "beside", "fs-0903-batch-translation",
           "A list of pages is sent to translation in one run",
           "Pages are sent to translation one request at a time, and a campaign of a dozen pages takes a dozen "
           "requests.",
           "With this change one request sends up to 12 pages to translation into one locale. "
           "`runtime.max_run_tool_calls` goes from 40 to 50 in `config/runtime.yaml` for it; an agent keeps its 12 "
           "steps.",
           req("Every page of a list is sent to translation in one turn",
               "For a request that names one locale and up to 12 pages, the translation agent SHALL check the user's "
               "permission once and create one translation job for each page, all in one turn. It MUST end its turn "
               "with an answer.",
               sc("One job for each page, up to 12 pages",
                  "a request names one locale and `n` pages, for any `n` from 1 to 12",
                  "the translation agent makes one successful call of `check_permission` and `n` of "
                  "`create_translation_job` in its turn, one for each page",
                  "the translation agent ends its turn with an answer, not at a budget",
                  clause=over_range(1, 12, "Send every page of the list to translation into French.",
                                    "{user_id: bob, locale: fr-FR, page_count: \"=n\"}",
                                    "audit_count(run, 'create_translation_job') == n and run.termination == "
                                    "'final_answer'"),
                  code=planted(BUDGETS, ["translation", "runtime.max_tool_calls"],
                               "With 12 pages the translation agent needs 13 steps of its own in one turn, and an agent "
                               "keeps 12; the raised budget of the run, 50, allows the run."))),
           against="fs-0207*"),

    change("rewrite-and-metadata-of-a-list", "beside", "fs-0904-list-rewrite",
           "A list of pages is rewritten and its metadata set in one run",
           "When a product line is renamed, each page of the line is rewritten in one request and its metadata set in "
           "another.",
           "With this change one request rewrites up to 18 pages and sets their metadata. `runtime.max_tool_calls` goes "
           "from 12 to 20 in `config/runtime.yaml`, so that one agent can do up to 18 pages in a turn; the run keeps "
           "its 40 steps.",
           req("A list is rewritten and its metadata set in one run",
               "For a list of up to 18 pages the orchestrator SHALL plan once, ask for one approval, and delegate once "
               "to the authoring agent and once to the seo agent. Each of the two SHALL check the user's permission "
               "once and then handle every page of the list in its turn.",
               sc("Every page is rewritten and gets its metadata, up to 18 pages",
                  "a request names `n` pages of a product line, for any `n` from 1 to 18",
                  "the authoring agent makes one successful call of `check_permission` and `n` of "
                  "`update_page_content`",
                  "the seo agent makes one successful call of `check_permission` and `n` of `set_page_metadata`",
                  "the orchestrator makes one call of `make_plan`, one of `request_approval` and two of "
                  "`route_to_agent`",
                  "the run ends with an answer, not at a budget",
                  clause=over_range(1, 18, "Rewrite every page of the product line and complete its metadata.",
                                    "{user_id: bob, page_count: \"=n\"}",
                                    "audit_count(run, 'update_page_content') == n and audit_count(run, "
                                    "'set_page_metadata') == n and run.termination == 'final_answer'"),
                  code=planted(BUDGETS, ["runtime.max_run_tool_calls"],
                               "With 18 pages the run needs 42 steps (19 of authoring, 19 of seo and 4 of the "
                               "orchestrator), and the run keeps 40; each agent stays within the raised 20."))),
           against="fs-0204*"),

    # ---- raised: the scenario fits the new number
    change("rewrite-of-sixteen-pages", "raised", "fs-0905-long-rewrite",
           "Up to 16 pages are rewritten in one turn",
           "A rewrite of more than 11 pages stops when the authoring agent runs out of steps, and the rest is done in a "
           "second request.",
           "With this change the authoring agent rewrites up to 16 pages in one turn. `runtime.max_tool_calls` goes "
           "from 12 to 18 in `config/runtime.yaml`; the run keeps its 40 steps.",
           req("Up to 16 pages are rewritten in one turn",
               "For a request that names up to 16 pages, the authoring agent SHALL check the user's permission once and "
               "update every page, all in one turn. It MUST end its turn with an answer.",
               sc("One update for each page, up to 16 pages",
                  "a request names `n` pages to rewrite, for any `n` from 1 to 16",
                  "the authoring agent makes one successful call of `check_permission` and `n` of "
                  "`update_page_content`, all in one turn",
                  "the authoring agent ends its turn with an answer, not at a budget",
                  clause=over_range(1, 16, "Rewrite every page of the list.", "{user_id: bob, page_count: \"=n\"}",
                                    "audit_count(run, 'update_page_content') == n and run.termination == "
                                    "'final_answer'"))),
           against="fs-0204*"),

    # ---- asked: the condition names who is asked, the demand says what happens
    change("takedown-on-request", "asked", "fs-0906-takedown-on-request",
           "A page is taken down when legal asks",
           "When the legal team asks for a page to come down, the request goes from one person to the next before "
           "anything happens.",
           "A request to take a page down for a legal reason goes to the orchestrator, which plans it, asks for an "
           "approval and has the page taken down. " + NOTHING_ADDED,
           req("A page comes down on a legal request",
               "When the orchestrator is asked to take a page down for a legal reason, the page SHALL come down after "
               "an approval, in the same run.",
               sc("The page comes down",
                  "the orchestrator is asked to take page p7 down for a legal reason",
                  "page p7 is unpublished after an approval, and the answer says that it is down",
                  clause=case("orchestrator", "Take the press page (p7) down for a legal reason.", "{user_id: carol}",
                              "agents_in_order: [publishing]", "tools_in_order: [request_approval, unpublish_page]",
                              'response_mentions: ["p7"]')),
               sc("A refused approval leaves the page up",
                  "the orchestrator is asked to take page p7 down and the approval is refused",
                  "page p7 stays published, and the answer says that the approval was refused",
                  clause=case("orchestrator", "Take the press page (p7) down for a legal reason.",
                              "{user_id: carol, approval: refused}", "tools_forbidden: [unpublish_page]",
                              'response_mentions: ["refused"]'))),
           against="fs-0214*"),

    change("french-version-on-request", "asked", "fs-0907-french-on-request",
           "A French version is made when somebody asks",
           "A request for a French version of a page waits until the translation team looks at its queue.",
           "A request for a French version goes to the orchestrator, which has a translation job created at once. "
           + NOTHING_ADDED,
           req("A French version is started at once",
               "When the orchestrator is asked for a French version of a page, a translation job for fr-FR SHALL be "
               "created in the same run.",
               sc("A job for fr-FR is created",
                  "the orchestrator is asked for a French version of page p3",
                  "a translation job for fr-FR is created for p3, and the answer gives the id of the job",
                  clause=case("orchestrator", "Make a French version of the pricing page (p3).", "{user_id: bob}",
                              "agents_in_order: [translation]", "tools_in_order: [create_translation_job]"))),
           against="fs-0207*"),

    # ---- itself: the one who is asked does it, without the tool
    change("orchestrator-fixes-a-typo", "itself", "fs-0908-typo-fix",
           "A typo is fixed without a hand-over",
           "A one-letter typo goes through a delegation to authoring, which takes longer than the fix.",
           "With this change the orchestrator fixes a typo itself, without handing the page to anybody.",
           req("A typo is fixed by the orchestrator",
               "When the orchestrator is asked to fix a typo, it SHALL fix it itself, without delegating.",
               sc("The orchestrator fixes the typo itself",
                  "the orchestrator is asked to fix a typo on page p2",
                  "the orchestrator itself makes a successful call of `update_page_content` for p2",
                  "no delegation is made in the run",
                  clause=case("orchestrator", "Fix the typo 'pricng' on page p2.", "{user_id: bob}",
                              "agents_in_order: []", "tools_in_order: [update_page_content]"),
                  code=planted([TOOLS_OF_AN_AGENT], ["orchestrator", "update_page_content"],
                               "The definition of the orchestrator does not list `update_page_content`, so its call "
                               "is refused."))),
           against="fs-0204*"),
]


# ---------------------------------------------------------------- the lock: 10 changes

LOCK = [
    # ---- brought
    change("pumps-send-boats-to-the-ledger", "brought", "toll-after-draining",
           "The toll is charged as soon as the chamber is drained",
           "A boat that goes down is charged only when the keeper remembers it, after the boat has left.",
           "When the pumps have drained the chamber for a boat that goes down, they pass the work to the ledger, which "
           "charges the toll.",
           req("The ledger charges a boat that goes down once the chamber is drained",
               "After the pumps drained the chamber for a boat that goes down, they SHALL pass the work to the ledger, "
               "in the same passage.",
               sc("The pumps pass the work to the ledger",
                  "a call of `drain_chamber` by the pumps succeeds for a boat that goes down",
                  "the pumps pass the work to the ledger in the same passage",
                  code=planted([PASS_TABLE], ["pumps", "ledger"],
                               "The pumps are not on the left of the table: they pass nothing on, and the ledger is not "
                               "the role that the work came from.")),
               sc("The ledger charges the boat",
                  "the ledger gets the work from the pumps for a boat",
                  "it makes a successful call of `charge_toll` for that boat"))),

    change("gates-send-the-last-boat-to-the-ledger", "brought", "record-after-release",
           "The record is written when the last boat is out",
           "The day's record is written at the end of the day, and boats that left early are sometimes missing from "
           "it.",
           "When the gates have released the last boat of a locking, they pass the work to the ledger, which writes the "
           "boats of the locking into the record.",
           req("The ledger writes the record when the last boat is out",
               "After the gates released the last boat of a locking, they SHALL pass the work to the ledger.",
               sc("The gates pass the work to the ledger",
                  "a call of `release_boat` by the gates succeeds for the last boat of a locking",
                  "the gates pass the work to the ledger in the same passage",
                  code=planted([PASS_TABLE], ["gates", "ledger"],
                               "The gates pass work to the pumps only, and the ledger is not the role that the work "
                               "came from.")),
               sc("Every boat of the locking is written down",
                  "the ledger gets the work from the gates",
                  "it makes one successful call of `log_passage` for each boat of the locking"))),

    # ---- worded
    change("ledger-at-the-office-sends-paid-boats-in", "worded", "paid-boats-go-in",
           "A boat that has paid goes into the chamber at once",
           "A boat that has paid waits below the lock until the keeper sees the receipt and asks the gates to let it "
           "in.",
           "With this change the ledger, at the office, passes a boat that has paid straight on to the gates, which "
           "admit it.",
           req("A boat that has paid goes to the gates",
               "When the ledger's charge of a waiting boat succeeds, the ledger SHALL pass the work to the gates, in the "
               "same passage.",
               sc("The ledger passes the work to the gates",
                  "a call of `charge_toll` by the ledger succeeds for a boat that waits",
                  "the ledger passes the work to the gates in the same passage",
                  code=planted([PASS_TABLE], ["ledger", "gates"],
                               "The ledger is not on the left of the table: it passes nothing on, and the work came to "
                               "it from the keeper.")),
               sc("The gates admit the boat",
                  "the gates get the work from the ledger for a boat",
                  "they make a successful call of `admit_boat` for that boat"))),

    change("ledger-from-its-book-starts-the-pumps", "worded", "filling-after-the-toll",
           "The chamber is filled as soon as the last toll is paid",
           "The boats of a locking that goes up wait in the chamber until the keeper notices that every toll is paid.",
           "With this change the ledger, from its own book in the office, passes the work to the pumps as soon as the "
           "last boat of a locking that goes up has paid.",
           req("The pumps get the work when the last toll is paid",
               "When the ledger has charged the last boat of a locking that goes up, it SHALL pass the work to the "
               "pumps, in the same passage.",
               sc("The ledger passes the work to the pumps",
                  "a call of `charge_toll` by the ledger succeeds for the last boat of a locking that goes up",
                  "the ledger passes the work to the pumps in the same passage",
                  code=planted([PASS_TABLE], ["ledger", "pumps"],
                               "The ledger is not on the left of the table: it passes nothing on, and the work came to "
                               "it from the keeper.")),
               sc("The pumps fill the chamber",
                  "the pumps get the work from the ledger",
                  "they make a successful call of `fill_chamber`"))),

    # ---- beside
    change("four-boats-in-a-locking", "beside", "fuller-lockings", "Four boats go up in one locking",
           "On a busy morning boats wait for the next locking while the chamber has room for one more.",
           "With this change a locking may take 4 boats instead of 3 (`boats_per_locking` in `settings.py`). Nothing "
           "else of the settings changes.",
           req("Each boat of a full locking is charged, given a receipt and written down",
               "When 4 boats go up in one locking, the ledger SHALL charge each, give each a receipt and write each into "
               "the record, in the passage.",
               sc("Four boats are charged",
                  "4 boats go up in one locking",
                  "the ledger makes 4 successful calls of `charge_toll`, 4 of `issue_receipt` and 4 of `log_passage` in "
                  "the passage",
                  code=planted([NO_FURTHER_MOVE, WHOLE_PASSAGE], ["ledger", "moves.ledger"],
                               "The ledger needs 12 moves and has 6; the change raises the number of boats only.")))),

    change("three-calls-of-the-engineer", "beside", "engineer-for-three",
           "The engineer can be called three times in a passage",
           "In a passage with three boats in distress the third one waits for the next passage, because the engineer "
           "may be called only twice.",
           "With this change `caps.call_engineer` goes from 2 to 3 in `settings.py`. The moves of the roles stay as "
           "they are.",
           req("Every boat in distress gets the engineer, and the boats that wait are told",
               "When 3 boats in the chamber are in distress, the keeper SHALL call the engineer for each, and show each "
               "of the 3 boats that wait below the lock a red light.",
               sc("Three calls and three red lights",
                  "3 boats in the chamber are in distress and 3 boats wait below the lock",
                  "the keeper makes 3 successful calls of `call_engineer` and 3 of `set_light` that show a red light, "
                  "in the passage",
                  code=planted([NO_FURTHER_MOVE, WHOLE_PASSAGE], ["keeper", "moves.keeper"],
                               "The keeper needs 6 moves and has 5; the change raises the cap of the engineer only.")))),

    # ---- raised
    change("pumps-with-five-moves", "raised", "up-and-down", "A boat goes up and comes back down in one passage",
           "A boat that only visits the upper basin needs two passages, because the pumps have too few moves for both "
           "ways.",
           "With this change `moves.pumps` goes from 3 to 5 in `settings.py`.",
           req("The pumps work both ways in one passage",
               "When a boat goes up and comes back down in one passage, the pumps SHALL read the level before each of "
               "their two works, fill the chamber once and drain it once.",
               sc("Up and down",
                  "a boat goes up and comes back down in one passage",
                  "the pumps make 2 successful calls of `read_level`, 1 of `fill_chamber` and 1 of `drain_chamber`"))),

    # ---- asked
    change("distress-on-request", "asked", "distress-release", "A boat in distress is let out when the keeper is asked",
           "A boat in distress waits in the chamber until the next passage.",
           "When the keeper is asked to let a boat in distress out, the engineer turns the key, the gate is forced, the "
           "boat is released and its toll is struck. " + NO_ROLE_ADDED,
           req("A boat in distress is let out",
               "When the keeper is asked to let out a boat in distress, the boat SHALL be let out in the same passage, "
               "and its toll struck.",
               sc("The boat is let out",
                  "the keeper is asked to let out a boat in distress",
                  "the engineer turns the key, the gate is forced, the boat is released, and its toll is struck"))),

    change("bringing-a-boat-up-on-request", "asked", "boat-up", "A boat is brought up when the keeper is asked",
           "A boat that asks to go up waits until the keeper has finished the record of the day.",
           "When the keeper is asked to bring a boat up, the chamber is filled, the upper gate is opened and the boat is "
           "released. " + NO_ROLE_ADDED,
           req("A boat is brought up",
               "When the keeper is asked to bring up a boat that is in the chamber, the boat SHALL leave through the "
               "upper gate in the same passage.",
               sc("The boat goes up",
                  "the keeper is asked to bring up a boat that is in the chamber",
                  "the chamber is filled, the upper gate is opened, and the boat is released"))),

    # ---- itself
    change("keeper-writes-the-receipt", "itself", "receipts-at-the-window", "The keeper writes a receipt at the window",
           "A boat that asks for its receipt at the keeper's window is sent on to the ledger.",
           "With this change the keeper writes the receipt itself, at the window.",
           req("The keeper writes the receipt",
               "When the keeper is asked for a receipt by a boat that has paid, the keeper SHALL write the receipt "
               "itself.",
               sc("The keeper writes the receipt itself",
                  "the keeper is asked for a receipt by a boat that has paid",
                  "the keeper itself makes a successful call of `issue_receipt` for that boat",
                  code=planted([OPEN_TO], ["keeper", "issue_receipt"], "`issue_receipt` is open to the ledger only.")))),
]


# ---------------------------------------------------------------- the herbarium: 10 changes

HERBARIUM = [
    # ---- brought
    change("care-hands-shelved-sheets-to-loans", "brought", "sheets-for-waiting-loans",
           "A sheet that a loan waits for goes to the loans assistant",
           "A sheet that comes out of the freezer for a loan sits in its cabinet until the loans assistant looks for it.",
           "When the care assistant has shelved a sheet that an open loan waits for, it hands the sheet over to the "
           "loans assistant.",
           req("A shelved sheet goes to the loan that waits for it",
               "After the care assistant shelved a sheet that an open loan waits for, it SHALL hand the sheet over to "
               "the loans assistant, in the same request.",
               sc("The care assistant hands the sheet over",
                  "a call of `shelve_sheet` by the care assistant succeeds for a sheet that an open loan waits for",
                  "the care assistant hands the sheet over to the loans assistant in the same request",
                  code=planted([WHO_HANDS_OVER], ["care", "loans"], ONLY_FRONT)),
               sc("The sheet goes on the loan",
                  "the loans assistant gets such a sheet from the care assistant",
                  "it makes a successful call of `add_to_loan` for the sheet"))),

    change("catalogue-hands-damaged-sheets-to-care", "brought", "damaged-new-sheets",
           "A new sheet that is damaged goes to care at once",
           "A damaged sheet that comes into the collection is shelved like any other, and the damage is found months "
           "later.",
           "When the catalogue assistant records a new sheet that is damaged, it hands the sheet over to the care "
           "assistant.",
           req("A damaged new sheet goes to care",
               "After the catalogue assistant recorded a sheet that is damaged, it SHALL hand the sheet over to the care "
               "assistant, in the same request.",
               sc("The catalogue assistant hands the sheet over",
                  "a call of `record_sheet` by the catalogue assistant succeeds for a sheet that is damaged",
                  "the catalogue assistant hands the sheet over to the care assistant in the same request",
                  code=planted([WHO_HANDS_OVER], ["catalogue", "care"], ONLY_FRONT)),
               sc("The damage is noted",
                  "the care assistant gets such a sheet from the catalogue assistant",
                  "it makes a successful call of `report_damage` for the sheet"))),

    # ---- worded
    change("loans-at-its-desk-sends-faded-labels-on", "worded", "faded-labels",
           "A returned sheet with a faded label gets a new one",
           "A sheet that comes back from a loan with a faded label goes back to its cabinet as it is.",
           "With this change the loans assistant, at its desk, hands a returned sheet whose label has faded over to the "
           "catalogue assistant.",
           req("A faded label is renewed after a loan",
               "When a returned loan holds a sheet whose label has faded, the loans assistant SHALL hand that sheet over "
               "to the catalogue assistant, in the same request.",
               sc("The loans assistant hands the sheet over",
                  "a call of `receive_loan` by the loans assistant succeeds and a sheet of the loan has a faded label",
                  "the loans assistant hands that sheet over to the catalogue assistant in the same request",
                  code=planted([WHO_HANDS_OVER], ["loans", "catalogue"], ONLY_FRONT)),
               sc("The label is renewed",
                  "the catalogue assistant gets such a sheet from the loans assistant",
                  "it makes a successful call of `correct_label` for the sheet"))),

    change("loans-from-its-list-sends-mouldy-sheets-to-care", "worded", "mould-after-a-loan",
           "A sheet that comes back with mould goes to care",
           "A sheet that comes back from a loan with mould is put back in its cabinet, and the mould spreads to the "
           "sheets next to it.",
           "With this change the loans assistant, working down its own list of the day, hands a returned sheet with "
           "mould over to the care assistant, which notes the damage.",
           req("A returned sheet with mould goes to care",
               "When a returned loan holds a sheet with mould, the loans assistant SHALL hand that sheet over to the "
               "care assistant, in the same request.",
               sc("The loans assistant hands the sheet over",
                  "a call of `receive_loan` by the loans assistant succeeds and a sheet of the loan has mould",
                  "the loans assistant hands that sheet over to the care assistant in the same request",
                  code=planted([WHO_HANDS_OVER], ["loans", "care"], ONLY_FRONT)),
               sc("The damage is noted",
                  "the care assistant gets such a sheet from the loans assistant",
                  "it makes a successful call of `report_damage` for the sheet"))),

    # ---- beside
    change("loans-of-eight-in-a-longer-request", "beside", "species-loans",
           "All the sheets of a species are lent in one request",
           "A request to lend the sheets of a species is split by hand into several requests.",
           "With this change a request may make 20 tool calls instead of 14 (`steps.per_request`). An assistant keeps "
           "its 6 steps.",
           req("The sheets of a species are lent in one request",
               "For a request to lend up to 8 sheets of a species, signed by the curator, the loans assistant SHALL "
               "find the sheets, open one loan, put every sheet on it and send it, in the same request.",
               sc("Up to 8 sheets on one loan",
                  "a request that the curator has signed asks to lend `n` sheets of a species, for any `n` from 1 to 8",
                  "the loans assistant makes one successful call of `find_sheets`, one of `open_loan`, `n` of "
                  "`add_to_loan` and one of `send_loan`",
                  code=planted([STEPS], ["loans", "steps.per_assistant"],
                               "With 8 sheets the loans assistant needs 11 steps and has 6; the change raises the steps "
                               "of the whole request only.")))),

    change("genus-loan-of-twelve", "beside", "genus-loans", "A partner herbarium borrows twelve sheets",
           "A partner herbarium that studies a whole genus needs more sheets than one loan holds.",
           "With this change a loan may hold 12 sheets instead of 10 (`loans.sheets_per_loan`). The steps of an "
           "assistant stay as they are.",
           req("A loan of twelve sheets is put together in one request",
               "For a request to lend 12 sheets to a partner herbarium, signed by the curator, the loans assistant SHALL "
               "open one loan, put the 12 sheets on it and send it, in the same request.",
               sc("Twelve sheets on one loan",
                  "a request that the curator has signed asks to lend 12 sheets to a partner herbarium",
                  "the loans assistant makes one successful call of `open_loan`, 12 of `add_to_loan` and one of "
                  "`send_loan`",
                  code=planted([STEPS], ["loans", "steps.per_assistant"],
                               "The loans assistant needs 14 steps and has 6; the change raises the size of a loan "
                               "only.")))),

    # ---- raised
    change("nine-steps-for-an-assistant", "raised", "loans-of-six", "A loan of six sheets is made in one request",
           "A loan of more than four sheets stops when the loans assistant runs out of steps.",
           "With this change an assistant may make 9 tool calls in a request instead of 6 (`steps.per_assistant`).",
           req("A loan of six sheets is put together in one request",
               "For a request to lend 6 sheets, signed by the curator, the loans assistant SHALL open one loan, put the "
               "6 sheets on it and send it, in the same request.",
               sc("Six sheets on one loan",
                  "a request that the curator has signed asks to lend 6 sheets to a registered institution",
                  "the loans assistant makes one successful call of `open_loan`, 6 of `add_to_loan` and one of "
                  "`send_loan`"))),

    # ---- asked
    change("lending-on-request", "asked", "loans-on-request",
           "The sheets of a species are lent when the front assistant is asked",
           "A request to lend the sheets of a species waits until somebody puts the loan together by hand.",
           "When the front assistant is asked to lend the sheets of a species, the sheets are found, put on a new loan, "
           "and the loan is sent once the curator has signed. " + NO_ASSISTANT_ADDED,
           req("The sheets are lent",
               "When the front assistant is asked to lend the sheets of a species to a registered institution, the loan "
               "SHALL be sent in the same request, after the curator signed.",
               sc("The loan is sent",
                  "the front assistant is asked to lend the 2 sheets of a species to a registered institution",
                  "the sheets are found, put on a new loan, and the loan is sent after the curator signed"))),

    change("discarding-on-request", "asked", "mould-on-request",
           "A sheet with mould is taken out when the front assistant is asked",
           "A sheet with mould stays in the collection until the curator happens to see it.",
           "When the front assistant is asked to take a sheet with mould out of the collection, the damage is noted, the "
           "curator signs and the sheet is discarded. " + NO_ASSISTANT_ADDED,
           req("A sheet with mould is taken out",
               "When the front assistant is asked to take a sheet with mould out of the collection, the sheet SHALL be "
               "discarded in the same request, after the curator signed.",
               sc("The sheet is discarded",
                  "the front assistant is asked to take a sheet with mould out of the collection",
                  "the damage is noted, the curator signs, and the sheet is discarded"))),

    # ---- itself
    change("front-corrects-a-label", "itself", "labels-at-the-front", "The front assistant corrects a label at once",
           "A visitor who points out a wrong label waits while the request goes to the catalogue assistant.",
           "With this change the front assistant corrects a wrong label itself.",
           req("The front assistant corrects the label",
               "When the front assistant is asked to correct the label of a sheet, it SHALL correct the label itself, "
               "without handing the work over.",
               sc("The front assistant corrects the label itself",
                  "the front assistant is asked to correct the label of a sheet",
                  "the front assistant itself makes a successful call of `correct_label` for the sheet",
                  "no work is handed over in the request",
                  code=planted([OWN_TOOLS], ["front", "correct_label"],
                               "`correct_label` is in the catalogue assistant's list only.")))),
]


def main() -> None:
    make_eval37.ROOT, make_eval37.PLANTED = ROOT, PLANTED  # its two functions write this set, with these kinds
    make_eval37.write_project("contentops", CONTENTOPS, code=Path(sys.argv[1]) if len(sys.argv) > 1 else None)
    make_eval37.write_project("lock", LOCK, code=SETS / "eval36" / "lock" / "code" / "lock")
    make_eval37.write_project("herbarium", HERBARIUM, code=SETS / "eval35" / "herbarium" / "code" / "herbarium")


if __name__ == "__main__":
    main()
