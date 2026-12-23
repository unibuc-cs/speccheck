# The evaluation sets

A set holds specs whose right answer we know. Each spec, or each change of
a project, comes in several versions, and we planted a defect in each
version by a fixed rule. For example, in `eval/` the library spec says
"add the member to the waiting list for the book", and its `direct` version
adds "THE Library System SHALL NOT add any member to a waiting list". A run
on that version must report the two as a conflict.

`experiments/make_eval.py` writes the sets of sections 1 to 4, without an
LLM:

```
python -m experiments.make_eval eval33      # only the sets named; all if none
```

For each version it writes the spec and `expected.json`, the answer that
`experiments/evaluate.py` scores a run against. Section 1 of `research.md`
names, for each set, the experiment in which it tested a new design. The
entry of that experiment in `research_log.md` says what the set showed.
All sets are development data now.

| Sets | What a version is | Section |
|---|---|---|
| `eval` to `eval10`, `eval12`, `size`, `size2` | one small spec with one planted defect | 1 |
| `eval16` to `eval19` | one spec written like a real tool spec | 2 |
| `eval11`, `eval13`, `eval14`, `mixed`, `change_dev` | an OpenSpec project with one change | 3 |
| `eval20` to `eval33` | a project about an assistant that calls tools, with one change | 4 |
| `eval35` to `eval38`, `eval40` to `eval42` | a change held against the code of its project | 5 |
| `eval43`, `order_dev`, `eval44` | a project about an assistant that calls tools, with one change about the order of two calls | 5 |
| `eval45` | an OpenSpec project whose change gives examples of values ("a file like `setup.exe`", "a payment such as a card payment") | 5 |
| `real1` to `real5` | an archived change of a real OpenSpec project | 5 |

## 1. Small specs with one planted defect

Each set has six small specs in new domains, half in Kiro EARS and half in
OpenSpec format.

| Version | What is planted |
|---|---|
| `clean` | nothing. Any conflict the run reports is a false alarm |
| `direct` | one added requirement that plainly contradicts an existing one: a blanket ban, or the opposite outcome on the same trigger |
| `overlap` | one added requirement whose condition can hold together with an existing one's, and whose outcome can't: an exception that nobody reconciled |
| `ambiguity` | one requirement reworded so that it has two readings. From `eval2` on, each spec has two such versions |
| `gap` | from `eval8` on: one of two complementary requirements removed. "WHEN a customer inserts a container AND the barcode of the container is on the deposit list" stays, "... is not on the deposit list" goes, and nothing says what to do then |

Each version gets `experiments/sets/<set>/<spec>_<version>/spec.md` and an
`expected.json` with these keys:

| Key | What it holds |
|---|---|
| `conflicts` | groups of requirement numbers (positions in the document) that must be reported as conflicts |
| `ambiguous` | requirement numbers that must be flagged as ambiguous |
| `allowed` | conflicts that follow fairly from a planted ambiguity. They're neither required nor counted as false alarms |
| `kind` | in an ambiguity version, from `eval3` on: which kind of ambiguity was planted (boundary, and/or, only, if) |
| `gaps` | in a `gap` version, requirement numbers. The run must report a gap in which that requirement's event happens |
| `covered` | in a `clean` version, from `eval8` on: requirement numbers whose event has all its cases covered. A gap in which that event happens is a false alarm |

What's particular to each set:

| Set | What is particular |
|---|---|
| `eval3` to `eval10`, `eval12` | two kinds of ambiguity per spec, and three specs for each kind: a boundary, the scope of "and"/"or", the scope of "only", the scope of "if". Up to `eval10`, each spec has one conflict version |
| `eval3` to `eval6` | like real specs, the clean specs also have events that could clash if they happened at the same moment |
| `eval4` | counted events ("for the third time") |
| `eval6` | conflicts whose WHEN part is a state ("WHEN the station is out of order") |
| `eval10` | in 3 of the 6 specs, the two complementary requirements name their condition with two words ("passes" / "fails"), not with one word and its negation |
| `eval12` | every spec has a `direct` and an `overlap` version. All 12 planted conflicts give the opposite outcome in different words ("switch the heater on" / "cut the power to the heater"), and two of them do it with a retention period ("deletes the employee's payslips" / "keep every payslip for ten years") |
| `size` | one spec of 30 requirements, in the versions `clean`, `direct`, `overlap` and `gap` |
| `size2` | one spec of 100 requirements, in the same four versions |

## 2. Specs written like real tool specs

Real tool specs are longer than ours were, and their scenarios have
several outcomes: "THEN the tool writes a new snapshot AND records the
snapshot in the index AND prints the size of the snapshot", with commands,
messages and exit codes in quotes. Each of these four sets has six specs in
OpenSpec format, in invented domains. The folder names say which.

| Set | Scenarios per spec | What is particular |
|---|---|---|
| `eval16` | 14 | most scenarios have two or three outcomes. In a clean version a reported conflict can be a fair finding, because the rules that cut across the others clash with the ordinary cases: the package registry's rate limit and upload limit, and the build runner's time limit |
| `eval17` | 10 | every spec has states, codes, regions or labels that the text quotes and that aren't words: `rolled back`, `in review`, `pending-sync`, `auth-only`, `50-50`, `kind:bug`, `.dep/config`, 402. A clean spec has no rule that cuts across the others |
| `eval18` | 7 | the set with the two ambiguity versions |
| `eval19` | 8 | two scenarios that can't apply together (see below) |

In `eval19` every spec has two scenarios that set one thing to two values.
"WHEN a playlist has no tracks", the cover is `blank`, and "WHEN the first
track of a playlist has an album image", it's `album`. By their meaning the
two conditions can't hold together, but no word of one is the opposite of a
word of the other. So for the solver both can hold, and the two scenarios
clash.

| Version | In | What is planted |
|---|---|---|
| `clean` | all four | nothing. In `eval19` the two scenarios above must not be reported as a conflict, except as a doubtful one |
| `direct` | all four | one added scenario with an existing one's condition and an outcome that can't hold together with its outcome |
| `overlap` | `eval16`, `eval17` | one added scenario for a state, which forbids one of an existing scenario's outcomes in the same words |
| `overlap1` | `eval19` | one added scenario whose condition, a mode of the whole system, can hold together with an existing scenario's condition. The outcomes can't |
| `overlap2` | `eval19` | the same, with a condition about the thing the existing scenario is about ("the card is valid", "the account of the reader is blocked"). In both `overlap` versions the two conditions can hold together, and the conflict must be found |
| `ambiguity1` | `eval18` | a limit reworded so that it has two readings ("reaches 90 days": at 90 days only, or from 90 days on) |
| `ambiguity2` | `eval18` | one scenario reworded with "only if", with an "if" at the end of two outcomes, or with "and ... or ... and" |
| `gap` | all four | one of two complementary scenarios removed |

## 3. OpenSpec projects with one change

A project has the specs that exist (`openspec/specs/<capability>/spec.md`)
and one change. The change is a folder, `openspec/changes/<name>/`, with a
`proposal.md` and one delta file for each capability it touches. The
versions of a project differ only in the change. These sets test the check
of a change: the merge, and which findings belong to the change.

Each version gets `experiments/sets/<set>/<project>_<version>/openspec/...`
and `expected.json`. In that file a scenario is named
"capability/requirement/scenario", as it reads after the change.

| Key | What it holds |
|---|---|
| `conflicts` | pairs of scenarios that must be reported as a conflict |
| `gaps` | scenarios. The run must report a gap in which their event happens |
| `covered` | in a `clean` version: the added scenarios, whose event has both cases covered. A gap in which that event happens is a false alarm |
| `old` | the conflict that the specs had before the change. It must not be shown as the change's |
| `nothing` | true when no conflict and no gap may be reported about the change |

**`eval11`**: six projects, each with two or three spec files and six
scenarios. The planted conflicts negate the outcome of an existing scenario
in its own words ("opens the gate" / "does not open the gate"). Each
project has five versions.

**`eval13`**: six projects with nine existing scenarios each. Before any
change, each project's specs have one conflict ("the system unlocks the
room door" / "the system does not unlock any room door"). No change
touches the two scenarios of that conflict. Six versions.

**`eval14`**: six projects with seven existing scenarios each. Six
versions.

| Version | In | What the change does |
|---|---|---|
| `clean` | all three | adds a requirement that covers both of its cases. In three projects of `eval11` it also removes an unrelated requirement. Nothing may be reported about the change |
| `direct` | `eval11` (three projects), `eval14` | adds a requirement that plainly contradicts an existing scenario. In `eval14` the new requirement has the trigger of an existing scenario and the opposite outcome in different words ("switches the floodlights on" / "keeps the floodlights dark") |
| `overlap` | `eval11` (the other three), `eval14` | adds a requirement whose condition can hold together with an existing scenario's, and whose outcome clashes with it. In `eval14` it's a requirement for a state, which forbids, in the same words, what a scenario in the other spec file demands |
| `modified` | all three | rewrites an existing requirement (a state: "WHEN a storm warning is in force") so that it now clashes with a scenario in another spec file |
| `gap` | `eval11`, `eval14` | adds a requirement that covers one of two cases |
| `narrowed` | `eval11`, `eval13` | rewrites a requirement and drops one of its two complementary scenarios, which leaves a gap |
| `removed` | `eval13`, `eval14` | REMOVES the requirement that held one of two complementary cases. The other case has a requirement of its own. The gap for their event must be reported as the change's |
| `retired` | `eval13` | REMOVES the only requirement for an event. Nothing may be reported about the change: nobody reacts to that event any more, on purpose |
| `sibling` | `eval13` | rewrites a requirement. One scenario gets a harmless addition. The other stays word for word the same, and it's part of the old conflict. Nothing may be reported about the change |

**`mixed`** is one larger project, a city marathon: four spec files, 28
requirements and 39 scenarios. Its one change does everything that the
sets above do one at a time (`PROJECTS_MIXED` in `make_eval.py` says which
part of the change plants what). We expect 3 conflicts and 3 gaps about the
change. The specs also have one conflict from before the change (`old`),
and the change leaves one of the four spec files alone.

| The change | What |
|---|---|
| adds | a requirement with both of its cases (nothing to report), one for the trigger of an existing scenario with the opposite outcome in different words (conflict), one for a state that forbids what a scenario in another spec file demands (conflict), and one with one of two cases (gap) |
| rewrites | a requirement so that it clashes with an existing scenario (conflict), one with a harmless addition to one of its two scenarios (nothing), and one that loses a scenario (gap) |
| removes | the requirement that held one of two cases (gap), and the only requirement for an event (nothing) |
| renames | a requirement (nothing) |

**`change_dev`** is development data for the check of a change. It turns
the OpenSpec-format specs of `eval9` and `eval10` into projects with a
change (`as_projects` in `make_eval.py`): the clean spec is what exists,
and each planted version becomes one change.

## 4. Projects about an assistant that calls tools

Here the rules are about a whole run of an assistant that calls tools:
"WHEN a call of `ship_parcel` succeeds in a run with a plan THEN an earlier
call of `request_signoff` in the run was approved". A project also has
examples, scenarios about one concrete case ("WHEN dana asks to ship parcel
k7 ..."), whose names start with "Example:". A set has four OpenSpec
projects (`eval29` has three), and each change of a project is one version.
The files and `expected.json` are as in section 3.

### `eval20`: rules about a run, settings, examples

| Change | What it adds |
|---|---|
| `clean` | a requirement with three examples of one request under three conditions, and a rule about a call. Nothing may be reported. Read as general rules, the examples clash with each other |
| `cross` | a rule about one kind of run that forbids what an existing rule demands when another call succeeds in such a run. The two rules react to two different happenings of the same run |
| `direct` | two rules about one function that can't both hold |
| `twins` | a setting whose name differs from an existing setting's by one word, with another value. Nothing may be reported |

### `eval21`: examples

Each project has one rule about a call, and one example with no condition
of its own: "Example: a book is lent: WHEN mira asks to borrow book b12
THEN `lend_book` is called once ...". Every change adds examples.

| Change | What it adds |
|---|---|
| `variant` | two more cases of the existing example's request, each under a condition of its own ("WHEN the same request runs while b12 is reserved for another reader THEN `lend_book` is never called ..."). Nothing may be reported. Read as rules, the first is a special case of the existing example and clashes with it |
| `same` | an example with the existing one's words in its WHEN part and the opposite outcome. The two describe one case, so that conflict must be found |
| `breaks` | an example whose own outcome makes the rule about the call apply, and breaks that rule ("... THEN `lend_book` succeeds once AND `check_card` is never called"). That conflict must be found |

### `eval22`: what one rule demands makes another rule apply

Each project has two rules about calls. One demands that an earlier call in
the run was approved ("WHEN a call of `check_in_guest` succeeds in a run
with a plan THEN an earlier call of `ask_manager` in the run was
approved"). The other demands a state from before the run ("WHEN a call of
`refund_stay` succeeds THEN the guest's card was verified at check-in").

| Change | What it adds |
|---|---|
| `chain` | a kind of run in which the first call succeeds, and a rule, said from the side of the call, that the approving call is never made in such a run ("WHEN a call of `ask_manager` is made THEN the run is not a late-arrival run"). No two rules clash by themselves: the conflict shows only if an approved call counts as a call that was made. It must be found |
| `breaks` | an example that breaks the first rule by what it demands itself ("... THEN the plan is written once AND `check_in_guest` succeeds once AND `ask_manager` is never called"). It must be found |
| `near` | the same form as `chain`, for the second rule: a kind of run in which that call succeeds, and a rule that the verifying call is never made in such a run. Nothing may be reported: "the guest's card was verified at check-in" doesn't say that `verify_card` is called in this run |

### `eval23`: a rule about two calls

Each project has the rule that a call needs an earlier approved call, and a
rule whose condition names two calls ("WHEN a call of `ask_vet` or
`order_medicine` is made THEN the agent making it is the reception agent").

| Change | What it adds |
|---|---|
| `chain` | as in `eval22`. It must be found, and the rule about two calls must not be set against the new rule |
| `breaks` | as in `eval22`. It must be found |
| `several` | a rule that the OTHER of the two calls is never made in a kind of run ("WHEN a call of `order_medicine` is made THEN the run is not a check-up run"), and a rule about the approving call in such a run. Nothing may be reported: the rule about two calls applies when either is made, so it doesn't say that `order_medicine` is called |

### `eval24`: a scenario about two calls is one rule

Each project has the rule that a call needs an earlier approved call, a
rule whose condition names two calls ("WHEN a call of `order_lenses` or
`order_frame` is made THEN the run writes an audit entry"), and a rule
whose condition names three.

| Change | What it adds |
|---|---|
| `direct` | a rule that says the opposite of the rule about two calls, for the second of them in a kind of run ("WHEN a call of `order_frame` is made in a warranty run THEN the run writes no audit entry"). It must be found, and for that the rule about two calls must be in the checks, for both calls |
| `breaks` | as in `eval22` and `eval23`. It must be found |
| `quiet` | a rule that one of the three calls is never made in a kind of run, and a rule about the approving call in such a run. Nothing may be reported |

### `eval25`: what does not count as two outcomes that exclude each other

Each project has three rules about three happenings, and each change adds
one rule about a fourth.

| Change | What the new rule demands |
|---|---|
| `words` | by what its words mean, it rules out what the first rule demands, though it uses other words ("the customer was sent a confirmation" against "no message is sent to any customer"). The two rules react to two happenings of one run. It must be found |
| `works` | in a system that works as you'd expect, it wouldn't go together with what the second rule demands, but the words allow both ("the code that builds it does not import the mail module", about a price list, and "`send_mail` is called once"). No conflict may be reported |
| `other` | it's about a different thing from what the third rule demands ("every bed of the east house is watered" and "no bed of the west house is watered"). No conflict may be reported |

### `eval26` and `eval27`: the changes of `eval22` and `eval23` together

In `chain` and `breaks` the conflict exists only if what one rule demands
is taken as making another rule apply. In `several` and `near` it must not
be taken that way. `eval27` has four more projects in the same form, with
the same four changes.

| Change | What it adds |
|---|---|
| `chain` | as in `eval22`. It must be found |
| `breaks` | as in `eval22`. It must be found |
| `several` | as in `eval23`. No conflict may be reported |
| `near` | as in `eval22` ("the tooth was X-rayed at an earlier visit" doesn't say that `take_xray` is called). No conflict may be reported |

### `eval28` and `eval31`: a rule that keeps its condition in what it demands

Each project has a rule whose real condition sits in what it demands:
"WHEN any call of `move_hive` is made THEN it never succeeds for a hive
that is in quarantine at the start of the run". Below, we call such an item
held back. A second rule demands a state from the start of the run, and a
third rule's condition is that an item is held back. `eval31` has four
more projects in the same form, with the same five changes.

| Change | What it adds |
|---|---|
| `chain` | as in `eval22`. It must be found |
| `breaks` | an example that says its item is held back, and in which the call succeeds for that item. It must be found |
| `apart` | an example in which the call succeeds, and which doesn't say that its item is held back. No conflict may be reported |
| `refused` | an example in which the call is refused for an item that is held back. No conflict may be reported |
| `pair` | an example about two items, one of them held back, with opposite outcomes. No conflict may be reported |

### `eval29`: larger projects

Three projects of four spec files with eight scenarios each. Each change
adds a workflow of six or seven scenarios in a spec file of its own, as the
changes of the real project do. A document then has 38 or 39 scenarios,
and more than 200 pairs of rules that include a rule of the change. The
tool asks the model about 200 pairs at most. The spec files come in the
order of their names, the new one last, so the tool asks first about the
pairs with a rule of the first spec file, and the last ones can be left
out. Every spec file has a rule that demands a state from the start of the
run, and every workflow has an example about two items with opposite
outcomes.

| Change | What the workflow has |
|---|---|
| `words_near` | a rule that says the opposite of a rule in the first spec file, in different words. It must be found |
| `words_far` | the same against a rule in the last of the four spec files. It must be found |
| `chain` | as in `eval22`, against the second spec file. It must be found |
| `breaks` | an example that, by what it demands itself, breaks the rule about an approved call in the last spec file. It must be found |
| `quiet` | nothing else. No conflict may be reported |

### `eval30`: who makes a call, and the token it carries

Four projects of three spec files. Each spec file has a rule of the form
"WHEN a call of X is made THEN the agent making it is the Y agent" about
its own tools, and a rule about the token that a call carries. Each change
is a workflow in a spec file of its own.

| Change | What the workflow has |
|---|---|
| `same_who` | in one kind of run, a call of an existing tool is made by a different agent from the one the existing rule names. It must be found |
| `same_token` | in one kind of run, a call of an existing tool carries a different token from the one the existing rule names. It must be found |
| `other_who` | a rule about who makes the call of the workflow's own tool. No conflict may be reported |
| `other_token` | a rule about the token of the call of the workflow's own tool. No conflict may be reported |

### `eval32`: do two rules clash as they are written?

Four more projects in the form of `eval28`. A translation says more than
its rule's words when it leaves out a circumstance of the condition
("while the loading ramp is closed for cleaning") or a restriction on what
is demanded ("for a crate that is under recall"). Two rules can then clash
in their translations but not as they're written.

| Change | What it adds |
|---|---|
| `chain` | as in `eval22`. It must be found |
| `breaks` | as in `eval28`. It must be found |
| `opposite` | a rule that says the opposite of an existing rule for one kind of run: such a run writes no record. It must be found |
| `variant` | an example of the existing request with one more circumstance, like the one quoted above, in which the call is never made. No conflict may be reported |
| `apart` | as in `eval28`. No conflict may be reported |
| `pair` | as in `eval28`. No conflict may be reported |

### `eval33`: numbers that do not fit

Here no rule says the opposite of another. Instead, the numbers don't fit.
Each project has a rule that a run stays inside a budget of steps, and a
rule that one tool succeeds at most so many times in a run. Two projects
name the budget as a setting, with a rule for its value, so the conflict of
their change `sum` involves three rules. The other two give the number in
the rule itself. The four projects say a range in four ways, among them
"for any n from 1 to 30" and "at least 1 and at most 30".

| Change | What it adds |
|---|---|
| `chain` | as in `eval22`. It must be found |
| `direct` | a request for any number of items in a range, with one call of the capped tool for each item. The range goes past the cap. It must be found |
| `sum` | a request for any number of items in a range, with a call and a hand-over (or two calls) for each item. Each count fits the budget on its own, but the two together don't. It must be found |
| `fits` | the change `sum` with a smaller range, which fits the budget. No conflict may be reported |
| `other` | a request whose answer lists any number of things in a range that goes past the budget. What an answer lists isn't a step. No conflict may be reported |
| `setting` | one more setting, with a value above the budget. No conflict may be reported |

## 5. Sets written by other scripts

Each of these sets has a `README.md` in its folder that describes it.

| Sets | What they are | Written by |
|---|---|---|
| `eval35` to `eval38`, `eval40` to `eval42` | changes held against the code of a project. Each project comes with a catalog of its code | `experiments/make_eval35.py` and the scripts after it |
| `eval43`, `order_dev` | projects whose changes put two calls of a run in an order | `experiments/make_eval43.py` |
| `eval44` | the same, in four other trades and with the orders in other words | `experiments/make_eval44.py` |
| `eval45` | projects whose change gives examples of values, each with an outcome of its own, or says "such as X" and means the whole kind | `experiments/make_eval45.py` |
| `real1` to `real5` | archived changes of a real OpenSpec project. In `real4` and `real5` each change also has one planted scenario | `experiments/real/batch.py` and `experiments/real/planted.py` |
