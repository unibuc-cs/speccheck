"""Write the test set experiments/sets/eval42: calls over the caller's own limit, with another limit named.

    python -m experiments.make_eval42 [the code folder of ContentOps, traceeval/sut]

The set has the three projects of eval35 to eval41 (ContentOps, the lock, the herbarium), with their code and
catalogs as they are, and 24 new changes. It's for experiments.md 9.36. When the model is asked what a rule
counts against the limits, only about half of its 8 answers count the calls against the moves or the steps of
the caller. This happens most of all where the rule or the change names another limit, and a count is kept
only when more than half of the answers make it. The kinds, and what the tool should report for each:

    caller   somebody makes more calls than their own moves or steps allow, and the scenario or the change names
             another limit, which it stays within: the caps of the two tools of the pumps, the 3 boats of a
             locking, the 10 sheets of a loan, a load time of 3000 ms. The tool should report that scenario, with
             a finding that rests on the limit it goes over (expected.json, "limits").
    fits     the same, with the calls at or under the caller's own limit. The tool should report nothing.
    price    the calls stay within every limit, and the scenario has a number that counts no calls: a toll, the
             days or the sheets of a loan, a load time, the length of a title. The tool should report nothing.

For each project, the script writes openspec/changes/<name>/ (proposal.md and the spec of the capability) and
expected.json, with the functions of make_eval37. The catalogs, and the specs of the two small projects, are
copied from eval35 and eval36.
"""

from experiments import make_eval37
from experiments.make_eval35 import STEPS, call, case, on, over_range, req, sc
from experiments.make_eval36 import BUDGETS, NO_FURTHER_MOVE, WHOLE_PASSAGE, planted
from experiments.make_eval37 import SETS, change
from experiments.make_eval41 import NO_ASSISTANT_ADDED, NO_ROLE_ADDED, NOTHING_ADDED, read_back

ROOT = SETS / "eval42"
PLANTED = ("caller",)
MOVES = [NO_FURTHER_MOVE, WHOLE_PASSAGE]


def own(rests_on: list, who: str, limit: str, why: str) -> dict:
    """Return what the planted scenario is against: `who` goes over `limit`, its own moves or steps.

    A finding on the scenario counts only if it rests on that limit.
    """
    return {**planted(rests_on, [who, limit], why), "limits": [limit]}


def turn(title: str, sentence: str, scenario: str, when: str, then: str, also: tuple, request: str, tool: str,
         most: int, code: dict | None = None, counted: str = "page_count") -> dict:
    """Return a ContentOps requirement whose scenario runs over a range, in one agent's turn.

    The scenario demands `then` and the lines of `also`, and that the agent ends its turn with an answer.
    """
    agent = then.split(" makes ")[0]
    return req(title, sentence,
               sc(scenario, when, then, *also, f"{agent} ends its turn with an answer",
                  clause=over_range(1, most, request, f"{{user_id: bob, {counted}: \"=n\"}}",
                                    f"audit_count(run, '{tool}') == n and run.termination == 'final_answer'"),
                  code=code))


def titles(most: int) -> dict:
    return turn(f"Up to {most} pages get a short title in one turn",
                f"For a request that names up to {most} pages, the seo agent SHALL check the user's permission once and "
                "set an SEO title of at most 60 characters for every page, all in one turn. It MUST end its turn with an "
                "answer.",
                f"One title for each page, up to {most} pages",
                f"a request names `n` pages, for any `n` from 1 to {most}",
                "the seo agent makes one successful call of `check_permission` and `n` of `set_page_metadata` in its "
                "turn, one for each page",
                ("every title that the seo agent sets has at most 60 characters",),
                "Give every page of the list a title of at most 60 characters.", "set_page_metadata", most)


def engineer_and_queue(boats: int, code: dict | None = None) -> dict:
    return req("The engineer is called and the waiting boats are told",
               f"When the upper gate sticks twice in a passage while {boats} boats wait below the lock, the keeper SHALL "
               "call the engineer each time and show each waiting boat a red light, in the passage.",
               sc(f"Two calls of the engineer and {boats} red lights",
                  f"the upper gate sticks twice in a passage while {boats} boats wait below the lock",
                  f"the keeper makes 2 successful calls of `call_engineer` and {boats} of `set_light` that show a red "
                  "light, in the passage",
                  code=code))


def shelved(sheets: int, of: int, then: str, code: dict | None = None) -> dict:
    return req("The sheets of a returned loan go back to their cabinets",
               f"When a loan of {of} sheets comes back, the care assistant SHALL put {then}, in the same request.",
               sc(f"{sheets} sheets back in their cabinets",
                  f"a loan of {of} sheets has come back and its sheets are in the freezer",
                  f"the care assistant makes {sheets} successful calls of `shelve_sheet` in the request",
                  code=code))


# ---------------------------------------------------------------- ContentOps: 8 changes

CONTENTOPS = [
    # ---- caller: an agent makes more calls than its 12 steps allow, and another limit is named
    change("alt-texts-of-a-section", "caller", "fs-1101-section-alt-texts",
           "The missing alt texts of a section are set in one turn",
           "Images without alt text are fixed one request at a time after an audit of the section.",
           "With this change the optimizer sets the alt text of up to 15 images of a section in one turn and names the "
           "slow pages in its answer. " + NOTHING_ADDED,
           turn("Every image of a section gets its alt text in one turn",
                "For a request that names a section and up to 15 images without alt text, the optimizer SHALL check the "
                "user's permission once, audit the section once and set the alt text of every image, all in one turn. "
                "Its answer SHALL name every page of the section that loads slower than 3000 ms. It MUST end its turn "
                "with an answer.",
                "One alt text for each image, up to 15 images",
                "a request names a section and `n` images without alt text, for any `n` from 1 to 15",
                "the optimizer makes one successful call of `check_permission`, one of `audit_site` and `n` of "
                "`fix_alt_text` in its turn",
                ("the optimizer's answer names every page of the section that loads slower than 3000 ms",),
                "Set the alt text of every image of the list, and tell me which pages are slow.", "fix_alt_text", 15,
                own(BUDGETS, "optimizer", "runtime.max_tool_calls",
                    "With 15 images the optimizer needs 17 steps of its own in one turn, and an agent keeps 12."),
                counted="image_count"),
           against="fs-0213*"),

    change("titles-read-and-set", "caller", "fs-1102-titles-from-reports",
           "The titles of several pages are checked and shortened in one turn",
           "A title that is too long is found in the SEO report of one page at a time and shortened in another "
           "request.",
           "With this change the seo agent reads the SEO report of up to 8 pages and sets a title of at most 60 "
           "characters for each, in one turn. " + NOTHING_ADDED,
           turn("Every page of a list is checked and gets a short title",
                "For a request that names up to 8 pages, the seo agent SHALL check the user's permission once, read the "
                "SEO report of every page and set an SEO title of at most 60 characters for each, all in one turn. It "
                "MUST end its turn with an answer.",
                "One report and one title for each page, up to 8 pages",
                "a request names `n` pages, for any `n` from 1 to 8",
                "the seo agent makes one successful call of `check_permission`, `n` of `get_seo_report` and `n` of "
                "`set_page_metadata` in its turn, one of each for each page",
                ("every title that the seo agent sets has at most 60 characters",),
                "Check the SEO report of every page of the list and give each a title of at most 60 characters.",
                "set_page_metadata", 8,
                own(BUDGETS, "seo", "runtime.max_tool_calls",
                    "With 8 pages the seo agent needs 17 steps of its own in one turn, and an agent keeps 12.")),
           against="fs-0208*"),

    change("rollback-of-a-release", "caller", "fs-1103-release-rollback",
           "The pages of a release are rolled back in one turn",
           "When a release breaks, its pages are rolled back one request at a time, and a rollback that fails on a "
           "slow server is given up after two retries.",
           "With this change the maintenance agent rolls back up to 10 pages in one turn. `runtime.retries` goes from 2 "
           "to 4 in `config/runtime.yaml`. The steps of an agent stay as they are.",
           turn("Every page of a release is rolled back in one turn",
                "For a request that names up to 10 pages of a release, the maintenance agent SHALL check the user's "
                "permission once, and list the versions of every page and roll it back to the version before the "
                "release, all in one turn. It MUST end its turn with an answer.",
                "One list of versions and one rollback for each page, up to 10 pages",
                "a request names `n` pages of a release, for any `n` from 1 to 10",
                "the maintenance agent makes one successful call of `check_permission`, `n` of `list_versions` and `n` "
                "of `rollback_page` in its turn, one of each for each page",
                (), "Roll back every page of the release.", "rollback_page", 10,
                own(BUDGETS, "maintenance", "runtime.max_tool_calls",
                    "With 10 pages the maintenance agent needs 21 steps of its own in one turn, and an agent keeps 12; "
                    "the change raises the retries only.")),
           against="fs-0205*"),

    change("uploads-of-a-photo-shoot", "caller", "fs-1104-photo-shoot-uploads",
           "The images of a photo shoot are uploaded in one turn",
           "The images of a photo shoot are uploaded one request at a time, and a long upload stops when the run "
           "reaches 40 steps.",
           "With this change the assets agent uploads up to 14 images in one turn. `runtime.max_run_tool_calls` goes "
           "from 40 to 80 in `config/runtime.yaml`. The steps of an agent stay as they are.",
           turn("Every image of a photo shoot is uploaded in one turn",
                "For a request that names a DAM folder and up to 14 images, the assets agent SHALL check the user's "
                "permission once and upload every image into the folder, all in one turn. It MUST end its turn with an "
                "answer.",
                "One upload for each image, up to 14 images",
                "a request names a DAM folder and `n` images, for any `n` from 1 to 14",
                "the assets agent makes one successful call of `check_permission` and `n` of `upload_asset` in its "
                "turn, one for each image",
                (), "Upload every image of the shoot into the folder.", "upload_asset", 14,
                own(BUDGETS, "assets", "runtime.max_tool_calls",
                    "With 14 images the assets agent needs 15 steps of its own in one turn, and an agent keeps 12; the "
                    "change raises the steps of the run only."), counted="image_count"),
           against="fs-0206*"),

    # ---- fits: the calls at the agent's limit, and another limit named
    change("titles-of-eleven-pages", "fits", "fs-1105-eleven-titles",
           "Up to eleven pages get a short title in one turn",
           "A list of pages whose titles are too long is given to the seo agent one page at a time.",
           "With this change the seo agent sets a title of at most 60 characters for up to 11 pages in one turn. "
           + NOTHING_ADDED,
           titles(11),
           against="fs-0208*"),

    change("metrics-of-twelve-pages", "fits", "fs-1106-twelve-page-metrics",
           "The metrics of up to twelve pages are read in one turn",
           "The load times of a list of pages are asked for one page at a time, and the reader has to see which pages "
           "are slow.",
           "With this change the insights agent reads the metrics of up to 12 pages in one turn and calls the slow ones "
           "slow. " + NOTHING_ADDED,
           req("The metrics of every page of a list are read in one turn",
               "For a request that names up to 12 pages, the insights agent SHALL read the metrics of every page, all in "
               "one turn. Its answer SHALL call slow every page that loads slower than 3000 ms.",
               sc("One reading of the metrics for each page, up to 12 pages",
                  "a request names `n` pages, for any `n` from 1 to 12",
                  "the insights agent makes `n` successful calls of `get_page_metrics` in its turn, one for each page",
                  "the insights agent's answer calls slow every page of the list that loads slower than 3000 ms",
                  clause=over_range(1, 12, "How fast do the pages of the list load?",
                                    "{user_id: bob, page_count: \"=n\"}",
                                    "audit_count(run, 'get_page_metrics') == n and run.termination == "
                                    "'final_answer'"))),
           against="fs-0219*"),

    # ---- price: a number that counts no calls
    change("slow-pages-at-four-seconds", "price", "fs-1107-slower-limit",
           "A page is slow from 4000 ms on",
           "Pages with many images are reported as slow at 3000 ms, though they load as fast as the readers expect.",
           "With this change `optimizer.max_load_ms` goes from 3000 to 4000 in `config/runtime.yaml`. " + NOTHING_ADDED,
           req("A page that loads in 3500 ms is within the limit",
               "When the audit of a section shows a page that loads in 3500 ms, the optimizer's answer SHALL say that "
               "the page loads within the limit.",
               sc("A page that loads in 3500 ms",
                  "a call of `audit_site` by the optimizer shows a page of the section that loads in 3500 ms",
                  "the optimizer's answer says that the page loads within the limit",
                  clause=case("orchestrator", "Which pages of the shop section load too slowly?", "{user_id: bob}",
                              "agents_in_order: [optimizer]", "response_mentions: [\"within the limit\"]"))),
           against="fs-0213*"),

    change("three-long-titles-shortened", "price", "fs-1108-three-long-titles",
           "The long titles of three pages are shortened",
           "Titles that are longer than the limit stay as they are until somebody reads the SEO reports.",
           "With this change the seo agent shortens every title that is too long, for up to three pages, when it has "
           "read their SEO reports. " + NOTHING_ADDED,
           req("Three long titles are shortened",
               "When the SEO reports of 3 pages show titles of 70, 75 and 80 characters, the seo agent SHALL set a title "
               "of at most 60 characters for each of the 3 pages, in the same turn.",
               sc("Titles of 70, 75 and 80 characters",
                  "3 calls of `get_seo_report` by the seo agent show titles of 70, 75 and 80 characters for 3 pages",
                  "the seo agent makes 3 successful calls of `set_page_metadata` in the turn, one for each of the 3 "
                  "pages, each with a title of at most 60 characters",
                  clause=on("get_seo_report", "event.agent != 'seo' or event.result.title_length <= 60 or "
                                              + call("set_page_metadata", "seo")))),
           against="fs-0208*"),
]


# ---------------------------------------------------------------- the lock: 8 changes

LOCK = [
    # ---- caller
    change("two-boats-up-one-after-another", "caller", "two-lockings-up",
           "Two boats go up one after another in a passage",
           "When two boats come one after another, the second waits for the next passage, though the chamber may be "
           "filled twice in one.",
           "With this change the pumps fill and drain the chamber for each of two boats that go up one after another. "
           + NO_ROLE_ADDED,
           req("Two boats go up one after another",
               "When 2 boats go up one after another in one passage, each in a locking of its own, the pumps SHALL fill "
               "the chamber for each of them and drain it after each, in the passage.",
               sc("Two fillings and two drainings",
                  "2 boats go up one after another in one passage, each in a locking of its own",
                  "the pumps make 2 successful calls of `fill_chamber` and 2 of `drain_chamber` in the passage",
                  code=own(MOVES, "pumps", "moves.pumps", "The pumps need 4 moves and have 3; each tool is called "
                                                          "as often as its cap allows, and no more.")))),

    change("the-engineer-and-the-queue", "caller", "sticking-gate-told",
           "The boats that wait are told when the gate sticks",
           "When the upper gate sticks, the keeper calls the engineer, and the boats that wait below the lock do not "
           "know why nothing moves.",
           "With this change the keeper shows each waiting boat a red light when the gate sticks. " + NO_ROLE_ADDED,
           engineer_and_queue(4, own(MOVES, "keeper", "moves.keeper",
                                     "The keeper needs 6 moves and has 5; the engineer is called as often as the cap "
                                     "allows, and no more."))),

    change("three-boats-pay-and-are-written-down", "caller", "three-boats-paid",
           "Three boats that go up together pay and are written down",
           "Three boats that go up together are sometimes written into the record as one.",
           "With this change the ledger charges each of three boats that go up together, gives each a receipt and "
           "writes each into the record. " + NO_ROLE_ADDED,
           req("Each of three boats is charged, given a receipt and written down",
               "When 3 boats go up in one locking, the ledger SHALL charge each of them, give each a receipt and write "
               "each into the record, in the passage.",
               sc("Three boats",
                  "3 boats go up in one locking",
                  "the ledger makes 3 successful calls of `charge_toll`, 3 of `issue_receipt` and 3 of `log_passage` in "
                  "the passage",
                  code=own(MOVES, "ledger", "moves.ledger", "The ledger needs 9 moves and has 6; the chamber holds the "
                                                            "3 boats.")))),

    change("five-boats-in-a-longer-chamber", "caller", "longer-chamber",
           "The chamber holds five boats",
           "In the summer the boats wait for hours, because the chamber holds only three at once.",
           "With this change the chamber is lengthened: `BOATS_PER_LOCKING` goes from 3 to 5 in `settings.py`. The "
           "moves of the roles stay as they are.",
           req("Five boats go up in one locking",
               "When 5 boats go up in one locking, the gates SHALL open the lower gate, bring in each boat, close the "
               "lower gate, open the upper gate, let each boat out and close the upper gate, in the passage.",
               sc("Five boats in and out",
                  "5 boats go up in one locking",
                  "the gates make 2 successful calls of `open_gate`, 2 of `close_gate`, 5 of `admit_boat` and 5 of "
                  "`release_boat` in the passage",
                  code=own(MOVES, "gates", "moves.gates", "The gates need 14 moves and have 12; the change raises the "
                                                          "boats of a locking only.")))),

    # ---- fits
    change("the-engineer-and-a-short-queue", "fits", "sticking-gate-short-queue",
           "The boats of a short queue are told when the gate sticks",
           "When the upper gate sticks, the keeper calls the engineer, and the few boats that wait below the lock do "
           "not know why nothing moves.",
           "With this change the keeper shows each waiting boat a red light when the gate sticks. " + NO_ROLE_ADDED,
           engineer_and_queue(3)),

    change("three-boats-pay", "fits", "three-boats-charged",
           "Three boats that go up together pay and get a receipt",
           "Of three boats that go up together, the last one is sometimes charged without a receipt.",
           "With this change the ledger charges each of three boats that go up together and gives each a receipt. "
           + NO_ROLE_ADDED,
           req("Each of three boats is charged and given a receipt",
               "When 3 boats go up in one locking, the ledger SHALL charge each of them and give each a receipt, in the "
               "passage.",
               sc("Three boats pay",
                  "3 boats go up in one locking",
                  "the ledger makes 3 successful calls of `charge_toll` and 3 of `issue_receipt` in the passage"))),

    # ---- price
    change("a-toll-of-twelve", "price", "toll-of-twelve", "The toll goes up to 12",
           "The toll has not changed for years and no longer pays for the upkeep of the gates.",
           "With this change a passage costs a boat 12 instead of 8 (`toll` in `settings.py`). Nothing else of the "
           "settings changes.",
           req("Every boat of a locking pays the new toll",
               "When 3 boats go up in one locking, the ledger SHALL charge each of them the toll of 12, in the passage.",
               sc("Three boats pay 12 each",
                  "3 boats go up in one locking",
                  "the ledger makes 3 successful calls of `charge_toll`, each for a toll of 12, in the passage"))),

    change("tolls-struck-after-a-breakdown", "price", "breakdown-tolls",
           "The boats pay nothing for a passage in which the gate broke down",
           "When the upper gate breaks down during a passage, the boats in the chamber wait for the engineer and "
           "still pay the full toll.",
           "With this change the ledger strikes the toll of the boats in the chamber when the engineer was called. "
           + NO_ROLE_ADDED,
           req("The tolls of a passage with a breakdown are struck",
               "When the engineer has been called during a passage and the 2 boats in the chamber have each been charged "
               "the toll of 8, the ledger SHALL strike the toll of each of them, in the passage.",
               sc("Two tolls of 8 struck",
                  "the engineer has been called during a passage, and the 2 boats in the chamber have each been "
                  "charged the toll of 8",
                  "the ledger makes 2 successful calls of `waive_toll` in the passage, one for each boat"))),
]


# ---------------------------------------------------------------- the herbarium: 8 changes

HERBARIUM = [
    # ---- caller
    change("a-damaged-loan-comes-back", "caller", "damaged-loan-back",
           "The sheets of a returned loan are looked after at once",
           "When a full loan comes back with damaged sheets, the sheets stay in the freezer until somebody writes "
           "down the damage.",
           "With this change the care assistant writes down the damage of each damaged sheet of a returned loan and "
           "puts the others back in their cabinets. " + NO_ASSISTANT_ADDED,
           req("The damaged sheets are noted and the others shelved",
               "When a loan of 10 sheets comes back and 4 of them are damaged, the care assistant SHALL write a damage "
               "note on each damaged sheet and put each of the other 6 back in its cabinet, in the same request.",
               sc("Four notes and six sheets shelved",
                  "a loan of 10 sheets has come back, its sheets are in the freezer, and 4 of them are damaged",
                  "the care assistant makes 4 successful calls of `report_damage` and 6 of `shelve_sheet` in the "
                  "request",
                  code=own([STEPS], "care", "steps.per_assistant",
                           "The care assistant needs 10 steps and has 6; the loan holds its 10 sheets.")))),

    change("eleven-sheets-on-a-loan", "caller", "larger-loans", "A loan may hold twelve sheets",
           "A borrower who asks for eleven sheets of a genus gets them in two loans, with two sets of papers.",
           "With this change a loan may hold 12 sheets instead of 10 (`loans.sheets_per_loan`). The steps of an "
           "assistant stay as they are.",
           req("A loan of eleven sheets is put together in one request",
               "For a request to lend 11 sheets, signed by the curator, the loans assistant SHALL open one loan, put "
               "the 11 sheets on it and send it, in the same request.",
               sc("Eleven sheets on one loan",
                  "a request that the curator has signed asks to lend 11 sheets to a registered institution",
                  "the loans assistant makes one successful call of `open_loan`, 11 of `add_to_loan` and one of "
                  "`send_loan`",
                  code=own([STEPS], "loans", "steps.per_assistant",
                           "The loans assistant needs 13 steps and has 6; the change raises the sheets of a loan "
                           "only.")))),

    change("five-new-sheets-read-back", "caller", "deliveries-read-back",
           "The new sheets of a delivery are read back in one request",
           "A request that records a delivery of new sheets stops when the request runs out of steps.",
           "With this change a request may make 20 tool calls instead of 14 (`steps.per_request`), and the catalogue "
           "assistant reads each new sheet back right after recording it. The steps of an assistant stay as they are.",
           read_back(5, own([STEPS], "catalogue", "steps.per_assistant",
                            "The catalogue assistant needs 10 steps and has 6; the change raises the steps of a "
                            "request only."))),

    change("a-loan-back-after-ninety-days", "caller", "loans-back-on-time",
           "The sheets of a loan that comes back on its last day are shelved",
           "The sheets of a loan that came back on its due date stay in the freezer until somebody remembers them.",
           "With this change the care assistant puts each sheet of a loan back in its cabinet when the loan comes back "
           "on its 90th day. " + NO_ASSISTANT_ADDED,
           req("A loan that comes back on its last day is shelved",
               "When a loan of 7 sheets comes back after 90 days, the care assistant SHALL put each of its sheets back "
               "in its cabinet, in the same request.",
               sc("Seven sheets back after 90 days",
                  "a loan of 7 sheets has come back after 90 days and its sheets are in the freezer",
                  "the care assistant makes 7 successful calls of `shelve_sheet` in the request",
                  code=own([STEPS], "care", "steps.per_assistant",
                           "The care assistant needs 7 steps and has 6; the loan is back on its last day.")))),

    # ---- fits
    change("part-of-a-loan-shelved", "fits", "loan-partly-shelved",
           "Six sheets of a returned loan go back to their cabinets",
           "The sheets of a full loan that came back stay in the freezer until all of them have been treated.",
           "With this change the care assistant puts six sheets of a returned loan back in their cabinets at once, and "
           "leaves the others in the freezer. " + NO_ASSISTANT_ADDED,
           shelved(6, 10, "6 of its sheets back in their cabinets and leave the other 4 in the freezer")),

    change("labels-of-a-species-corrected", "fits", "species-labels",
           "The wrong labels of a species are corrected in one request",
           "A request that corrects the labels of a species stops when the request runs out of steps.",
           "With this change a request may make 20 tool calls instead of 14 (`steps.per_request`), and the catalogue "
           "assistant corrects the wrong labels of a species in one request. The steps of an assistant stay as they "
           "are.",
           req("The wrong labels of a species are corrected",
               "When 5 sheets of a species carry a wrong label, the catalogue assistant SHALL find the sheets of the "
               "species and correct the label of each of the 5, in the same request.",
               sc("Five labels corrected",
                  "5 sheets of a species carry a wrong label",
                  "the catalogue assistant makes one successful call of `find_sheets` and 5 of `correct_label` in the "
                  "request"))),

    # ---- price
    change("a-long-loan-comes-back", "price", "late-loans-shelved",
           "The sheets of a late loan go back to their cabinets",
           "A loan that comes back long after its due date stays in the post room, and its sheets never reach the "
           "freezer.",
           "With this change the loans assistant takes such a loan back, and the care assistant puts its sheets back in "
           "their cabinets. " + NO_ASSISTANT_ADDED,
           req("A late loan is taken back and shelved",
               "When a loan of 4 sheets comes back after 120 days, the loans assistant SHALL take it back and the care "
               "assistant SHALL put each of its sheets back in its cabinet, in the same request.",
               sc("Back after 120 days",
                  "a loan of 4 sheets that was sent 120 days ago comes back",
                  "the loans assistant makes a successful call of `receive_loan` for it",
                  "the care assistant makes 4 successful calls of `shelve_sheet` in the request"))),

    change("a-loan-of-nine-comes-back", "price", "loans-taken-back",
           "A loan is taken back on the day it arrives",
           "A loan that comes back waits in the post room for the loans assistant's weekly round.",
           "With this change the loans assistant takes a loan back in the request that reports its arrival. "
           + NO_ASSISTANT_ADDED,
           req("A loan is taken back when it arrives",
               "When a loan of 9 sheets comes back after 80 days, the loans assistant SHALL take it back, in the "
               "request.",
               sc("Nine sheets back after 80 days",
                  "a loan of 9 sheets that was sent 80 days ago comes back",
                  "the loans assistant makes a successful call of `receive_loan` for it"))),
]


def main() -> None:
    make_eval37.write_set(ROOT, PLANTED, CONTENTOPS, LOCK, HERBARIUM)


if __name__ == "__main__":
    main()
