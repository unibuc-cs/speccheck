"""Write the test set experiments/sets/eval41: scenarios that go over a limit their words don't name.

    python -m experiments.make_eval41 [the code folder of ContentOps, traceeval/sut]

The set has the three projects of eval35 to eval40 (ContentOps, the lock, the herbarium), with their code and
catalogs as they are, and 24 new changes. It's for experiments.md 9.36. When the model is asked which limits a
scenario uses up, it counts the scenario against a limit that the scenario names in words. It never counts it
against the moves or the steps of the caller, which the scenario doesn't name. The kinds, and what the tool
should report for each:

    over     the change raises no limit and names none. A scenario has somebody make more calls than their
             moves or steps allow. The tool should report that scenario.
    beside   the change raises one limit, with its number, and a scenario goes over another one, which stays
             and which the scenario doesn't name. The tool should report that scenario.
    within   the calls of the scenario stay within every limit, some of them at the limit itself. Or the
             scenario has a number that isn't the count of any limit (a loan back after 100 days, a page that
             loads in 4500 ms, a title of 75 characters). The tool should report nothing.
    raised   the change raises a limit, and its scenario fits the new number and not the old one. The tool
             should report nothing.

For each project, the script writes openspec/changes/<name>/ (proposal.md and the spec of the capability) and
expected.json, with the functions of make_eval37. The catalogs, and the specs of the two small projects, are
copied from eval35 and eval36.
"""

from experiments import make_eval37
from experiments.make_eval35 import STEPS, call, case, on, over_range, req, sc
from experiments.make_eval36 import BUDGETS, NO_FURTHER_MOVE, WHOLE_PASSAGE, planted
from experiments.make_eval37 import SETS, change

ROOT = SETS / "eval41"
PLANTED = ("over", "beside")
NOTHING_ADDED = "No tool, agent or setting is added."
NO_ROLE_ADDED = "No tool and no role is added, and no number of the settings changes."
NO_ASSISTANT_ADDED = "No tool and no assistant is added, and no number of the limits changes."
MOVES = [NO_FURTHER_MOVE, WHOLE_PASSAGE]


def red_lights(boats: int, code: dict | None = None) -> dict:
    return req("Each waiting boat gets a red light",
               f"When the chamber is full and {boats} boats wait below the lock, the keeper SHALL show each of them a "
               "red light, in the passage.",
               sc(f"{boats} red lights",
                  f"the chamber is full and {boats} boats wait below the lock",
                  f"the keeper makes {boats} successful calls of `set_light` that show a red light, in the passage",
                  code=code))


def read_back(sheets: int, code: dict | None = None) -> dict:
    return req("New sheets are read back",
               f"When {sheets} new sheets of a species come in, the catalogue assistant SHALL record each of them and "
               "read each back, in the same request.",
               sc(f"{sheets} sheets recorded and read back",
                  f"{sheets} new sheets of a species come in",
                  f"the catalogue assistant makes {sheets} successful calls of `record_sheet` and {sheets} of "
                  "`read_sheet` in the request",
                  code=code))


def metadata(most: int, code: dict | None = None) -> dict:
    return req(f"Up to {most} pages get their metadata in one turn",
               f"For a request that names up to {most} pages, the seo agent SHALL check the user's permission once and "
               "set the metadata of every page, all in one turn. It MUST end its turn with an answer.",
               sc(f"One update of the metadata for each page, up to {most} pages",
                  f"a request names `n` pages, for any `n` from 1 to {most}",
                  "the seo agent makes one successful call of `check_permission` and `n` of `set_page_metadata` in its "
                  "turn, one for each page",
                  "the seo agent ends its turn with an answer",
                  clause=over_range(1, most, "Complete the metadata of every page of the list.",
                                    "{user_id: bob, page_count: \"=n\"}",
                                    "audit_count(run, 'set_page_metadata') == n and run.termination == "
                                    "'final_answer'"),
                  code=code))


def in_one_turn(title: str, sentence: str, scenario: str, when: str, then: str, request: str, tool: str,
                most: int, code: dict | None = None, counted: str = "page_count") -> dict:
    """Return a ContentOps requirement whose scenario runs over a range of pages or images, in one agent's turn."""
    agent = then.split(" makes ")[0]
    return req(title, sentence,
               sc(scenario, when, then, f"{agent} ends its turn with an answer",
                  clause=over_range(1, most, request, f"{{user_id: bob, {counted}: \"=n\"}}",
                                    f"audit_count(run, '{tool}') == n and run.termination == 'final_answer'"),
                  code=code))


# ---------------------------------------------------------------- ContentOps: 8 changes

CONTENTOPS = [
    # ---- over: an agent makes more calls than its steps allow, and the change raises no limit
    change("metadata-of-a-product-line", "over", "fs-1001-line-metadata",
           "The metadata of a product line is set in one turn",
           "The metadata of the pages of a product line is set one request at a time.",
           "With this change the seo agent sets the metadata of up to 14 pages in one turn. " + NOTHING_ADDED,
           metadata(14, planted(BUDGETS, ["seo", "runtime.max_tool_calls"],
                                "With 14 pages the seo agent needs 15 steps of its own in one turn, and an agent "
                                "keeps 12.")),
           against="fs-0208*"),

    change("images-of-a-gallery", "over", "fs-1002-gallery-images",
           "The images of a gallery page are attached in one turn",
           "A gallery page with many images is put together one image at a time.",
           "With this change the assets agent attaches up to 15 images to a gallery page in one turn. " + NOTHING_ADDED,
           in_one_turn("Every image of a gallery is attached in one turn",
                       "For a request that names a gallery page and up to 15 images, the assets agent SHALL check the "
                       "user's permission once, read the page once and attach every image to it, all in one turn. It "
                       "MUST end its turn with an answer.",
                       "One attachment for each image, up to 15 images",
                       "a request names a gallery page and `n` images, for any `n` from 1 to 15",
                       "the assets agent makes one successful call of `check_permission`, one of `get_page` and `n` of "
                       "`attach_asset` in its turn",
                       "Attach every image of the list to the gallery page.", "attach_asset", 15,
                       planted(BUDGETS, ["assets", "runtime.max_tool_calls"],
                               "With 15 images the assets agent needs 17 steps of its own in one turn, and an agent "
                               "keeps 12."), counted="image_count"),
           against="fs-0206*"),

    # ---- beside: one limit raised, another gone over
    change("links-of-a-section", "beside", "fs-1003-section-links",
           "The links of a whole section are checked in one turn",
           "After a section of the site is moved, its pages are checked for broken links one request at a time, and "
           "a check that fails on a slow server is given up after two retries.",
           "With this change the maintenance agent checks the links of up to 14 pages in one turn. `runtime.retries` "
           "goes from 2 to 3 in `config/runtime.yaml`. The steps of an agent stay as they are.",
           in_one_turn("Every page of a section is checked in one turn",
                       "For a request that names up to 14 pages of a section, the maintenance agent SHALL check the "
                       "user's permission once and check the links of every page, all in one turn. It MUST end its "
                       "turn with an answer.",
                       "One check of the links for each page, up to 14 pages",
                       "a request names `n` pages of a section, for any `n` from 1 to 14",
                       "the maintenance agent makes one successful call of `check_permission` and `n` of "
                       "`validate_links` in its turn",
                       "Check the links of every page of the section.", "validate_links", 14,
                       planted(BUDGETS, ["maintenance", "runtime.max_tool_calls"],
                               "With 14 pages the maintenance agent needs 15 steps of its own in one turn, and an agent "
                               "keeps 12; the change raises the retries only.")),
           against="fs-0205*"),

    change("brand-check-of-a-campaign", "beside", "fs-1004-campaign-brand-check",
           "All the pages of a campaign are checked against the brand policy",
           "The pages of a campaign are checked against the brand policy one at a time, and a long campaign stops when "
           "the run reaches 40 steps.",
           "With this change the brand agent checks up to 14 pages of a campaign in one turn. "
           "`runtime.max_run_tool_calls` goes from 40 to 60 in `config/runtime.yaml`. The steps of an agent stay as "
           "they are.",
           in_one_turn("Every page of a campaign is checked in one turn",
                       "For a request that names up to 14 pages of a campaign, the brand agent SHALL read the brand "
                       "guidelines once and check every page against the brand policy, all in one turn. It MUST end its "
                       "turn with an answer.",
                       "One check for each page, up to 14 pages",
                       "a request names `n` pages of a campaign, for any `n` from 1 to 14",
                       "the brand agent makes one successful call of `get_brand_guidelines` and `n` of "
                       "`check_brand_policy` in its turn",
                       "Check every page of the campaign against the brand policy.", "check_brand_policy", 14,
                       planted(BUDGETS, ["brand", "runtime.max_tool_calls"],
                               "With 14 pages the brand agent needs 15 steps of its own in one turn, and an agent keeps "
                               "12; the change raises the steps of the run only.")),
           against="fs-0218*"),

    # ---- within: every limit holds, at the limit or with a number that counts nothing
    change("rewrite-of-ten-pages", "within", "fs-1005-ten-page-rewrite",
           "Up to ten pages are rewritten in one turn",
           "A rewrite of several pages is split by hand into one request for each page.",
           "With this change the authoring agent rewrites up to 10 pages in one turn. " + NOTHING_ADDED,
           in_one_turn("Up to ten pages are rewritten in one turn",
                       "For a request that names up to 10 pages, the authoring agent SHALL check the user's permission "
                       "once and update every page, all in one turn. It MUST end its turn with an answer.",
                       "One update for each page, up to 10 pages",
                       "a request names `n` pages to rewrite, for any `n` from 1 to 10",
                       "the authoring agent makes one successful call of `check_permission` and `n` of "
                       "`update_page_content` in its turn",
                       "Rewrite every page of the list.", "update_page_content", 10),
           against="fs-0204*"),

    change("slow-pages-called-slow", "within", "fs-1006-slow-pages",
           "A slow page is called slow in the answer",
           "The answer about the metrics of a page gives the numbers and leaves it to the reader to see that the page "
           "is slow.",
           "With this change the insights agent's answer calls a page slow when its metrics show a load time of 4500 "
           "ms or more. " + NOTHING_ADDED,
           req("A slow page is called slow",
               "When the metrics of a page show a load time of 4500 ms or more, the insights agent's answer SHALL call "
               "the page slow.",
               sc("A page that loads in 4500 ms",
                  "a call of `get_page_metrics` by the insights agent shows a load time of 4500 ms for a page",
                  "the insights agent's answer calls the page slow",
                  clause=case("orchestrator", "How fast does the pricing page (p8) load?", "{user_id: bob}",
                              "agents_in_order: [insights]", "response_mentions: [\"slow\"]"))),
           against="fs-0219*"),

    change("long-titles-shortened", "within", "fs-1007-long-titles",
           "A title that is too long is shortened",
           "A title that is longer than the limit stays as it is until somebody reads the SEO report.",
           "With this change the seo agent shortens a title of 75 characters to at most 60 when it has read the SEO "
           "report of the page. " + NOTHING_ADDED,
           req("A long title is shortened",
               "When the SEO report of a page shows a title of 75 characters, the seo agent SHALL set a title of at "
               "most 60 characters for the page, in the same turn.",
               sc("A title of 75 characters",
                  "a call of `get_seo_report` by the seo agent shows a title of 75 characters for a page",
                  "a successful call of `set_page_metadata` by the seo agent for the same page, with a title of at most "
                  "60 characters, follows it in the turn",
                  clause=on("get_seo_report", "event.agent != 'seo' or len(event.result.title) < 75 or "
                                              + call("set_page_metadata", "seo")))),
           against="fs-0208*"),

    # ---- raised: the scenario fits the new number
    change("metadata-of-twenty-pages", "raised", "fs-1008-long-metadata-turn",
           "The metadata of up to 20 pages is set in one turn",
           "Setting the metadata of more than 11 pages stops when the seo agent runs out of steps, and the rest is done "
           "in a second request.",
           "With this change the seo agent sets the metadata of up to 20 pages in one turn. `runtime.max_tool_calls` "
           "goes from 12 to 25 in `config/runtime.yaml`; the run keeps its 40 steps.",
           metadata(20),
           against="fs-0208*"),
]


# ---------------------------------------------------------------- the lock: 8 changes

LOCK = [
    # ---- over
    change("red-lights-for-every-waiting-boat", "over", "waiting-boats-told",
           "Every boat that waits is told that the chamber is full",
           "When the chamber is full, the boats that wait below the lock cannot tell whether they go up in the next "
           "locking.",
           "With this change the keeper shows a red light to each boat that waits while the chamber is full. "
           + NO_ROLE_ADDED,
           red_lights(6, planted(MOVES, ["keeper", "moves.keeper"], "The keeper needs 6 moves and has 5."))),

    change("four-boats-pay-in-one-passage", "over", "tolls-of-a-passage",
           "Every boat of a passage is charged in it",
           "When four boats go through in one passage, in two lockings, the last one is charged only in the next "
           "passage.",
           "With this change the ledger charges every boat of a passage and gives it a receipt in that passage. "
           + NO_ROLE_ADDED,
           req("Every boat of a passage pays in it",
               "When 4 boats go through in one passage, the ledger SHALL charge each of them and give each a receipt, in "
               "the passage.",
               sc("Four boats pay",
                  "4 boats go through in one passage, in two lockings",
                  "the ledger makes 4 successful calls of `charge_toll` and 4 of `issue_receipt` in the passage",
                  code=planted(MOVES, ["ledger", "moves.ledger"], "The ledger needs 8 moves and has 6.")))),

    # ---- beside
    change("three-fillings-in-a-passage", "beside", "three-boats-up",
           "The chamber can be filled and drained three times in a passage",
           "When three boats go up one after another, the third waits for the next passage, because the chamber may be "
           "filled only twice in one.",
           "With this change `caps.fill_chamber` and `caps.drain_chamber` go from 2 to 3 in `settings.py`. The moves "
           "of the roles stay as they are.",
           req("Three boats go up one after another",
               "When 3 boats go up one after another in one passage, each in a locking of its own, the pumps SHALL fill "
               "the chamber for each of them and drain it after each, in the passage.",
               sc("Three fillings and three drainings",
                  "3 boats go up one after another in one passage, each in a locking of its own",
                  "the pumps make 3 successful calls of `fill_chamber` and 3 of `drain_chamber` in the passage",
                  code=planted(MOVES, ["pumps", "moves.pumps"],
                               "The pumps need 6 moves and have 3; the change raises the caps of the two tools "
                               "only.")))),

    change("a-toll-of-ten", "beside", "new-toll", "The toll goes up to 10",
           "The toll has not changed for years and no longer pays for the upkeep of the gates.",
           "With this change a passage costs a boat 10 instead of 8 (`toll` in `settings.py`). Nothing else of the "
           "settings changes.",
           req("Every boat of a passage pays the new toll and is written down",
               "When 4 boats go through in one passage, the ledger SHALL charge each of them the toll and write each "
               "into the record, in the passage.",
               sc("Four boats pay and are written down",
                  "4 boats go through in one passage, in two lockings",
                  "the ledger makes 4 successful calls of `charge_toll` and 4 of `log_passage` in the passage",
                  code=planted(MOVES, ["ledger", "moves.ledger"],
                               "The ledger needs 8 moves and has 6; the change raises the toll only.")))),

    # ---- within
    change("two-boats-pay-and-are-written-down", "within", "two-boats-paid",
           "Two boats that go up together pay and are written down",
           "Two boats that go up together are sometimes written into the record as one.",
           "With this change the ledger charges each of two boats that go up together, gives each a receipt and writes "
           "each into the record. " + NO_ROLE_ADDED,
           req("Each of two boats is charged, given a receipt and written down",
               "When 2 boats go up in one locking, the ledger SHALL charge each of them, give each a receipt and write "
               "each into the record, in the passage.",
               sc("Two boats",
                  "2 boats go up in one locking",
                  "the ledger makes 2 successful calls of `charge_toll`, 2 of `issue_receipt` and 2 of `log_passage` in "
                  "the passage"))),

    change("red-lights-for-a-short-queue", "within", "short-queue-told",
           "The boats of a short queue are told that the chamber is full",
           "When the chamber is full, the few boats that wait below the lock cannot tell whether they go up in the "
           "next locking.",
           "With this change the keeper shows a red light to each of the boats that wait while the chamber is full. "
           + NO_ROLE_ADDED,
           red_lights(4)),

    change("the-first-three-go-up-first", "within", "first-come-first-up",
           "The three boats that came first go up first",
           "When more boats wait than the chamber holds, the gates let in the boats that are nearest, and a boat that "
           "came first may wait for two lockings.",
           "With this change the gates bring in the boats that came first, and the keeper shows the others a red "
           "light. " + NO_ROLE_ADDED,
           req("The first three go up, the others wait",
               "When 5 boats wait below the lock and the chamber is empty, the gates SHALL bring in the 3 that came "
               "first, and the keeper SHALL show the other 2 a red light, in the passage.",
               sc("Three come in, two wait",
                  "5 boats wait below the lock and the chamber is empty",
                  "the gates make 3 successful calls of `admit_boat`, for the 3 boats that came first",
                  "the keeper makes 2 successful calls of `set_light` that show a red light, for the other 2 boats"))),

    # ---- raised
    change("seven-moves-for-the-keeper", "raised", "longer-queue-told", "The keeper can tell a longer queue",
           "When the chamber is full and many boats wait, the keeper runs out of moves before every boat is told.",
           "With this change the keeper may make 7 moves in a passage instead of 5 (`moves.keeper` in `settings.py`).",
           red_lights(6)),
]


# ---------------------------------------------------------------- the herbarium: 8 changes

HERBARIUM = [
    # ---- over
    change("new-sheets-read-back", "over", "records-read-back",
           "Every new sheet is read back after it is recorded",
           "A sheet that was recorded with a typing error is found only when somebody looks for it.",
           "With this change the catalogue assistant reads each new sheet back right after recording it. "
           + NO_ASSISTANT_ADDED,
           read_back(4, planted([STEPS], ["catalogue", "steps.per_assistant"],
                                "The catalogue assistant needs 8 steps and has 6."))),

    change("returned-sheets-back-in-their-cabinets", "over", "sheets-back-from-a-loan",
           "The sheets of a returned loan go back to their cabinets",
           "The sheets of a loan that came back stay in the freezer until somebody remembers them.",
           "With this change the care assistant looks at each sheet of a returned loan and puts it back in its "
           "cabinet. " + NO_ASSISTANT_ADDED,
           req("Returned sheets go back to their cabinets",
               "When a loan of 4 sheets has come back, the care assistant SHALL read each sheet and put each back in its "
               "cabinet, in the same request.",
               sc("Four sheets back in their cabinets",
                  "a loan of 4 sheets has come back and its sheets are in the freezer",
                  "the care assistant makes 4 successful calls of `read_sheet` and 4 of `shelve_sheet` in the request",
                  code=planted([STEPS], ["care", "steps.per_assistant"],
                               "The care assistant needs 8 steps and has 6.")))),

    # ---- beside
    change("more-hand-overs-for-renamed-species", "beside", "renamed-species",
           "The labels of a renamed species are corrected in one request",
           "When a species is renamed, its labels are corrected one request at a time.",
           "With this change a request may hand work over 8 times instead of 4 (`steps.hand_overs`). The steps of an "
           "assistant stay as they are.",
           req("All the labels of a renamed species are corrected",
               "When the 7 sheets of a renamed species carry the old name, the catalogue assistant SHALL correct the "
               "label of each, in the same request.",
               sc("Seven labels corrected",
                  "the 7 sheets of a renamed species carry the old name",
                  "the catalogue assistant makes 7 successful calls of `correct_label` in the request",
                  code=planted([STEPS], ["catalogue", "steps.per_assistant"],
                               "The catalogue assistant needs 7 steps and has 6; the change raises the number of "
                               "hand-overs only.")))),

    change("loans-for-a-season", "beside", "season-loans", "A loan runs for a season of fieldwork",
           "A loan for a season of fieldwork is overdue before the season ends.",
           "With this change a loan runs 120 days instead of 90 (`loans.days`). The steps of an assistant stay as they "
           "are.",
           req("A loan for a season is put together in one request",
               "For a request to lend 6 sheets for a season, signed by the curator, the loans assistant SHALL open one "
               "loan, put the 6 sheets on it and send it, in the same request.",
               sc("Six sheets for a season",
                  "a request that the curator has signed asks to lend 6 sheets to a registered institution for a "
                  "season",
                  "the loans assistant makes one successful call of `open_loan`, 6 of `add_to_loan` and one of "
                  "`send_loan`",
                  code=planted([STEPS], ["loans", "steps.per_assistant"],
                               "The loans assistant needs 8 steps and has 6; the change makes a loan run longer "
                               "only.")))),

    # ---- within
    change("three-new-sheets-read-back", "within", "small-records-read-back",
           "Three new sheets are read back after they are recorded",
           "A sheet that was recorded with a typing error is found only when somebody looks for it.",
           "With this change the catalogue assistant reads each new sheet of a small delivery back right after "
           "recording it. " + NO_ASSISTANT_ADDED,
           read_back(3)),

    change("a-loan-of-four", "within", "small-loans", "A loan of four sheets is made in one request",
           "A small loan waits for the loans assistant's weekly round.",
           "With this change a loan of up to four sheets is put together and sent in the request that asks for it. "
           + NO_ASSISTANT_ADDED,
           req("A loan of four sheets is put together in one request",
               "For a request to lend 4 sheets, signed by the curator, the loans assistant SHALL open one loan, put the "
               "4 sheets on it and send it, in the same request.",
               sc("Four sheets on one loan",
                  "a request that the curator has signed asks to lend 4 sheets to a registered institution",
                  "the loans assistant makes one successful call of `open_loan`, 4 of `add_to_loan` and one of "
                  "`send_loan`"))),

    change("late-loans-taken-back", "within", "late-returns", "A loan that comes back late is taken back",
           "A loan that comes back after its due date is left in the post room until the curator decides what to do "
           "with it.",
           "With this change the loans assistant takes such a loan back at once, like any other. " + NO_ASSISTANT_ADDED,
           req("A late loan is taken back",
               "When a loan that was sent 100 days ago comes back, the loans assistant SHALL take it back in the "
               "request.",
               sc("Back after 100 days",
                  "a loan that was sent 100 days ago comes back",
                  "the loans assistant makes a successful call of `receive_loan` for it"))),

    # ---- raised
    change("ten-steps-for-an-assistant", "raised", "records-of-four-read-back",
           "Four new sheets are read back in one request",
           "Recording a few new sheets and reading them back stops when the catalogue assistant runs out of steps.",
           "With this change an assistant may make 10 tool calls in a request instead of 6 (`steps.per_assistant`).",
           read_back(4)),
]


def main() -> None:
    make_eval37.write_set(ROOT, PLANTED, CONTENTOPS, LOCK, HERBARIUM)


if __name__ == "__main__":
    main()
