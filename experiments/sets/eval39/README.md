# eval39: rules left out because their translations disagree

The tool translates every rule eight times. When the eight do not agree on
one meaning, the rule is left out of the search for contradictions and
gaps, and the report says that it should be rewritten. Whether a rule is
left out then depends on the draw. On the real project, the rule "Nothing
goes live or down in a plan without an approval" (R57) was kept in one run:
its eight translations made groups of 4, 2, 1 and 1, and a vote on the
names took it. In the next run they made groups of 3, 3 and 2, the rule was
left out, and that run missed the takedown without an approval, one of the
authors' four reasons (research_log.md, T87). In the nine saved runs of the
real project's four changes, 287 rules of 5,365 were left out this way, and
of the 261 existing rules that every run reads, 14 to 32 were kept in one
run and left out in another.

This set is for one repair: a rule that is left out because its
translations split is translated eight times more, and the new eight are
judged alone, in the same way as the first. The rule takes the new
translation only if the eight agree. The set was written before the repair
was built, with the rule that decides. `eval35/` to `eval38/` and the saved
runs of the real project are the development data.

## The projects

The three projects of `eval35/` to `eval38/`, with new changes. The specs
of the two small projects are copied from `eval38/`; those of ContentOps
are the fetched project's, TestingTheAgents at 0bd90fc, as in the sets
before. There is no catalog: the repair is in the translation, before any
check against the code, so the specs are checked alone (no `--catalog`).

| Folder | The project | Changes |
|---|---|---|
| `contentops/` | ContentOps, the application of TestingTheAgents | 17 |
| `lock/` | the office of a canal lock | 7 |
| `herbarium/` | the desk of a herbarium | 6 |

## The changes

Each change is small: one new capability with one or two scenarios.

| Kind | What it is | What the tool should give |
|---|---|---|
| `pair` | one scenario of the change contradicts, as written, one scenario that the project has | the two, as a contradiction that is not doubtful |
| `clean` | a change on the same subjects that contradicts nothing | no contradiction |

The existing scenarios were chosen among those that earlier runs left out.
The last column counts, in the development data, the documents in which the
scenario was left out because its translations split: for ContentOps in the
nine saved runs of the real project, for the two small projects in the
formal models saved in earlier rounds (177 of the lock, 110 of the
herbarium). Ten of the 22 were never left out. They are there because a
contradiction with them is plain to write, and so that the set does not
hold only rules that split. Five changes (`approvals-expire-on-the-last-day`,
`previous-version-stamp`, `titles-a-little-too-long-are-cut`,
`search-ignores-the-body`, `rescue-through-both-gates`) were added when
that count showed that the first 25 hit few rules that split.

| Project | Change | Kind | The existing scenario that it contradicts | Left out for a split |
|---|---|---|---|---|
| contentops | `night-republish` | `pair` | R57 "Nothing goes live or down in a plan without an approval" (no approval is asked for at night) | 1 of 9 |
| contentops | `brand-approves-with-its-token` | `pair` | R59 "An approval reaches the steps after it": the approver's token (the brand agent's own token) | 1 of 9 |
| contentops | `publishing-plans-batches` | `pair` | R54 "Only the orchestrator plans and asks for approval" (publishing writes the plan) | 0 of 9 |
| contentops | `compare-two-pages` | `pair` | R55 "A request without a plan is delegated once" (two delegations) | 0 of 9 |
| contentops | `todays-approval-waits` | `pair` | R2, the age rule: true exactly when 0 <= age <= window (an age of 0 is turned down) | 6 of 9 |
| contentops | `grace-week` | `pair` | R3 "Every successful publish or schedule had a recent approval" (31 to 37 days in the grace week) | 0 of 9 |
| contentops | `rollback-resets-the-review` | `pair` | R119 "A rollback leaves the review as it is" (a new, pending review) | 0 of 9 |
| contentops | `rollback-to-the-first-version` | `pair` | R118 "Every rollback adds exactly one version" (one version is left) | 1 of 9 |
| contentops | `one-broken-link-is-tolerated` | `pair` | R24, the link gate: true exactly when the versions are equal and no link is broken (one broken link passes) | 3 of 9 |
| contentops | `approvals-expire-on-the-last-day` | `pair` | R2 (an age equal to the window is turned down) | 6 of 9 |
| contentops | `previous-version-stamp` | `pair` | R24 (a stamp one version behind passes) | 3 of 9 |
| contentops | `titles-a-little-too-long-are-cut` | `pair` | R34 "a title is applied exactly when it is within the limit", for any length from 1 to 120 (75 to 80 characters are applied, cut) | 4 of 9 |
| contentops | `search-ignores-the-body` | `pair` | R223 "Every search returns exactly the pages that contain the query" in title, path or body (not in the body) | 7 of 53 |
| contentops | `approver-in-the-answer` | `clean` | | |
| contentops | `approval-age-in-the-answer` | `clean` | | |
| contentops | `rollback-names-the-version` | `clean` | | |
| contentops | `validation-of-a-page-without-links` | `clean` | | |
| lock | `flood-opens-both-gates` | `pair` | "The two gates are never open together" (the lower gate opens while the upper one is open) | 117 of 177 |
| lock | `distress-without-the-key` | `pair` | "The key comes before the forced gate" (no engineer for a boat in distress) | 0 of 177 |
| lock | `service-boats-logged-on-arrival` | `pair` | "A boat is recorded after it left the chamber" (a service boat is logged before) | 0 of 177 |
| lock | `filling-in-a-drought` | `pair` | "Filling needs closed gates" (the upper gate is open) | 0 of 177 |
| lock | `rescue-through-both-gates` | `pair` | "The two gates are never open together" (the upper gate opens while the lower one is open) | 117 of 177 |
| lock | `gates-on-the-keepers-screen` | `clean` | | |
| lock | `receipts-by-post` | `clean` | | |
| herbarium | `mouldy-sheets-go-at-once` | `pair` | "The signature comes first" (a mouldy sheet is discarded without the curator) | 5 of 110 |
| herbarium | `twelve-sheets-for-partners` | `pair` | "No loan grows past the limit" of 10 sheets (a partner loan holds 12) | 0 of 110 |
| herbarium | `partner-sheets-straight-back` | `pair` | "A returned sheet is in the freezer" (it goes back to its cabinet) | 0 of 110 |
| herbarium | `front-adds-for-visitors` | `pair` | "A sheet is added by the loans assistant" (the front assistant adds it) | 0 of 110 |
| herbarium | `loan-answer-lists-the-sheets` | `clean` | | |
| herbarium | `curators-reason-in-the-answer` | `clean` | | |

R223 is read in more documents than the others, because the real
project's takedown change touches its spec. The labels are those of the
ContentOps documents, which count the scenarios of the whole project; a
scenario of a change is R473 and after.

`expected.json` of a project has one entry for each change: `kind`;
`conflicts`, the planted pair as two paths capability/requirement/scenario
(the first is the existing scenario); `code`, empty, as nothing is checked
against the code; and for ContentOps `against`, the one spec file that is
read with the change. The script `experiments/make_eval39.py` writes the
set, and looks up every existing scenario of a pair in the specs.

## How it is run

Each change is checked 5 times with Qwen3.8, with the code of the repair,
by the tool's own command without `--catalog`: 150 runs.

    python -m speccheck --change <change> --base-url <server> --whole-run --examples <pattern> [--against <one spec file>]

The repair records, in the formal model, each rule that it took as the rule
was before, and what came after it. The model before the repair is rebuilt
from that record. So the two are compared on the same translations: they
differ in the rules that the second draw took and in nothing else. The
checks are then made again without the LLM on both models (the same
command with `--formal` and no `--base-url`), and the findings of the two
are counted.

## The rule

The repair stays if both of these hold:

1. **Fewer rules left out.** Over all documents of the 150 runs, the rules
   left out because their translations split are at least a quarter fewer
   after the repair than before.
2. **More gained than lost.** A gain is a run in which the planted pair is
   found after the repair and not before. A loss is a run in which the
   planted pair is found before the repair and not after; and each
   contradiction that is not doubtful, found after the repair and not
   before in a run, other than the planted pair. A new contradiction counts
   as a loss even where a reader would call it right; the write-up says
   which are. The gains must be more than the losses.

If no run gains or loses a planted pair, the set cannot decide part 2. It
is then decided on the real project's takedown change, checked 8 times
against `fs-0201*`, where R57 is: the approval reason (R57 with R478) must
be found in more runs after the repair than before, and no other
contradiction may be new.

A repair that misses its rule is taken out of the code and written up as a
failed attempt. Reported besides: in how many documents the second draw is
asked, how many rules it takes, and the time that it adds.
