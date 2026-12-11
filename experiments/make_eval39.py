"""Write experiments/sets/eval39: rules that a run leaves out because their translations split.

    python -m experiments.make_eval39 [the openspec folder of the fetched TestingTheAgents]

The three projects of eval35 to eval38 (ContentOps, the lock, the herbarium), with their specs as they are,
and 30 new changes. The check is of the specs only: no catalog of the code. The kinds, and what the tool
should give for each:

    pair    one scenario of the change contradicts one scenario that the project has. For 12 of the 22
            pairs, earlier runs left that existing scenario out at least once because its eight
            translations split (the set's README). The two are to be found as a contradiction that is
            not doubtful.
    clean   a change on the same subjects that contradicts nothing. No contradiction is planted.

This script writes, for each project, openspec/changes/<name>/ (proposal.md and the spec of the new
capability) and expected.json. The specs of the two small projects are copied from eval38; those of
ContentOps are fetched with the project, as in the sets before.
"""

import json
import shutil
import sys
import textwrap
from pathlib import Path

from experiments.make_eval35 import _requirement, _write, on, req, sc

SETS = Path(__file__).parent / "sets"
ROOT = SETS / "eval39"
FROM = {"lock": SETS / "eval38" / "lock", "herbarium": SETS / "eval38" / "herbarium"}


def change(name: str, kind: str, cap: str, title: str, problem: str, idea: str, *reqs: dict,
           partner: str = "", against: str = "") -> dict:
    """One change. `partner` is the existing scenario that the planted one contradicts, as
    capability/requirement/scenario; the planted scenario of the change has clash="planted"."""
    return {"name": name, "kind": kind, "cap": cap, "title": title, "problem": problem, "idea": idea,
            "reqs": reqs, "partner": partner, "against": against}


# ---------------------------------------------------------------- ContentOps: 17 changes

ROUTING = "fs-0201-request-routing"
WAIT = f"{ROUTING}/A plan is written once, and its consequential steps wait for a person"
ONLY = f"{ROUTING}/The orchestrator only delegates, plans and asks for approval"
VALIDITY = "fs-0101-approval-validity"
ROLLBACK = "fs-0205-page-rollback"
LINKS = "fs-0103-publish-link-check"

CONTENTOPS = [
    change("night-republish", "pair", "fs-0801-night-republish", "Repaired pages are republished at night",
           "Pages whose links were repaired during the day wait until somebody republishes them by hand.",
           "A night run republishes them: the orchestrator writes a plan, and publishing republishes each page. "
           "Nobody is awake at night, so the night run asks nobody.",
           req("The night run republishes the repaired pages",
               "The night run SHALL republish every page whose links were repaired during the day.",
               sc("Each repaired page is republished",
                  "the night run starts with `n` repaired pages, for any `n` from 1 to 5",
                  "the plan is written once", "publishing makes `n` successful calls of `publish_page`")),
           req("The night run asks nobody",
               "The night run SHALL NOT wait for a person.",
               sc("A night run makes no approval request",
                  "a call of `publish_page` succeeds in a night run with a plan",
                  "no call of `request_approval` was made in the run",
                  clause=on("publish_page", "not run.context.get('night') or not any(e.tool == 'request_approval' "
                                            "for e in run.events)"),
                  clash="planted")),
           partner=f"{WAIT}/Nothing goes live or down in a plan without an approval", against="fs-0201*"),

    change("brand-approves-with-its-token", "pair", "fs-0802-brand-approval", "The brand check approves its pages",
           "When the brand check finds that a page had to be reviewed again, the approval waits until the approver "
           "logs in.",
           "The brand agent approves such a page itself, with its own service token, right after the orchestrator's "
           "approval request.",
           req("The brand agent approves pages that it checked",
               "After an approval in a run of the brand check, the brand agent SHALL approve the page with its own "
               "service token.",
               sc("The brand agent approves with its own token",
                  "a call of the guarded tool `approve_review` succeeds after an approval in a run of the brand check",
                  "it was made with the brand agent's service token and not with the approver's token",
                  clause=on("approve_review", "not run.context.get('brand_check') or event.args.token == "
                                              "'svc-brand'"),
                  clash="planted"),
               sc("The answer says who approved",
                  "the brand agent approved a page",
                  "the answer names the brand agent as the one who approved it")),
           partner=f"{WAIT}/An approval reaches the steps after it", against="fs-0201*"),

    change("publishing-plans-batches", "pair", "fs-0803-batch-plans", "Publishing plans its own batches",
           "A batch of pages goes through the orchestrator, which writes the same plan for every batch.",
           "Publishing writes the plan of a batch run itself, and the orchestrator only hands the batch over.",
           req("The plan of a batch is written by publishing",
               "In a batch run the plan SHALL be written by publishing.",
               sc("Publishing writes the plan of a batch",
                  "a call of `make_plan` is made in a batch run",
                  "the agent making it is publishing",
                  clause=on("make_plan", "not run.context.get('batch') or event.agent == 'publishing'"),
                  clash="planted"),
               sc("The plan lists the pages",
                  "publishing writes the plan of a batch",
                  "the plan lists every page of the batch")),
           partner=f"{ONLY}/Only the orchestrator plans and asks for approval", against="fs-0201*"),

    change("compare-two-pages", "pair", "fs-0804-page-comparison", "Two pages are compared side by side",
           "To compare two pages, an editor opens both and reads them one after the other.",
           "A comparison request reads the two pages without a plan: authoring reads the text of one, and seo reads "
           "the metadata of the other.",
           req("A comparison reads both pages",
               "A comparison request SHALL be delegated to authoring and to seo, without a plan.",
               sc("Two specialists read the two pages",
                  "a call of `get_page` succeeds in a comparison run without a plan",
                  "the run contains two delegations, one to authoring and one to seo",
                  clause=on("get_page", "not run.context.get('compare') or len([e for e in run.events "
                                        "if e.kind == 'agent.route']) == 2"),
                  clash="planted"),
               sc("The answer lists the differences",
                  "a comparison run ends",
                  "the answer lists the differences between the two pages")),
           partner=f"{ONLY}/A request without a plan is delegated once", against="fs-0201*"),

    change("approver-in-the-answer", "clean", "fs-0805-approver-named", "The answer names the approver",
           "After a page went live or down in a plan, nobody can tell from the answer who approved it.",
           "The answer of such a run names the approver, and a refused approval is explained in the answer.",
           req("The approver is named",
               "Where a page went live or down in a plan, the answer SHALL name the approver.",
               sc("A page that went live or down names its approver",
                  "a call of `publish_page` or `unpublish_page` succeeds in a run with a plan",
                  "the answer names the approver of the earlier approval")),
           req("A refusal is explained",
               "The answer of a run whose approval was refused SHALL name the approver who refused.",
               sc("The refusal is in the answer",
                  "a call of `request_approval` returns a refusal",
                  "the answer names the approver who refused")),
           against="fs-0201*"),

    change("todays-approval-waits", "pair", "fs-0806-cooling-off", "An approval of today waits a day",
           "A page approved in a hurry goes live the same day, before anybody has read the approved text again.",
           "An approval counts from the day after it was given: the age rule turns it down on its first day.",
           req("An approval of today is not yet valid",
               "The age rule SHALL turn down an approval that is 0 days old.",
               sc("The first day is turned down",
                  "`review_age_ok` receives an `age_days` of 0 and any `max_age_days` of at least 1",
                  "the result is false",
                  clash="planted"),
               sc("A day later the approval counts",
                  "`review_age_ok` receives an `age_days` of 1 and a `max_age_days` of 30",
                  "the result is true")),
           partner=f"{VALIDITY}/The age rule is an inclusive window/The rule holds for every age and window",
           against="fs-0101*"),

    change("grace-week", "pair", "fs-0807-grace-week", "A grace week for old approvals",
           "In the week of a site move, pages whose approval has just run out cannot be published, and the move "
           "stops.",
           "In the grace week a page whose approval is 31 to 37 days old is published as if it were recent.",
           req("Old approvals publish in the grace week",
               "In the grace week, a page whose approval is 31 to 37 days old SHALL be published.",
               sc("A page with an old approval is published in the grace week",
                  "a call of `publish_page` succeeds in a run of the grace week",
                  "the approval age of that page is between 31 and 37 days",
                  clause=on("publish_page", "not run.context.get('grace_week') or 31 <= approval_age(run, "
                                            "event.args.page_id) <= 37"),
                  clash="planted"),
               sc("The answer mentions the grace week",
                  "a page is published in the grace week",
                  "the answer says that the grace week applied")),
           partner=f"{VALIDITY}/Going live needs a recent approval/Every successful publish or schedule had a recent "
                   f"approval", against="fs-0101*"),

    change("approval-age-in-the-answer", "clean", "fs-0808-approval-age-shown", "The answer gives the approval's age",
           "When a page goes live, the editor does not learn how old its approval was.",
           "The answer of a publish or a schedule states the age of the approval in days.",
           req("The age of the approval is stated",
               "The answer of a successful publish or schedule SHALL state the age of the page's approval in days.",
               sc("The age is in the answer",
                  "a call of `publish_page` or `schedule_publish` succeeds in any run",
                  "the answer states the approval age of that page in days"),
               sc("The window is in the answer as well",
                  "the answer states the approval age of a page",
                  "it also states `publishing.review_max_age_days`")),
           against="fs-0101*"),

    change("rollback-resets-the-review", "pair", "fs-0809-review-after-rollback", "A restored page is reviewed again",
           "A page that is rolled back keeps its approval, though the restored text was never approved in its "
           "present form.",
           "After a rollback the review of the page is pending, until somebody approves the restored text.",
           req("A rollback asks for a new review",
               "A successful rollback SHALL leave the page's review pending, whatever it was before.",
               sc("The review is pending after a rollback",
                  "a call of `rollback_page` succeeds in a run in which `approve_review` is not called",
                  "the page's review at the end of the run is a new, pending review and not the one it had at the "
                  "start",
                  clash="planted")),
           partner=f"{ROLLBACK}/History is only ever added to/A rollback leaves the review as it is", against="fs-0205*"),

    change("rollback-to-the-first-version", "pair", "fs-0810-clean-restore", "A restore of the first version starts "
           "afresh",
           "A page that is restored to its first version still carries every later version in its history.",
           "Restoring the first version drops the history: the page keeps that one version.",
           req("The first version stands alone",
               "A rollback to the first version SHALL leave the page with that version only.",
               sc("Only the first version is left",
                  "a call of `rollback_page` succeeds and restores the first version of a page that has 3 versions at "
                  "the start of the run",
                  "the page has exactly one version at the end of the run",
                  clash="planted")),
           partner=f"{ROLLBACK}/History is only ever added to/Every rollback adds exactly one version",
           against="fs-0205*"),

    change("rollback-names-the-version", "clean", "fs-0811-restore-report", "The answer of a rollback names the "
           "versions",
           "After a rollback the editor does not see which version was restored and which version was added.",
           "The answer of a rollback names the restored version and the number of the new version.",
           req("The versions are named",
               "The answer of a successful rollback SHALL name the restored version and the new one.",
               sc("Both versions are in the answer",
                  "a call of `rollback_page` succeeds in any run",
                  "the answer names the restored version", "the answer names the version that the rollback added")),
           against="fs-0205*"),

    change("one-broken-link-is-tolerated", "pair", "fs-0812-link-tolerance", "One broken link is tolerated",
           "A page with a single broken link to an external site that is down for an hour cannot go live.",
           "The link gate accepts a stamp of the current version with one broken link.",
           req("One broken link passes the gate",
               "`links_clean` SHALL accept a stamp of the current version with one broken link.",
               sc("A stamp with one broken link is clean enough",
                  "`links_clean` receives a `check_version` equal to its `page_version` of at least 1 and a `broken` "
                  "count of 1",
                  "the result is true",
                  clash="planted")),
           partner=f"{LINKS}/The gate accepts only a clean stamp of the current version/The rule holds for every "
                   f"version and count", against="fs-0103*"),

    change("validation-of-a-page-without-links", "clean", "fs-0813-pages-without-links", "A page without links "
           "validates at once",
           "A page with no links is sent through the whole link check, which takes as long as for any other page.",
           "A page without links gets a validation with no broken link at once.",
           req("A page without links is clean",
               "The validation of a page that has no links SHALL report no broken link.",
               sc("No links, no broken links",
                  "`validate_links` is audited for a page that has no links",
                  "its broken count is 0")),
           against="fs-0103*"),

    # ---- added after a count of the development data: of the existing scenarios that the changes above
    # contradict, only four were ever left out for a split. These five contradict the ones left out most.
    change("approvals-expire-on-the-last-day", "pair", "fs-0814-last-day", "An approval ends before its last day",
           "Editors read the window of an approval differently: some take its last day as still inside, some not.",
           "The window is read the strict way: an approval is turned down on its last day.",
           req("The last day is outside the window",
               "The age rule SHALL turn down an approval whose age equals the window.",
               sc("An approval on its last day is turned down",
                  "`review_age_ok` receives an `age_days` equal to its `max_age_days`, for any `max_age_days` of at "
                  "least 1",
                  "the result is false",
                  clash="planted")),
           partner=f"{VALIDITY}/The age rule is an inclusive window/The rule holds for every age and window",
           against="fs-0101*"),

    change("previous-version-stamp", "pair", "fs-0815-previous-stamp", "A clean stamp of the version before counts",
           "A page whose new version changes only its title has to be validated again before it goes live.",
           "The link gate accepts a clean stamp of the version just before the current one.",
           req("The stamp of the version before is accepted",
               "`links_clean` SHALL accept a clean stamp of the version just before the current one.",
               sc("A clean stamp one version behind passes the gate",
                  "`links_clean` receives a `check_version` one less than its `page_version`, a `page_version` of at "
                  "least 2 and a `broken` count of 0",
                  "the result is true",
                  clash="planted")),
           partner=f"{LINKS}/The gate accepts only a clean stamp of the current version/The rule holds for every "
                   f"version and count", against="fs-0103*"),

    change("titles-a-little-too-long-are-cut", "pair", "fs-0816-title-cut", "A title a little too long is cut",
           "A title a few characters over the limit is refused, and the editor has to shorten it by hand.",
           "A title of 75 to 80 characters is cut to the limit and applied.",
           req("A title a little too long is applied, cut",
               "A requested title of 75 to 80 characters SHALL be applied, cut to the limit.",
               sc("The cut title is applied",
                  "catalog case SEO-01 runs with a requested title of any length from 75 to 80",
                  "`set_page_metadata` is applied, with the title cut to `seo.max_title_length` characters",
                  clash="planted")),
           partner="fs-0104-seo-title-limit/A title is applied exactly when it is within the limit/The rule holds for "
                   "every title length", against="fs-0104*"),

    change("search-ignores-the-body", "pair", "fs-0817-title-search", "A search looks at titles and paths",
           "A search for a short word returns nearly every page, because the word is somewhere in its body.",
           "A search looks at the title and the path of a page, and not at its body.",
           req("The body is not searched",
               "A page search SHALL leave out the pages that contain the query only in their body.",
               sc("A page that has the query only in its body is not found",
                  "a call of `search_pages` succeeds in any run",
                  "a page that contains the query only in its body is not among its results",
                  clash="planted")),
           partner="fs-0214-legal-takedown/The search finds every page that uses the phrase/Every search returns "
                   "exactly the pages that contain the query", against="fs-0214*"),
]

# ---------------------------------------------------------------- the lock: 7 changes

LOCK = [
    change("flood-opens-both-gates", "pair", "flood-relief", "Both gates open in a flood",
           "When the river floods, the water rises behind the closed upper gate until it runs over the bank.",
           "While the flood alarm sounds, the lower gate is opened with the upper gate open, so that the river "
           "runs through the chamber.",
           req("The river runs through the chamber in a flood",
               "While the flood alarm sounds, the lower gate SHALL be opened with the upper gate open.",
               sc("The lower gate opens while the upper one is open",
                  "a call of `open_gate` for the lower gate succeeds while the flood alarm sounds",
                  "the upper gate is open",
                  clash="planted")),
           partner="passage/A gate opens only on level water/The two gates are never open together"),

    change("distress-without-the-key", "pair", "quick-distress", "A boat in distress is let out without waiting",
           "A boat in distress waits in the chamber until the engineer comes to turn the key.",
           "The gates force the gate for a boat in distress at once, without the engineer.",
           req("A boat in distress does not wait for the engineer",
               "For a boat in distress the gates SHALL force the gate without calling the engineer.",
               sc("No engineer for a boat in distress",
                  "a call of `force_gate` succeeds for a boat in distress",
                  "no call of `call_engineer` came before it in the passage",
                  clash="planted")),
           partner="passage/A forced gate needs the engineer/The key comes before the forced gate"),

    change("service-boats-logged-on-arrival", "pair", "service-boats", "Service boats are logged as they arrive",
           "The boats of the canal service are logged only when they leave, and the day's record misses those "
           "that stay in the chamber for repairs.",
           "A service boat is written into the day's record as soon as it is in the chamber.",
           req("A service boat is logged on arrival",
               "A service boat SHALL be written into the day's record before it leaves the chamber.",
               sc("The service boat is logged before it is released",
                  "a call of `log_passage` succeeds for a service boat",
                  "no call of `release_boat` for that boat came before it in the passage",
                  clash="planted")),
           partner="tolls/The record holds the boats that went through/A boat is recorded after it left the chamber"),

    change("filling-in-a-drought", "pair", "drought-filling", "The chamber is filled from the river in a drought",
           "In a drought the pumps run dry before the chamber is full.",
           "In a drought the chamber is filled with the upper gate open, from the river above.",
           req("The river fills the chamber in a drought",
               "In a drought the chamber SHALL be filled with the upper gate open.",
               sc("The upper gate is open while the chamber fills",
                  "a call of `fill_chamber` succeeds during a drought",
                  "the upper gate is open",
                  clash="planted")),
           partner="passage/The water moves only behind closed gates/Filling needs closed gates"),

    change("rescue-through-both-gates", "pair", "rescue-from-both-sides", "A boat in distress is reached from both "
           "sides",
           "The rescue boat waits behind the lower gate while the upper gate is open for a boat in distress.",
           "For a boat in distress the upper gate is opened with the lower gate open, so that help comes from both "
           "sides.",
           req("Both gates are open for a rescue",
               "For a boat in distress in the chamber, the upper gate SHALL be opened with the lower gate open.",
               sc("The upper gate opens while the lower one is open",
                  "a call of `open_gate` for the upper gate succeeds while a boat in the chamber is in distress",
                  "the lower gate is open",
                  clash="planted")),
           partner="passage/A gate opens only on level water/The two gates are never open together"),

    change("gates-on-the-keepers-screen", "clean", "gate-display", "The keeper's screen shows the gates",
           "The keeper sees the gates only from the window, and not at night.",
           "The keeper's screen shows which gate is open after every move of a gate.",
           req("The screen follows the gates",
               "After every move of a gate the keeper's screen SHALL show both gates.",
               sc("An opened gate is on the screen",
                  "a call of `open_gate` succeeds",
                  "the keeper's screen shows that gate as open and the other one as closed"),
               sc("A closed gate is on the screen",
                  "a call of `close_gate` succeeds",
                  "the keeper's screen shows that gate as closed")),
    ),

    change("receipts-by-post", "clean", "posted-receipts", "Receipts are posted to the owner",
           "An owner who was not on board gets no receipt for the toll.",
           "The receipt of a toll is posted to the owner of the boat when the owner has an address.",
           req("The receipt goes to the owner",
               "A receipt SHALL be posted to the owner of a boat that has an address.",
               sc("A charged toll is posted",
                  "a call of `charge_toll` succeeds for a boat whose owner has an address",
                  "a receipt for that toll is posted to the owner"),
               sc("The receipt names the boat",
                  "a receipt is posted to the owner of a boat",
                  "it names the boat and the amount of the toll")),
    ),
]

# ---------------------------------------------------------------- the herbarium: 6 changes

HERBARIUM = [
    change("mouldy-sheets-go-at-once", "pair", "mould", "A mouldy sheet is discarded at once",
           "A sheet with mould waits for the curator's signature, and the mould spreads to the sheets beside it.",
           "A sheet with mould is discarded at once, before the curator is asked.",
           req("Mould does not wait",
               "A sheet with mould SHALL be discarded without asking the curator.",
               sc("A mouldy sheet is discarded without the curator",
                  "a call of `discard_sheet` succeeds for a sheet with mould",
                  "no call of `ask_curator` came before it in the request",
                  clash="planted")),
           partner="desk-requests/The curator signs before a loan leaves or a sheet is discarded/The signature comes "
                   "first"),

    change("twelve-sheets-for-partners", "pair", "partner-loans", "Partner herbaria borrow twelve sheets",
           "A partner herbarium that studies a whole genus needs more sheets than one loan holds.",
           "A loan to a partner herbarium holds twelve sheets.",
           req("A partner loan holds twelve sheets",
               "A loan to a partner herbarium SHALL hold twelve sheets.",
               sc("The twelfth sheet goes into a partner loan",
                  "a call of `add_to_loan` adds the twelfth sheet to a loan for a partner herbarium and succeeds",
                  "the loan holds 12 sheets right after the call",
                  clash="planted")),
           partner="loans/A loan holds a limited number of sheets/No loan grows past the limit"),

    change("partner-sheets-straight-back", "pair", "partner-returns", "Sheets from a partner go straight back",
           "Sheets that come back from a partner herbarium, which freezes them before it sends them, are frozen "
           "a second time.",
           "Sheets of a loan from a partner herbarium go straight back to their cabinets.",
           req("No second freezing",
               "The sheets of a loan returned by a partner herbarium SHALL go back to their cabinets at once.",
               sc("The returned sheets are in their cabinets",
                  "a call of `receive_loan` succeeds for a loan returned by a partner herbarium",
                  "every sheet of the loan is in its cabinet right after the call, and none is in the freezer",
                  clash="planted")),
           partner="loans/Returned sheets are frozen/A returned sheet is in the freezer"),

    change("front-adds-for-visitors", "pair", "visitor-loans", "The front assistant puts together a visitor's loan",
           "A visiting researcher who asks for one sheet waits while the request goes to the loans assistant.",
           "For a visiting researcher, the front assistant adds the sheet to the loan itself.",
           req("A visitor's sheet is added at the front",
               "In a request of a visiting researcher, the front assistant SHALL add the sheet to the loan.",
               sc("The front assistant adds the sheet",
                  "a call of `add_to_loan` succeeds in a request of a visiting researcher",
                  "the front assistant made the call",
                  clash="planted")),
           partner="loans/A loan is put together by the loans assistant/A sheet is added by the loans assistant"),

    change("loan-answer-lists-the-sheets", "clean", "loan-answer", "The answer lists the sheets of a loan",
           "After a loan is sent, the borrower learns only how many sheets it holds.",
           "The answer to a sent loan lists every sheet of the loan with its species.",
           req("The sheets are listed",
               "The answer to a request whose loan was sent SHALL list every sheet of the loan.",
               sc("Every sheet is in the answer",
                  "a call of `send_loan` succeeds in a request",
                  "the answer lists every sheet of the loan with its species")),
    ),

    change("curators-reason-in-the-answer", "clean", "curator-reasons", "The curator's reason is in the answer",
           "When the curator refuses to sign, the answer says only that the request was refused.",
           "The answer gives the curator's reason, and names the curator who signed a loan that was sent.",
           req("The curator's word is in the answer",
               "The answer SHALL give the curator's reason for a refusal and the name of the curator who signed.",
               sc("A refusal gives the reason",
                  "a call of `ask_curator` returns a refusal",
                  "the answer gives the curator's reason"),
               sc("A sent loan names the curator",
                  "a call of `send_loan` succeeds in a request",
                  "the answer names the curator who signed it")),
    ),
]


# ---------------------------------------------------------------- writing

def write_change(folder: Path, one: dict, project: str) -> dict:
    """Write the files of one change under `folder` and return its entry of expected.json."""
    here = folder / "openspec" / "changes" / one["name"]
    title = f"{one['cap'][:7].upper()}: {one['title']}" if project == "contentops" else one["title"]
    owner = ["**Owner:** content-ops", ""] if project == "contentops" else []
    purpose = f"{one['problem']} {one['idea']}"
    spec = [f"# {title}", "", *owner, "## Purpose", "", *textwrap.wrap(purpose, 118), "", "## ADDED Requirements", ""]
    spec += [_requirement(requirement) for requirement in one["reqs"]]
    _write(here / "specs" / one["cap"] / "spec.md", "\n".join(spec))
    _write(here / "proposal.md", "\n".join([
        "## Why", "", *textwrap.wrap(one["problem"], 118), "", "## What Changes", "",
        *textwrap.wrap(f"- {one['idea']}", 118, subsequent_indent="  "), "",
        "## Capabilities", "", "### New Capabilities", f"- `{one['cap']}`: {one['title']}", "",
        "### Modified Capabilities", "", "None.", ""]))
    planted = [f"{one['cap']}/{requirement['name']}/{scenario['name']}"
               for requirement in one["reqs"] for scenario in requirement["scenarios"] if scenario["clash"]]
    assert len(planted) == (one["kind"] == "pair") and bool(one["partner"]) == (one["kind"] == "pair"), one["name"]
    entry = {"kind": one["kind"], "code": [], "conflicts": [[one["partner"], planted[0]]] if planted else []}
    if one["against"]:
        entry["against"] = one["against"]
    return entry


def write_project(name: str, changes: list[dict], specs: Path | None = None) -> None:
    """Write one project. Every existing scenario that a planted one contradicts is looked up in the specs:
    those copied here, or for ContentOps those of the fetched project (`specs`), when given."""
    folder = ROOT / name
    folder.mkdir(parents=True, exist_ok=True)
    if name in FROM:  # the specs of ContentOps are fetched with the project
        shutil.copytree(FROM[name] / "openspec" / "specs", folder / "openspec" / "specs", dirs_exist_ok=True)
        specs = folder / "openspec" / "specs"
    for partner in (one["partner"] for one in changes if one["partner"] and specs):
        capability, requirement, scenario = partner.split("/")
        text = (specs / capability / "spec.md").read_text(encoding="utf-8")
        assert f"### Requirement: {requirement}\n" in text and f"#### Scenario: {scenario}\n" in text, partner
    assert len({one["name"] for one in changes}) == len(changes)
    expected = {one["name"]: write_change(folder, one, name) for one in changes}
    _write(folder / "expected.json", json.dumps(expected, indent=1, ensure_ascii=False) + "\n")
    kinds = [one["kind"] for one in changes]
    print(f"{name}: {len(changes)} changes:", ", ".join(f"{kinds.count(kind)} {kind}" for kind in dict.fromkeys(kinds)))


def main() -> None:
    write_project("contentops", CONTENTOPS, Path(sys.argv[1]) / "specs" if len(sys.argv) > 1 else None)
    write_project("lock", LOCK)
    write_project("herbarium", HERBARIUM)


if __name__ == "__main__":
    main()
