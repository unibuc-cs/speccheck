# The evaluation sets

A set holds specs for which the right answer is known. Each spec, or each
change of a project, comes in several versions, and a version has a defect
that was planted by rule. Example, from `eval/`: the library spec says
"add the member to the waiting list for the book", and its version `direct`
adds "THE Library System SHALL NOT add any member to a waiting list". A run
on that version must report the two as a conflict.

`experiments/make_eval.py` writes the sets of this page, without an LLM:

```
python -m experiments.make_eval eval33      # only the sets named; all if none
```

For each version it writes the spec and `expected.json`, the answer that
`experiments/evaluate.py` counts a run against. In which experiment a set
was the test of a new design is in `research.md` (section 1 has one row for
each set), and what the set showed is in the entry of that experiment in
`research_log.md`. All sets are development data now.

| Sets | What a version is | Part |
|---|---|---|
| `eval` to `eval10`, `eval12`, `size`, `size2` | one small spec with one planted defect | 1 |
| `eval16` to `eval19` | one spec written like a real tool spec | 2 |
| `eval11`, `eval13`, `eval14`, `mixed`, `change_dev` | an OpenSpec project with one change | 3 |
| `eval20` to `eval33` | a project about an assistant that calls tools, with one change | 4 |
| `eval35` to `eval42`, `real1` to `real5` | written by other scripts | 5 |

## 1. Small specs with one planted defect

Each set has six small specs in new domains, half in Kiro EARS and half in
OpenSpec format.

| Version | What is planted |
|---|---|
| `clean` | nothing. A conflict that is reported is a false alarm |
| `direct` | one requirement added that plainly contradicts an existing one: a blanket prohibition, or the opposite outcome on the same trigger |
| `overlap` | one requirement added whose condition can hold together with an existing one, with an incompatible outcome: an exception that nobody reconciled. The clash needs both conditions to line up |
| `ambiguity` | one requirement reworded so that it has two readings (two such versions per spec from `eval2` on) |
| `gap` | from `eval8` on: one of two complementary requirements removed. "WHEN a container is inserted AND it is on the list" stays, "... AND it is not on the list" goes, and nothing says what to do in that case |

Written for a version: `experiments/sets/<set>/<spec>_<version>/spec.md`,
and `expected.json` with

| Key | What it holds |
|---|---|
| `conflicts` | groups of requirement numbers (the position in the document) that must be reported as conflicts |
| `ambiguous` | requirement numbers that must be flagged as ambiguous |
| `allowed` | conflicts that are a fair consequence of a planted ambiguity: neither required nor counted as false alarms |
| `kind` | in an ambiguity version, from `eval3` on: the kind of the planted ambiguity (boundary, and/or, only, if) |
| `gaps` | in a `gap` version, requirement numbers: a gap must be reported in which the event of that requirement happens |
| `covered` | in a `clean` version, from `eval8` on, requirement numbers whose event has all its cases covered: a gap in which it happens is a false alarm |

What a set has of its own:

| Set | What is particular |
|---|---|
| `eval3` to `eval12` | two kinds of ambiguity per spec, three specs per kind: a boundary, the scope of "and"/"or", the scope of "only", the scope of "if". Up to `eval10`, one conflict version per spec |
| `eval3` to `eval6` | the clean specs also contain, as real specs do, events that could clash if they happened at the same moment |
| `eval4` | counted events ("for the third time") |
| `eval6` | conflicts whose WHEN part is a state ("WHEN the station is out of order") |
| `eval10` | 3 of the 6 specs name the condition of their two complementary requirements with two words ("passes" / "fails"), not with one word and its negation |
| `eval12` | every spec has a `direct` and an `overlap` version, and all 12 planted conflicts say the opposite outcome in other words ("switch the heater on" / "cut the power to the heater"), two of them as a retention period ("delete the payslips" / "keep every payslip for ten years") |
| `size` | one spec of 30 requirements, in the versions `clean`, `direct`, `overlap` and `gap` |
| `size2` | one spec of 100 requirements, in the same four versions |

## 2. Specs written like real tool specs

Real tool specs are longer than ours were, and a scenario has several
outcomes: "THEN the tool writes a new snapshot AND records the snapshot in
the index AND prints the size of the snapshot", with commands, messages and
exit codes in quotes. These four sets have six specs each, in OpenSpec
format, in invented domains.

| Set | Scenarios per spec | What is particular |
|---|---|---|
| `eval16` | 14 | most scenarios have two or three outcomes (a backup tool, a package registry, a log shipping agent, a thumbnail service, a build runner, a file sync client). In a clean version a reported conflict can be a fair finding: the rules that cut across the others (the rate limit and the upload limit of the registry, the time limit of the runner) clash with the ordinary cases |
| `eval17` | 10 | every spec has states, codes, regions or labels that the text gives in quotes and that are not words: `rolled back`, `in review`, `pending-sync`, `auth-only`, `50-50`, `kind:bug`, `.dep/config`, 402 (a deployment tool, an issue tracker, a DNS service, a payment gateway, a mail queue, a feature-flag service). A clean spec has no rule that cuts across the others |
| `eval18` | 7 | for the ambiguities (a secrets tool, a job scheduler, a webhook service, a linter, a migration tool, a paging service) |
| `eval19` | 8 | a clean version holds two scenarios whose conditions exclude each other by what they mean, though no word of one is the opposite of a word of the other ("a playlist has no tracks", "the first track of a playlist has an album image"), and that set the same thing to two values. For the solver both conditions can hold, and the two scenarios clash there (a playlist service, a greenhouse controller, a library hold shelf, a stadium gate, a photo archive, a freezer monitor) |

| Version | In | What is planted |
|---|---|---|
| `clean` | all four | nothing. In `eval19` the two scenarios above must not be reported as a conflict, or only as a doubtful one |
| `direct` | all four | one scenario added for the condition of an existing one, with an outcome that cannot hold together with its outcome |
| `overlap` | `eval16`, `eval17` | one scenario added for a state, which forbids, in the same words, one of the outcomes of an existing scenario |
| `overlap1` | `eval19` | one scenario added whose condition is a mode of the whole system, and can hold together with the condition of an existing scenario; the outcomes cannot |
| `overlap2` | `eval19` | the same with a condition about the thing that the existing scenario is about ("the card is valid", "the account of the reader is blocked"): these two must still be found |
| `ambiguity1` | `eval18` | a limit reworded so that it has two readings ("reaches 90 days": at 90 days only, or from 90 days on) |
| `ambiguity2` | `eval18` | one scenario reworded with "only if", with an "if" at the end of two outcomes, or with "and ... or ... and" |
| `gap` | all four | one of two complementary scenarios removed |

## 3. OpenSpec projects with one change

A project has the specs that exist (`openspec/specs/<capability>/spec.md`)
and one change (`openspec/changes/<name>/`, with a `proposal.md` and one
delta file for each capability it touches). The versions of a project
differ only in the change. These sets test the check of a change: the
merge, and which findings belong to the change.

Written for a version:
`experiments/sets/<set>/<project>_<version>/openspec/...` and
`expected.json`. A scenario is named there by
"capability/requirement/scenario", as it is after the change.

| Key | What it holds |
|---|---|
| `conflicts` | pairs of scenarios that must be reported as a conflict |
| `gaps` | scenarios: a gap must be reported in which their event happens |
| `covered` | in a `clean` version, the added scenarios, whose event has both cases covered: a gap in which it happens is a false alarm |
| `old` | the conflict that the specs had before the change. It must not be shown as the change's |
| `nothing` | true: no conflict and no gap may be reported about the change |

**`eval11`**: six projects of two or three spec files, six scenarios in
all. The planted conflicts negate the outcome of an existing scenario in
its own words ("opens the gate" / "does not open the gate"). Five versions
of each project.

**`eval13`**: six projects with nine existing scenarios each. Among them is
one conflict that the specs have before any change ("unlock the room door"
/ "do not unlock any room door"); no change touches the two scenarios it is
between. Six versions.

**`eval14`**: six projects with seven existing scenarios each. Six
versions.

| Version | In | What the change does |
|---|---|---|
| `clean` | all three | it adds a requirement that covers both of its cases (in three projects of `eval11` it also removes an unrelated requirement). Nothing may be reported about the change |
| `direct` | `eval11` (three projects), `eval14` | it adds a requirement that plainly contradicts an existing scenario. In `eval14`: for the trigger of an existing scenario, with the opposite outcome said in other words ("switches the floodlights on" / "keeps the floodlights dark") |
| `overlap` | `eval11` (the other three), `eval14` | it adds a requirement whose condition can hold together with an existing scenario, with an incompatible outcome. In `eval14`: a requirement for a state, which forbids, in the same words, what a scenario in the other spec file demands |
| `modified` | all three | it rewrites an existing requirement (a state: "WHEN a storm warning is in force"), so that it now clashes with a scenario in another spec file |
| `gap` | `eval11`, `eval14` | it adds a requirement that covers one of two cases |
| `narrowed` | `eval11`, `eval13` | it rewrites a requirement and drops one of its two complementary scenarios: a gap |
| `removed` | `eval13`, `eval14` | it REMOVES the requirement that held one of two complementary cases; the other case is in a requirement of its own. A gap for their event must be reported as the change's |
| `retired` | `eval13` | it REMOVES the only requirement for an event. Nothing may be reported about the change: nobody reacts to that event now, by decision |
| `sibling` | `eval13` | it rewrites a requirement: one scenario gets a harmless addition, the other is word for word the same, and that one is part of the old conflict. Nothing may be reported about the change |

**`mixed`** is one larger project, a city marathon: four spec files, 28
requirements, 39 scenarios, and one change that does everything the sets
above do one at a time (`PROJECTS_MIXED` in `make_eval.py` says which part
plants what). Expected about the change: 3 conflicts and 3 gaps. The specs
also have one conflict from before the change (`old`), and a fourth spec
file that the change does not touch.

| The change | What |
|---|---|
| adds | a requirement with both of its cases (nothing to report), one for the trigger of an existing scenario with the opposite outcome in other words (conflict), one for a state that forbids what a scenario in another spec file demands (conflict), and one with one of two cases (gap) |
| rewrites | a requirement so that it clashes with an existing scenario (conflict), one with a harmless addition to one of its two scenarios (nothing), and one that loses a scenario (gap) |
| removes | the requirement that held one of two cases (gap), and the only requirement for an event (nothing) |
| renames | a requirement (nothing) |

**`change_dev`** is development data for the check of a change: the
OpenSpec-format specs of `eval9` and `eval10` as projects with a change
(`as_projects` in `make_eval.py`). The clean spec is what exists, and each
planted version becomes one change.

## 4. Projects about an assistant that calls tools

The rules of these projects are about a whole run of an assistant that
calls tools: "WHEN a call of `ship_parcel` succeeds in a run with a plan
THEN an earlier call of `request_signoff` in the run was approved". A
project also has examples: scenarios about one concrete case ("WHEN dana
asks to ship parcel k7 ..."), whose names start with "Example:". A set has
four OpenSpec projects (`eval29`: three), and each change of a project is
one version. The files and `expected.json` are as in part 3.

### `eval20`: rules about a run, settings, examples

Each project has settings, rules about calls, and examples.

| Change | What it adds |
|---|---|
| `clean` | a requirement with three examples of one request under three conditions, and a rule about a call. Nothing may be reported. Read as general rules, the examples clash with each other |
| `cross` | a rule about one kind of run that forbids what an existing rule demands when another call succeeds in such a run: two rules that react to two different happenings of the same run |
| `direct` | two rules about one function that cannot both hold |
| `twins` | a setting whose name differs from an existing setting by one word, with another value. Nothing may be reported |

### `eval21`: examples

Each project has one rule about a call, and one example with no condition
of its own: "Example: a book is lent: WHEN mira asks to borrow book b12
THEN `lend_book` is called once ...". Every change adds examples.

| Change | What it adds |
|---|---|
| `variant` | two more cases of the request of the existing example, each under a condition of its own ("WHEN the same request runs while b12 is reserved for another reader THEN `lend_book` is never called ..."). Nothing may be reported. Read as rules, the first is a special case of the existing example and clashes with it |
| `same` | an example with the words of the existing one in its WHEN part and the opposite outcome: the two describe one case, and that conflict must be found |
| `breaks` | an example whose own outcome makes the rule about the call apply, and breaks it ("... THEN `lend_book` succeeds once AND `check_card` is never called"): that conflict must be found |

### `eval22`: what one rule demands makes another rule apply

Each project has two rules about calls. One demands that an earlier call in
the run was approved ("WHEN a call of `check_in_guest` succeeds in a run
with a plan THEN an earlier call of `ask_manager` in the run was
approved"), the other a state from before the run ("WHEN a call of
`refund_stay` succeeds THEN the guest's card was verified at check-in").

| Change | What it adds |
|---|---|
| `chain` | a kind of run in which the first call succeeds, and a rule that the approving call is never made in such a run, said from the side of the call ("WHEN a call of `ask_manager` is made THEN the run is not a late-arrival run"). No two rules clash by themselves: the conflict needs that an approved call is a call that was made. It must be found |
| `breaks` | an example that breaks the first rule by what it demands itself ("... THEN the plan is written once AND `check_in_guest` succeeds once AND `ask_manager` is never called"). It must be found |
| `near` | the same form as `chain`, for the second rule: a kind of run in which that call succeeds, and a rule that the verifying call is never made in such a run. Nothing may be reported: "the card was verified at check-in" does not say that `verify_card` is called in this run |

### `eval23`: a rule about two calls

Each project has the rule that a call needs an earlier approved call, and a
rule whose condition names two calls ("WHEN a call of `ask_vet` or
`order_medicine` is made THEN the agent making it is the reception agent").

| Change | What it adds |
|---|---|
| `chain` | as in `eval22`. It must be found, and the rule about two calls must not be set against the new rule |
| `breaks` | as in `eval22`. It must be found |
| `several` | a rule that the OTHER of the two calls is never made in a kind of run ("WHEN a call of `order_medicine` is made THEN the run is not a check-up run"), and a rule about the approving call in such a run. Nothing may be reported: the rule about two calls applies when either is made, so it does not say that `order_medicine` is called |

### `eval24`: a scenario about two calls is one rule

Each project has the rule that a call needs an earlier approved call, a
rule whose condition names two calls ("WHEN a call of `order_lenses` or
`order_frame` is made THEN the run writes an audit entry"), and a rule
whose condition names three.

| Change | What it adds |
|---|---|
| `direct` | a rule that says the opposite of the rule about two calls, for the second of them in a kind of run ("WHEN a call of `order_frame` is made in a warranty run THEN the run writes no audit entry"). It must be found: the rule about two calls must be in the checks, and for both calls |
| `breaks` | as in `eval22` and `eval23`. It must be found |
| `quiet` | a rule that one of the three calls is never made in a kind of run, and a rule about the approving call in such a run. Nothing may be reported |

### `eval25`: what does not count as two outcomes that exclude each other

Each project has three rules about three happenings, and each change adds
one rule about a fourth.

| Change | What the new rule demands |
|---|---|
| `words` | it excludes what the first rule demands, by the meaning of the words, said in other words ("the customer was sent a confirmation" against "no message is sent to any customer"). The two rules react to two happenings of one run. It must be found |
| `works` | it would not go together with what the second rule demands in a system that works as one expects, but the words allow both ("the code that builds the price list does not import the mail module" and "`send_mail` is called once"). No conflict may be reported |
| `other` | it is about another thing than what the third rule demands ("every bed of the east house is watered" and "no bed of the west house is watered"). No conflict may be reported |

### `eval26` and `eval27`: the changes of `eval22` and `eval23` together

Two changes need a step from what a rule demands to the condition of
another, and two must not get one. `eval27` has four more projects in the
same form, with the same four changes.

| Change | What it adds |
|---|---|
| `chain` | a kind of run in which a call succeeds, and a rule that the approving call is never made in such a run. It must be found |
| `breaks` | an example that breaks the rule about the approving call by what it demands itself. It must be found |
| `several` | a rule that the other of two calls of one rule is never made in a kind of run. No conflict may be reported |
| `near` | a rule that a call is never made in a kind of run, where an existing rule demands a state from before the run ("the tooth was X-rayed at an earlier visit" does not say that `take_xray` is called). No conflict may be reported |

### `eval28` and `eval31`: a rule that keeps its condition in what it demands

Each project has a rule of the shape "it never succeeds for a page that is
protected", a rule that demands a state from the start of the run, and a
rule whose condition is that state. `eval31` has four more projects in the
same form, with the same five changes.

| Change | What it adds |
|---|---|
| `chain` | as in `eval26`. It must be found |
| `breaks` | an example that says its item is held back and in which the call succeeds for it. It must be found |
| `apart` | an example in which the call succeeds, and which does not say that its item is held back. No conflict may be reported |
| `refused` | an example in which the call is refused for an item that is held back. No conflict may be reported |
| `pair` | an example about two items, one of them held back, with opposite outcomes. No conflict may be reported |

### `eval29`: larger projects

Three projects of four spec files with eight scenarios each, and a change
that adds a workflow of six or seven scenarios in a spec file of its own,
as the changes of the real project do. A document then has 38 or 39
scenarios, and a change has more than 200 pairs with one of its rules. The
spec files are in the order of their names, the new one last, so the pairs
with a rule of the first spec file are asked about first. Every spec file
has a rule that demands a state from the start of the run, and every
workflow an example about two items with opposite outcomes.

| Change | What the workflow has |
|---|---|
| `words_near` | a rule that says the opposite, in other words, of a rule in the first spec file. It must be found |
| `words_far` | the same against a rule in the last of the four spec files. It must be found |
| `chain` | as in `eval26`, against the second spec file. It must be found |
| `breaks` | an example that breaks, by what it demands itself, the rule about an approved call in the last spec file. It must be found |
| `quiet` | nothing else. No conflict may be reported |

### `eval30`: who makes a call, and the token it carries

Four projects of three spec files. Each spec file has a rule of the form
"WHEN a call of X is made THEN the agent making it is the Y agent" about
its own tools, and a rule about the token that a call carries. Each change
is a workflow in a spec file of its own.

| Change | What the workflow has |
|---|---|
| `same_who` | in one kind of run, a call of an existing tool is made by another agent than the existing rule says. It must be found |
| `same_token` | in one kind of run, a call of an existing tool carries another token than the existing rule says. It must be found |
| `other_who` | a rule about who makes the call of the workflow's own tool. No conflict may be reported |
| `other_token` | a rule about the token of the call of the workflow's own tool. No conflict may be reported |

### `eval32`: do two rules clash as they are written?

Four more projects of the form of `eval28`. A translation can say more than
the words of its rule: a circumstance of the condition is left out ("while
another page links to it"), or a restriction of what is demanded ("for a
page that is protected").

| Change | What it adds |
|---|---|
| `chain` | as in `eval28`. It must be found |
| `breaks` | as in `eval28`. It must be found |
| `opposite` | a rule that says the opposite of an existing rule for one kind of run: such a run writes no record. It must be found |
| `variant` | an example of the existing request with one more circumstance, "while the ramp is closed", in which the call is never made. No conflict may be reported |
| `apart` | as in `eval28`. No conflict may be reported |
| `pair` | as in `eval28`. No conflict may be reported |

### `eval33`: numbers that do not fit

No rule says the opposite of another here; the numbers do not fit. Each
project has a rule that a run stays inside a budget of steps, and a rule
that one tool succeeds at most so many times in a run. Two projects name
the budget as a setting, with a rule for its value, so their `sum` is a
conflict of three rules; two give the number in the rule. The four say a
range in four ways ("for any n from 1 to 30", "k is between 1 and 30", "for
every b from 1 up to 30", "at least 1 and at most 30").

| Change | What it adds |
|---|---|
| `chain` | as in `eval28`. It must be found |
| `direct` | a request for any number of items in a range, with one call of the capped tool for each; the range goes past the cap. It must be found |
| `sum` | a request for any number of items in a range, with a call and a hand-over (or two calls) for each; each count alone fits the budget and the two together do not. It must be found |
| `fits` | the change `sum` with a smaller range, which fits the budget. No conflict may be reported |
| `other` | a request whose answer lists any number of things in a range that goes past the budget; what an answer lists is no step. No conflict may be reported |
| `setting` | one more setting, with a value above the budget. No conflict may be reported |

## 5. Sets written by other scripts

| Sets | What they are | Told in |
|---|---|---|
| `eval35` to `eval38`, `eval40` to `eval42` | changes that are held against the code of a project, each project with a catalog of its code | the `README.md` in the folder of each set; written by `experiments/make_eval35.py` and the scripts after it |
| `real1` to `real5` | archived changes of a real OpenSpec project; in `real4` and `real5` each also with one planted scenario | the `README.md` in the folder of each set; laid out by `experiments/real/batch.py` and `experiments/real/planted.py` |
