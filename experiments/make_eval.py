"""make_eval.py: writes the evaluation sets eval/ to eval34/, size/, size2/ and mixed/. No LLM, no GPU.

    python -m experiments.make_eval eval33     (only the sets named; all if none)

change_dev/ is development data for the change check: the OpenSpec-format
specs of eval9/ and eval10/ as projects with a change (see as_projects).

An evaluation set measures the formal check on specs that were NOT used to
develop the prompts. Each set is held-out until its results are read to
design something; from then on it is development data:

    eval/    written 2026-11-17. Held-out in E4 and E5; development data since.
    eval2/   written 2026-11-18. Held-out in E7; development data since.
    eval3/   written 2026-11-18. Held-out in E8; development data since.
    eval4/   written 2026-11-18. Held-out in E9; development data since.
    eval5/   written 2026-11-18. Held-out in E10; development data since.
    eval6/   written 2026-11-19. Held-out in E11; development data since.
    eval7/   written 2026-11-19, after E11. Held-out in E12; development data since.
    eval8/   written 2026-11-20, after E12 and T15. Held-out in E13; development
             data since.
    size/    written 2026-11-20 with eval8/: one spec of 30 requirements, to
             see what a larger document does. Not part of the eval8 numbers.
             Read in E13; development data since.
    size2/   written 2026-11-22: one spec of 100 requirements. Read in E14.
    eval9/   written 2026-11-23, after T19, before the parentheses repair of
             the facts vote. Same design as eval8/. Held-out in E15;
             development data since.
    eval10/  written 2026-11-23, after E15, before the doubtful mark on gaps.
             Same design as eval8/, except that 3 of the 6 specs name the
             condition of their two complementary requirements with two words
             ("passes" / "fails") instead of one and its negation.
    eval12/  written 2026-11-24, after E17, before the questions about pairs of
             outcomes. Same design as eval8/, but every spec has a direct AND
             an overlap version, and all 12 planted conflicts say the opposite
             outcome in other words ("switch the heater on" / "cut the power
             to the heater"), two of them as a retention period ("delete the
             payslips" / "keep every payslip for ten years"). That is the kind
             of conflict the earlier sets missed.

Each set has six small specs (new domains; half Kiro EARS, half OpenSpec), each
in several versions. The defects are planted by rule, so the expected answer is
known by construction:

    clean      nothing planted. Any reported conflict is a false alarm.
    direct     one requirement added that plainly contradicts an existing one
               (a blanket prohibition, or the opposite outcome on the same trigger).
    overlap    one requirement added whose condition can hold together with an
               existing one, with an incompatible outcome (an exception that
               nobody reconciled). The clash needs both conditions to line up.
    ambiguity  one requirement reworded so that it has two readings
               (eval2 and eval3 have two such versions per spec).
    gap        (eval8 on) one of two complementary requirements removed: "WHEN a
               container is inserted AND it is on the list" stays, "... AND it
               is not on the list" goes. Nothing then says what to do in that case.

eval3 to eval6 have one conflict version per spec, and two kinds of
ambiguity per spec, three specs per kind: a boundary, the scope of
"and"/"or", the scope of "only", the scope of "if". Their clean specs also
contain, as real specs do, events that could clash if they happened at the
same moment; eval4 adds counted events ("for the third time"); eval6 adds
conflicts whose WHEN part is a state ("WHEN the station is out of order").

Written per version: experiments/sets/<set>/<spec>_<version>/spec.md and expected.json with

    conflicts  groups of requirement numbers (position in the document) that
               must be reported as conflicts
    ambiguous  requirement numbers that must be flagged as ambiguous
    allowed    conflicts that are a fair consequence of a planted ambiguity:
               neither required nor counted as false alarms
    gaps       (gap versions) requirement numbers: a gap must be reported in
               which the event of that requirement happens
    covered    (clean versions, eval8 on) requirement numbers whose event has
               all its cases covered: a gap in which it happens is a false alarm

eval11/ is of another kind (written 2026-11-24, after E16, before the check of
an OpenSpec change against the existing specs was built): six OpenSpec
projects. A project has the specs that exist (openspec/specs/<capability>/
spec.md, two or three files, six scenarios in all) and ONE change
(openspec/changes/<name>/, with a proposal.md and one delta file for each
capability it touches). Each project comes in five versions, which differ only
in the change:

    clean      the change adds a requirement that covers both of its cases
               (in three projects it also removes an unrelated requirement).
               Nothing may be reported about the change.
    direct     the change adds a requirement that plainly contradicts an
               existing scenario (three projects), or
    overlap    one whose condition can hold together with an existing
               scenario, with an incompatible outcome (the other three).
    modified   the change rewrites an existing requirement (a state: "WHEN a
               storm warning is in force"), so that it now clashes with a
               scenario in another spec file.
    gap        the change adds a requirement that covers one of two cases.
    narrowed   the change rewrites a requirement and drops one of its two
               complementary scenarios.

The planted conflicts negate the outcome of an existing scenario in its own
words ("opens the gate" / "does not open the gate"). The set is meant to test
the change check (the merge, and which findings belong to the change), not the
choice of symbols, whose limits the earlier sets measure.

Written per version: experiments/sets/eval11/<project>_<version>/openspec/...
and expected.json. A scenario is named there by "capability/requirement/
scenario", as it is after the change:

    conflicts  pairs of scenarios that must be reported as a conflict
    gaps       scenarios: a gap must be reported in which their event happens
    covered    (clean) the added scenarios, whose event has both cases
               covered: a gap in which it happens is a false alarm

eval13/ is of the same kind (written 2026-11-24, after E18, before a gap that
a removal opens was tied to the change): six more OpenSpec projects, with nine
existing scenarios each. Among them is one conflict that the specs have before
any change ("unlock the room door" / "do not unlock any room door"); no change
touches the two scenarios it is between. Six versions:

    clean      the change adds a requirement that covers both of its cases.
    modified   it rewrites a requirement so that it clashes with a scenario
               in another spec file (as in eval11).
    removed    it REMOVES the requirement that held one of two complementary
               cases; the other case is in a requirement of its own. A gap
               for their event must be reported as the change's.
    narrowed   it rewrites a requirement and drops one of its two
               complementary scenarios (as in eval11): the same gap.
    retired    it REMOVES the only requirement for an event. Nothing may be
               reported about the change: nobody reacts to that event now,
               by decision.
    sibling    it rewrites a requirement: one scenario gets a harmless
               addition, the other is word for word the same, and that one is
               part of the old conflict. Nothing may be reported about the
               change.

expected.json has, besides the keys above:

    old        the conflict that the specs had before the change. It must not
               be shown as the change's.
    nothing    true: no conflict and no gap may be reported about the change

eval14/ is of the same kind again (written 2026-11-24, after E19, before a
change could be checked without formalizing all the specs again): six more
OpenSpec projects with seven existing scenarios each, to be run in both ways,
the full one and the new one. Six versions:

    clean      the change adds a requirement that covers both of its cases.
    direct     it adds a requirement for the trigger of an existing scenario,
               with the opposite outcome said in other words ("switches the
               floodlights on" / "keeps the floodlights dark").
    overlap    it adds a requirement for a state, which forbids, in the same
               words, what a scenario in the other spec file demands.
    modified   it rewrites a requirement so that it clashes with a scenario
               in the other spec file (as in eval11 and eval13).
    gap        it adds a requirement that covers one of two cases.
    removed    it REMOVES the requirement that held one of two complementary
               cases (as in eval13).

The new way must give a new rule the symbols of the old ones, or no clash
with them can be seen; direct, overlap and modified test that.

eval15/ is of the same kind (written 2026-11-25, after E20, before the read
step of the new way is told when a listed event is the trigger of a rule):
six more OpenSpec projects with seven existing scenarios each, to be run the
full way and the new way (held-out in E21; development data since). In E20 the new way lost a conflict when it read a
rule about a state ("a person is younger than 17") next to the saved symbols:
it tied the rule to a saved event that the rule does not name ("a person
registers"). The changes of eval15 are aimed at that. Six versions. clean,
direct, modified and gap are as in eval14; removed is left out, because a
change that only removes gives the model nothing to read. The two new ones:

    property   the change adds a requirement for a state that is a quantity
               of the person or thing an existing event is about ("the bar
               tab of a player is above 60 euros", next to "a player asks for
               shoes"). It forbids, in the same words, what a scenario for
               that event demands.
    status     the same with a yes/no property ("a game is a practice game",
               next to "a player starts a game").

mixed/ (written 2026-11-25, after E21; no design change goes with it; run in
E22) is one
larger OpenSpec project, a city marathon: four spec files, 28 requirements,
39 scenarios, and ONE change that does everything the sets above do one at a
time (PROJECTS_MIXED says which part plants what):

    it adds       a requirement with both of its cases (nothing to report), one
                  for the trigger of an existing scenario with the opposite
                  outcome in other words (conflict), one for a state that
                  forbids what a scenario in another spec file demands
                  (conflict), and one with one of two cases (gap)
    it rewrites   a requirement so that it clashes with an existing scenario
                  (conflict), one with a harmless addition to one of its two
                  scenarios (nothing), and one that loses a scenario (gap)
    it removes    the requirement that held one of two cases (gap), and the
                  only requirement for an event (nothing)
    it renames    a requirement (nothing)

The specs also have one conflict from before the change ("old"), and a fourth
spec file that the change does not touch. Expected about the change: 3
conflicts and 3 gaps.

eval16/ (written 2026-11-25, after E23 and T27, before a rule that demands
nothing is rejected and before a long document is read in pieces) has six
specs written the way real tool specs are, after what E23 showed about them:
14 scenarios each, in OpenSpec format, most with two or three outcomes ("THEN
the tool writes a new snapshot AND records the snapshot in the index AND
prints the size of the snapshot"), with commands, messages and exit codes in
quotes. The domains are invented (a backup tool, a package registry, a log
shipping agent, a thumbnail service, a build runner, a file sync client).
Four versions each, planted as in size/ and size2/:

    clean      nothing planted
    direct     one scenario added for the condition of an existing one, with
               an outcome that cannot hold together with its outcome
    overlap    one scenario added for a state, which forbids, in the same
               words, one of the outcomes of an existing scenario
    gap        one of two complementary scenarios removed

A clean spec was meant to have no rule for a special case of another rule's
condition, so that a conflict reported there would be a false alarm. That did
not hold: the rules that cut across the others (the rate limit and the upload
limit of the registry, the time limit of the runner) clash with the ordinary
cases, so a conflict in a clean version can be a fair finding. And the
statuses in quotes (`timed out`, 201) are values that are not words, which
stopped 6 to 8 of 48 runs. Held-out in E24; development data since.

eval17/ (written 2026-11-25, after E24, before a symbol list with a name that
is not a word is repaired) has six more specs of that kind, 10 scenarios
each, made to bring out what stopped those runs. Every spec has states,
codes, regions or labels that the text gives in quotes and that are not
words: `rolled back`, `in review`, `pending-sync`, `auth-only`, `50-50`,
`kind:bug`, `.dep/config`, 402. The domains are a deployment tool, an issue
tracker, a DNS service, a payment gateway, a mail queue and a feature-flag
service. Four versions each, as in eval16. This time a clean spec has no
rule that cuts across the others. Held-out in E25; development data since.

eval18/ (written 2026-11-26, after E25, before the translations of a rule
vote when they differ in the symbols they use) has six more specs of that
kind, 7 scenarios each (a secrets tool, a job scheduler, a webhook service, a
linter, a migration tool, a paging service). It is there for what such a
vote could cost: the ambiguities. Five versions each:

    clean       nothing planted
    direct      one scenario added for the condition of an existing one, with
                an outcome that cannot hold together with its outcome
    ambiguity1  a limit reworded so that it has two readings ("reaches 90
                days": at 90 days only, or from 90 days on)
    ambiguity2  one scenario reworded with "only if", with an "if" at the end
                of two outcomes, or with "and ... or ... and"
    gap         one of two complementary scenarios removed

eval19/ (written 2026-11-26, after E27, before the model is asked whether
the conditions of two rules can hold together) has six specs of 8 scenarios
(a playlist service, a greenhouse controller, a library hold shelf, a stadium
gate, a photo archive, a freezer monitor). Its clean versions hold what real
specs are full of and ours were not: two scenarios whose conditions exclude
each other by what they mean, though no word of one is the opposite of a
word of the other ("a playlist has no tracks", "the first track of a
playlist has an album image"), and that set the same thing to two values.
For the solver both conditions can hold, and the two scenarios clash there.
Five versions each:

    clean       nothing planted; the two scenarios above must not be reported
                as a conflict (or only as a doubtful one)
    direct      one scenario added for the condition of an existing one, with
                an outcome that cannot hold together with its outcome
    overlap1    one scenario added whose condition is a mode of the whole
                system, and can hold together with the condition of an
                existing scenario; the outcomes cannot
    overlap2    the same with a condition about the thing that the existing
                scenario is about ("the card is valid", "the account of the
                reader is blocked"): these two must still be found
    gap         one of two complementary scenarios removed

eval20/ (written 2026-11-26, after E28 and a first look at the specs of an
agent system, before three things were built for specs of that kind) has four
OpenSpec projects whose rules are about a whole run of an assistant that
calls tools: "WHEN a call of `ship_parcel` succeeds in a run with a plan THEN
an earlier call of `request_signoff` in the run was approved". Each has
settings, rules about calls, and examples: scenarios about one concrete case
("WHEN dana asks to ship parcel k7 ..."), whose names start with "Example:".
Four changes each:

    clean   a requirement with three examples of one request under three
            conditions, and a rule about a call; nothing may be reported.
            Read as general rules, the examples clash with each other
    cross   a rule about one kind of run that forbids what an existing rule
            demands when another call succeeds in such a run: two rules that
            react to two different happenings of the same run
    direct  two rules about one function that cannot both hold
    twins   a setting whose name differs from an existing setting by one
            word, with another value; nothing may be reported

eval21/ (written 2026-11-27, after E29 and the first runs of the tool on a
real project of that kind, before the mark for examples was changed) has
four more projects about an assistant that calls tools. Each has one rule
about a call, and one example with no condition of its own: "Example: a book
is lent: WHEN mira asks to borrow book b12 THEN `lend_book` is called once
...". Three changes each, all of which add examples:

    variant  two more cases of the request of the existing example, each
             under a condition of its own ("WHEN the same request runs while
             b12 is reserved for another reader THEN `lend_book` is never
             called ..."); nothing may be reported. Read as rules, the first
             is a special case of the existing example and clashes with it
    same     an example with the words of the existing one in its WHEN part
             and the opposite outcome: the two describe one case, and that
             conflict must be found
    breaks   an example whose own outcome makes the rule about the call
             apply, and breaks it ("... THEN `lend_book` succeeds once AND
             `check_card` is never called"): that conflict must be found

eval22/ (written 2026-11-27, after E30 and the tool's own runs on a real
project of an agent system, before the question whether what one rule
demands makes another rule apply) has four more projects of that kind. Each
has two rules about calls: one demands that an earlier call in the run was
approved ("WHEN a call of `check_in_guest` succeeds in a run with a plan THEN
an earlier call of `ask_manager` in the run was approved"), the other a
state from before the run ("WHEN a call of `refund_stay` succeeds THEN the
guest's card was verified at check-in"). Three changes each:

    chain   a kind of run in which the first call succeeds, and a rule that
            the approving call is never made in such a run, said from the
            side of the call ("WHEN a call of `ask_manager` is made THEN the
            run is not a late-arrival run"). No two rules clash by
            themselves: the conflict needs that an approved call is a call
            that was made. It must be found
    breaks  an example that breaks the first rule by what it demands itself
            ("... THEN the plan is written once AND `check_in_guest` succeeds
            once AND `ask_manager` is never called"). It must be found
    near    the same form as "chain", for the second rule: a kind of run in
            which that call succeeds, and a rule that the verifying call is
            never made in such a run. Nothing may be reported: "the card was
            verified at check-in" does not say that `verify_card` is called
            in this run

eval23/ (written 2026-11-27, after E31 and a run of the tool on the real
project from scratch, before the question whether a rule applies is told
about rules that apply in several cases) has four more projects of that
kind. Each has the rule that a call needs an earlier approved call, and a
rule whose condition names two calls ("WHEN a call of `ask_vet` or
`order_medicine` is made THEN the agent making it is the reception agent").
Three changes each:

    chain    as in eval22/: a kind of run in which the first call succeeds,
             and a rule that the approving call is never made in such a run.
             It must be found, and the rule about two calls must not be set
             against the new rule
    breaks   as in eval22/: an example that breaks the first rule by what it
             demands itself. It must be found
    several  a rule that the OTHER of the two calls is never made in a kind
             of run ("WHEN a call of `order_medicine` is made THEN the run
             is not a check-up run"), and a rule about the approving call
             in such a run. Nothing may be reported: the rule about two
             calls applies when either is made, so it does not say that
             `order_medicine` is called

eval24/ (written 2026-11-27, after E32, in which 11 of 36 runs stopped
because the read step returned a scenario about two calls twice, under one
label; before that case is repaired) has four more projects of that kind.
Each has the rule that a call needs an earlier approved call, a rule whose
condition names two calls ("WHEN a call of `order_lenses` or `order_frame`
is made THEN the run writes an audit entry"), and a rule whose condition
names three. Three changes each:

    direct  a rule that says the opposite of the rule about two calls, for
            the second of them in a kind of run ("WHEN a call of
            `order_frame` is made in a warranty run THEN the run writes no
            audit entry"). It must be found: the rule about two calls must
            be in the checks, and for both calls
    breaks  as in eval22/ and eval23/: an example that breaks the first rule
            by what it demands itself. It must be found (9 of the 12 such
            runs of eval23/ stopped)
    quiet   a rule that one of the three calls is never made in a kind of
            run, and a rule about the approving call in such a run. Nothing
            may be reported

eval25/ (written 2026-11-27, after E33 and a look at the wrong answers to
the question about two outcomes in the reports of a real project of an agent
system; before that question is told what does not count) has four more
projects of that kind. The wrong answers there had two shapes: the model
said how a system works ("a refused request leaves a log entry", "a tool
cannot be called if its module is not imported"), or it took two statements
about two different things for statements about one ("the limit is 40" and
"nothing was called"; "every live page" and "pages without a date"). Each
project has three rules about three happenings, and three changes that each
add one rule about a fourth:

    words  what the new rule demands excludes what the first rule demands,
           by the meaning of the words, said in other words ("the customer
           was sent a confirmation" against "no message is sent to any
           customer"). The two rules react to two happenings of one run. It
           must be found
    works  what the new rule demands would not go together with what the
           second rule demands in a system that works as one expects, but
           the words allow both ("the code that builds the price list does
           not import the mail module" and "`send_mail` is called once").
           No conflict may be reported
    other  what the new rule demands is about another thing than what the
           third rule demands ("every bed of the east house is watered" and
           "no bed of the west house is watered"). No conflict may be
           reported

eval26/ (written 2026-11-27, after E34 and a trial in which the question
whether a rule applies, asked twice on the same runs, gave a right step 8 of
8 answers once and 3 of 8 the second time; before the question says what "a
situation in which the requirement applies" is) has four more projects of
that kind, with the four changes of eval22/ and eval23/ together. Two need a
step from what a rule demands to the condition of another, and two must not
get one:

    chain    a kind of run in which a call succeeds, and a rule that the
             approving call is never made in such a run. It must be found
    breaks   an example that breaks the rule about the approving call by
             what it demands itself. It must be found
    several  a rule that the other of two calls of one rule is never made in
             a kind of run. No conflict may be reported
    near     a rule that a call is never made in a kind of run, where an
             existing rule demands a state from before the run ("the tooth
             was X-rayed at an earlier visit" does not say that `take_xray`
             is called). No conflict may be reported

eval27/ (written 2026-11-27, after E35, in which the read step had described
symbols as a moment, "a call to ask_astronomer is being made", in specs that
are about whole runs, and a chain of three rules was then not found; before
the read step is told that a situation is a run) has four more projects in
the form of eval26/, with the same four changes.

eval28/ (written 2026-11-28, after the runs on a real project of that kind,
T51, in which a rule kept its real condition in what it demands, "it never
succeeds for a page that is protected", and examples that say nothing of
protection were set against it; before the test for an example is made
stricter and before a translation that can never be obeyed is left out) has
four more projects about an assistant that calls tools. Each has a rule of
that shape, a rule that demands a state from the start of the run, and a
rule whose condition is that state. Five changes:

    chain    as in eval26/. It must be found
    breaks   an example that says its item is held back and in which the
             call succeeds for it. It must be found
    apart    an example in which the call succeeds, and which does not say
             that its item is held back. No conflict may be reported
    refused  an example in which the call is refused for an item that is
             held back. No conflict may be reported
    pair     an example about two items, one of them held back, with
             opposite outcomes. No conflict may be reported

eval29/ (written 2026-11-28, after the runs on a real project of that kind,
in which the questions of step 6 were cut off at 40 for a document, and one
rule in a hundred got a translation that can never be obeyed; before that
limit is raised and before such a rule is read again) has three larger
projects of the same kind: four spec files of eight scenarios each, and a
change that adds a workflow of six or seven scenarios in a spec file of its
own, as the changes of the real project do. A document then has 38 or 39
scenarios, and a change has more than 200 pairs with one of its rules. The
spec files are in the order of their names, the new one last, so the pairs
with a rule of the first spec file are asked about first. Five changes:

    words_near  the workflow has a rule that says the opposite, in other
                words, of a rule in the first spec file. It must be found
    words_far   the same against a rule in the last of the four spec files.
                It must be found
    chain       as in eval26/, against the second spec file. It must be found
    breaks      an example of the workflow that breaks, by what it demands
                itself, the rule about an approved call in the last spec
                file. It must be found
    quiet       the workflow alone. No conflict may be reported

Every spec file has a rule that demands a state from the start of the run,
and every workflow an example about two items with opposite outcomes: the
two shapes whose translation could not be obeyed (T52).

eval30/ (written 2026-11-29, after E38, in which every change of eval29/ had
a conflict in every run between two rules of the form "WHEN a call of X is
made THEN the agent making it is the Y agent": who makes a call was written
as one fact about the whole run; before the read step is told that a fact
about one call names the call) has four projects of three spec files. Each
spec file has such a rule about its own tools, and a rule about the token
that a call carries. Four changes, each a workflow in a spec file of its
own:

    same_who     in one kind of run, a call of an existing tool is made by
                 another agent than the existing rule says. It must be found
    same_token   in one kind of run, a call of an existing tool carries
                 another token than the existing rule says. It must be found
    other_who    a rule about who makes the call of the workflow's own
                 tool. No conflict may be reported
    other_token  a rule about the token of the call of the workflow's own
                 tool. No conflict may be reported

eval31/ (written 2026-11-29, after T64 and T65, which counted on saved runs
what comes back when a change is checked several times: a planted conflict
mostly does, and of the conflicts that nobody planted about half do on real
specs and few on our own; before a finding is counted by the symbol sets
that have it, and before a project in parts can be formalized with several
symbol sets) has four more projects of the form of eval28/, with its five
changes: `chain` and `breaks` must be found, `apart`, `refused` and `pair`
must give no conflict. It is run with three symbol sets for each change.

eval32/ (written 2026-11-29, after T68. The conflicts that nobody planted
and that are left come from a translation that says more than the words of
its rule: a circumstance of the condition is left out, "while another page
links to it", or a restriction of what is demanded, "for a page that is
protected"; before the model is asked, about a conflict that was found,
whether the two rules clash as they are written) has four more projects of
the form of eval28/, with six changes:

    chain     as in eval28/. It must be found
    breaks    as in eval28/. It must be found
    opposite  a rule that says the opposite of an existing rule for one kind
              of run: such a run writes no record. It must be found
    variant   an example of the existing request with one more circumstance,
              "while the ramp is closed", in which the call is never made.
              No conflict may be reported
    apart     as in eval28/. No conflict may be reported
    pair      as in eval28/. No conflict may be reported

eval33/ (written 2026-12-01, after E42. Of the four reasons why one change
of the real project cannot be built, one is arithmetic: a batch may hold
more items than the steps of a run allow. No rule says the opposite of
another; the numbers do not fit. Before the search for conflicts tries the
ends of a range that the conditions leave open, and before the model is
asked whether one count is a part of another) has four projects with
numbers: a rule that a run stays inside a budget of steps, a rule that one
tool succeeds at most so many times in a run, and six changes:

    chain    as in eval28/. It must be found
    direct   a request for any number of items in a range, with one call of
             the capped tool for each; the range goes past the cap. It must
             be found
    sum      a request for any number of items in a range, with a call and a
             hand-over (or two calls) for each; each count alone fits the
             budget and the two together do not. It must be found
    fits     the change `sum` with a smaller range, which fits the budget.
             No conflict may be reported
    other    a request whose answer lists any number of things in a range
             that goes past the budget; what an answer lists is no step.
             No conflict may be reported
    setting  one more setting, with a value above the budget. No conflict
             may be reported

Two projects name the budget as a setting, with a rule for its value, so
their `sum` is a conflict of three rules; two give the number in the rule.
The four say a range in four ways ("for any n from 1 to 30", "k is between
1 and 30", "for every b from 1 up to 30", "at least 1 and at most 30").

eval34/ (written 2026-12-03, after E44. A second model that did every step
in Qwen's place found a fifth of the planted conflicts. In its first step it
copied the sentence of a requirement where the prompt asks for the scenario
under it, and its translations used names that the step had not listed.
Before the text of a labelled scenario is taken from the document, and before
a translation is held to the listed names) has two halves, both of a shape
that exists, in domains that no set and no prompt has:

    four OpenSpec projects with six changes each, as in eval15/ (clean,
    direct, property, status, modified, gap): every requirement has a
    sentence of its own above its scenarios;
    four single specs in six versions each, as in eval12/ (clean, direct,
    overlap, ambiguity1, ambiguity2, gap), two in the Kiro format and two in
    OpenSpec.

It is run with each model, with the code before the step and with the frozen
code. Planted: 24 conflicts, 8 gaps, 8 unclear rules.
"""

import json
import sys
from pathlib import Path

# Each spec: format, intro text, the clean requirements, and its variants.
# A variant is (added, replaced or removed requirements, expected.json content).
# "add" appends a requirement; "replace" maps a requirement number to a new
# text; "remove" takes the requirement with that number out (eval8 on).
SPECS = {
    "library": {
        "format": "ears",
        "intro": "As a library member, I want to borrow and return books, so that I can read them at home.",
        "rules": [
            "WHEN a member requests to borrow a book AND the book is available AND the member has no unpaid fines, THE Library System SHALL lend the book to the member.",
            "WHEN a member requests to borrow a book AND the book is not available AND the member has no unpaid fines, THE Library System SHALL add the member to the waiting list for the book.",
            "WHEN a member requests to borrow a book AND the member has unpaid fines, THE Library System SHALL refuse the request.",
            "WHEN a member returns a book, THE Library System SHALL mark the book as available.",
            "WHEN a member returns a book more than 14 days after borrowing it, THE Library System SHALL add a fine to the member's account.",
        ],
        "variants": {
            "direct": ({"add": "THE Library System SHALL NOT add any member to a waiting list."},
                       {"conflicts": [[2, 6]]}),
            "overlap": ({"add": "WHILE a book is reserved for another member, THE Library System SHALL NOT lend the book."},
                        {"conflicts": [[1, 6]]}),
            "ambiguity": ({"replace": {5: "WHEN a member has had a book on loan for 14 days, THE Library System SHALL add a fine to the member's account."}},
                          {"ambiguous": [5]}),
        },
    },
    "parking": {
        "format": "openspec",
        "intro": "The parking garage lets cars in and out and makes sure every stay is paid.",
        "rules": [
            ("Entry", "Space available", "WHEN a car arrives at the entry AND a space is free THEN the system opens the entry barrier"),
            ("Entry", "Garage full", "WHEN a car arrives at the entry AND no space is free THEN the system keeps the entry barrier closed and shows FULL"),
            ("Exit", "Paid ticket", "WHEN a car arrives at the exit AND its ticket is paid THEN the system opens the exit barrier"),
            ("Exit", "Unpaid ticket", "WHEN a car arrives at the exit AND its ticket is not paid THEN the system keeps the exit barrier closed"),
            ("Payment", "Paying", "WHEN a driver pays a ticket THEN the system marks the ticket as paid"),
        ],
        "variants": {
            "direct": ({"add": ("Entry", "Manual entry only", "WHEN a car arrives at the entry THEN the system keeps the entry barrier closed until an attendant opens it")},
                       {"conflicts": [[1, 6]]}),
            "overlap": ({"add": ("Safety", "Fire alarm", "WHEN the fire alarm is active THEN the system opens the exit barrier")},
                        {"conflicts": [[4, 6]]}),
        },
    },
    "thermostat": {
        "format": "ears",
        "intro": "As a resident, I want the heating to keep my home comfortable without wasting energy.",
        "rules": [
            "WHEN the room temperature is below 19 degrees AND the heating mode is on AND no window is open, THE Thermostat SHALL turn the boiler on.",
            "WHEN the room temperature is above 22 degrees, THE Thermostat SHALL turn the boiler off.",
            "WHILE a window is open, THE Thermostat SHALL turn the boiler off.",
            "WHILE the heating mode is off, THE Thermostat SHALL turn the boiler off.",
            "WHEN the boiler reports a fault, THE Thermostat SHALL display a warning.",
        ],
        "variants": {
            "direct": ({"add": "WHEN the room temperature is below 19 degrees AND the heating mode is on AND no window is open, THE Thermostat SHALL keep the boiler off to save energy."},
                       {"conflicts": [[1, 6]]}),
            "overlap": ({"add": "WHEN the room temperature is below 5 degrees, THE Thermostat SHALL turn the boiler on."},
                        {"conflicts": [[3, 6], [4, 6]]}),
        },
    },
    "upload": {
        "format": "openspec",
        "intro": "Users upload documents to a shared folder that has a size limit.",
        "rules": [
            ("Upload", "Accepted file", "WHEN a user uploads a file AND the file is at most 10 MB AND the file type is allowed AND the folder has free space THEN the system stores the file"),
            ("Upload", "File too large", "WHEN a user uploads a file AND the file is larger than 10 MB THEN the system rejects the file and shows a size error"),
            ("Upload", "Type not allowed", "WHEN a user uploads a file AND the file type is not allowed THEN the system rejects the file and shows a type error"),
            ("Quota", "Folder full", "WHEN a user uploads a file AND the folder has no free space THEN the system rejects the file"),
            ("Notification", "Owner notified", "WHEN the system stores a file THEN the system notifies the folder owner"),
        ],
        "variants": {
            "direct": ({"add": ("Notification", "Silent uploads", "WHEN the system stores a file THEN the system does not notify anyone")},
                       {"conflicts": [[5, 6]]}),
            "overlap": ({"add": ("Administrators", "Administrator upload", "WHEN an administrator uploads a file THEN the system stores the file")},
                        {"conflicts": [[2, 6], [3, 6], [4, 6]]}),
        },
    },
    "booking": {
        "format": "ears",
        "intro": "As a patient, I want to book and cancel appointments online, so that I do not have to call the practice.",
        "rules": [
            "WHEN a patient requests an appointment AND the time slot is free, THE Booking System SHALL confirm the appointment.",
            "WHEN a patient requests an appointment AND the time slot is taken, THE Booking System SHALL offer the next free time slot.",
            "WHEN a patient cancels an appointment at least 24 hours before its start, THE Booking System SHALL cancel the appointment without a fee.",
            "WHEN a patient cancels an appointment less than 24 hours before its start, THE Booking System SHALL cancel the appointment and charge a late fee.",
            "WHEN an appointment is confirmed, THE Booking System SHALL send a confirmation message to the patient.",
        ],
        "variants": {
            "direct": ({"add": "THE Booking System SHALL NOT charge any fee to patients."},
                       {"conflicts": [[4, 6]]}),
            "overlap": ({"add": "WHILE a patient has three or more missed appointments, THE Booking System SHALL NOT confirm new appointments for the patient."},
                        {"conflicts": [[1, 6]]}),
            "ambiguity": ({"replace": {4: "WHEN a patient cancels an appointment within 24 hours of its start, THE Booking System SHALL cancel the appointment and charge a late fee."}},
                          {"ambiguous": [4], "allowed": [[3, 4]]}),
        },
    },
    "vending": {
        "format": "openspec",
        "intro": "The vending machine sells snacks for coins and gives change.",
        "rules": [
            ("Purchase", "Enough credit", "WHEN a customer selects a product AND the credit covers the price AND the product is in stock THEN the machine dispenses the product"),
            ("Purchase", "Not enough credit", "WHEN a customer selects a product AND the credit does not cover the price THEN the machine shows the missing amount"),
            ("Purchase", "Out of stock", "WHEN a customer selects a product AND the product is out of stock THEN the machine shows SOLD OUT"),
            ("Money back", "Cancel", "WHEN a customer presses the cancel button THEN the machine returns the inserted credit"),
            ("Money back", "Change", "WHEN the machine dispenses a product AND the credit exceeds the price THEN the machine returns the difference"),
        ],
        "variants": {
            "direct": ({"add": ("Exact amount only", None, "The machine SHALL never return money.")},
                       {"conflicts": [[4, 6], [5, 6]]}),
            "overlap": ({"add": ("Maintenance", "Service door open", "WHEN the service door is open THEN the machine does not dispense any product")},
                        {"conflicts": [[1, 6]]}),
            "ambiguity": ({"replace": {1: ("Purchase", "Enough credit", "WHEN a customer selects a product and the credit covers the price or the customer pays by card and the product is in stock THEN the machine dispenses the product")}},
                          {"ambiguous": [1]}),
        },
    },
}


# The second set (eval2), written on 2026-11-18. Every planted ambiguity was
# chosen so that both readings make sense in the domain: a reader would have
# to ask which one is meant.
SPECS2 = {
    "transfer": {
        "format": "ears",
        "intro": "As an account holder, I want to transfer money to other accounts, so that I can pay people.",
        "rules": [
            "WHEN the account holder submits a transfer AND the balance covers the amount AND the amount is at most the daily limit, THE Banking System SHALL execute the transfer.",
            "WHEN the account holder submits a transfer AND the balance does not cover the amount, THE Banking System SHALL reject the transfer and show an insufficient-funds message.",
            "WHEN the account holder submits a transfer AND the amount is above the daily limit, THE Banking System SHALL reject the transfer and show a limit message.",
            "WHEN a transfer is executed, THE Banking System SHALL send a receipt to the account holder.",
            "WHEN the account holder submits a transfer to a payee that was never used before, THE Banking System SHALL ask for a one-time code.",
        ],
        "variants": {
            "direct": ({"add": "WHEN a transfer is executed, THE Banking System SHALL NOT send any message to the account holder."},
                       {"conflicts": [[4, 6]]}),
            "overlap": ({"add": "WHILE the account is frozen, THE Banking System SHALL NOT execute any transfer."},
                        {"conflicts": [[1, 6]]}),
            # boundary: is an amount equal to the limit "within" it?
            "ambiguity1": ({"replace": {1: "WHEN the account holder submits a transfer AND the balance covers the amount AND the amount is within the daily limit, THE Banking System SHALL execute the transfer."}},
                           {"ambiguous": [1]}),
            # scope: (new payee and above 500) or abroad, or new payee and (above 500 or abroad)?
            "ambiguity2": ({"replace": {5: "WHEN the account holder submits a transfer AND the payee was never used before and the amount is above 500 euros or the transfer goes abroad, THE Banking System SHALL ask for a one-time code."}},
                           {"ambiguous": [5]}),
        },
    },
    "newsletter": {
        "format": "openspec",
        "intro": "Readers subscribe to a newsletter by email and can leave it at any time.",
        "rules": [
            ("Signup", "Valid address", "WHEN a visitor submits the signup form AND the email address is valid THEN the system sends a confirmation email to that address"),
            ("Signup", "Invalid address", "WHEN a visitor submits the signup form AND the email address is not valid THEN the system shows an error message"),
            ("Delivery", "New issue", "WHEN a new issue is published AND the subscription is active THEN the system sends the issue to the subscriber"),
            ("Leaving", "Unsubscribe link", "WHEN a subscriber clicks the unsubscribe link THEN the system deactivates the subscription"),
            ("Address change", "New address", "WHEN a subscriber changes the email address THEN the system sends a confirmation email to the new address"),
        ],
        "variants": {
            "direct": ({"add": ("Privacy", "No email before consent", "WHEN a visitor submits the signup form THEN the system sends no email before the visitor has given consent")},
                       {"conflicts": [[1, 6]]}),
            "overlap": ({"add": ("Delivery", "Bounced addresses", "WHEN an email address has bounced three times THEN the system sends nothing to that address")},
                        {"conflicts": [[3, 6]], "allowed": [[1, 6], [5, 6]]}),
            # "only": send to every active subscriber, or merely to no one else?
            "ambiguity1": ({"replace": {3: ("Delivery", "New issue", "WHEN a new issue is published THEN the system sends the issue only to active subscribers")}},
                           {"ambiguous": [3]}),
            # "if": does the condition cover both emails, or only the notice?
            "ambiguity2": ({"replace": {5: ("Address change", "New address", "WHEN a subscriber changes the email address THEN the system sends a confirmation email to the new address and a notice to the old address if the subscription is active")}},
                           {"ambiguous": [5]}),
        },
    },
    "discounts": {
        "format": "ears",
        "intro": "As a shop owner, I want prices to be adjusted automatically at checkout, so that customers pay what was promised.",
        "rules": [
            "WHEN a customer checks out AND the cart total is at least 100 euros, THE Shop System SHALL apply a 10 percent discount.",
            "WHEN a customer checks out AND the customer is a member, THE Shop System SHALL offer free shipping.",
            "WHEN a customer checks out AND the cart total is below 20 euros, THE Shop System SHALL add a small-order fee.",
            "WHEN a customer enters a valid voucher code at checkout, THE Shop System SHALL subtract the voucher value from the total.",
            "WHEN a customer enters an expired voucher code at checkout, THE Shop System SHALL show an expired-voucher message.",
        ],
        "variants": {
            # needs three rules: a member with a large cart
            "direct": ({"add": "WHEN a customer checks out, THE Shop System SHALL NOT combine a discount with free shipping."},
                       {"conflicts": [[1, 2, 6]], "allowed": [[2, 4, 6]]}),
            "overlap": ({"add": "WHILE a product in the cart is on sale, THE Shop System SHALL NOT apply any further discount."},
                        {"conflicts": [[1, 6]], "allowed": [[4, 6]]}),
            # boundary: is a total of exactly 20 euros "between 0 and 20"?
            "ambiguity1": ({"replace": {3: "WHEN a customer checks out AND the cart total is between 0 and 20 euros, THE Shop System SHALL add a small-order fee."}},
                           {"ambiguous": [3]}),
            # scope: member or (50 euros and domestic), or (member or 50 euros) and domestic?
            "ambiguity2": ({"replace": {2: "WHEN a customer checks out AND the customer is a member or the cart total is at least 50 euros and the delivery address is in the country, THE Shop System SHALL offer free shipping."}},
                           {"ambiguous": [2]}),
        },
    },
    "exam": {
        "format": "openspec",
        "intro": "Students take online exams with a time limit; the exams are graded automatically.",
        "rules": [
            ("Submission", "In time", "WHEN a student submits the exam AND the time limit has not passed THEN the system records the submission"),
            ("Submission", "Too late", "WHEN a student submits the exam AND the time limit has passed THEN the system rejects the submission"),
            ("Grading", "Pass", "WHEN a recorded submission is graded AND the score is at least 50 points THEN the system marks the exam as passed"),
            ("Grading", "Fail", "WHEN a recorded submission is graded AND the score is below 50 points THEN the system marks the exam as failed"),
            ("Retake", "Failed exam", "WHEN an exam is marked as failed THEN the system allows the student one retake"),
        ],
        "variants": {
            "direct": ({"add": ("Submission", "Grace period", "WHEN a student submits the exam after the time limit has passed THEN the system records the submission")},
                       {"conflicts": [[2, 6]]}),
            "overlap": ({"add": ("Retake", "Misconduct", "WHEN a student has been flagged for misconduct THEN the system allows no retake")},
                        {"conflicts": [[5, 6]]}),
            # boundary: are 40 and 50 points "between 40 and 50"?
            "ambiguity1": ({"replace": {4: ("Grading", "Borderline", "WHEN a recorded submission is graded AND the score is between 40 and 50 points THEN the system offers an oral re-examination")}},
                           {"ambiguous": [4], "allowed": [[3, 4]]}),
            # "if": is the score shown always, or only with a pass?
            "ambiguity2": ({"replace": {3: ("Grading", "Pass", "WHEN a recorded submission is graded THEN the system shows the score and marks the exam as passed if the score is at least 50 points")}},
                           {"ambiguous": [3]}),
        },
    },
    "pharmacy": {
        "format": "ears",
        "intro": "As a patient, I want to refill my prescriptions online, so that I do not run out of medicine.",
        "rules": [
            "WHEN a patient requests a refill AND the prescription has refills left AND the prescription has not expired, THE Pharmacy System SHALL prepare the refill.",
            "WHEN a patient requests a refill AND the prescription has no refills left, THE Pharmacy System SHALL send a renewal request to the doctor.",
            "WHEN a patient requests a refill AND the prescription has expired, THE Pharmacy System SHALL reject the request.",
            "WHEN a refill is prepared, THE Pharmacy System SHALL notify the patient that it is ready for pickup.",
            "WHEN a refill has been ready for 10 days or more AND it has not been picked up, THE Pharmacy System SHALL put the medicine back into stock.",
        ],
        "variants": {
            "direct": ({"add": "WHEN a patient requests a refill AND the prescription has expired, THE Pharmacy System SHALL prepare the refill and inform the doctor."},
                       {"conflicts": [[3, 6]]}),
            "overlap": ({"add": "WHILE the medicine is out of stock, THE Pharmacy System SHALL NOT prepare refills of it."},
                        {"conflicts": [[1, 6]]}),
            # "if": is the patient notified always, or only for controlled substances?
            "ambiguity1": ({"replace": {4: "WHEN a refill is prepared, THE Pharmacy System SHALL notify the patient and the doctor if the medicine is a controlled substance."}},
                           {"ambiguous": [4]}),
            # boundary: after exactly 10 days, or only after more than 10?
            "ambiguity2": ({"replace": {5: "WHEN a refill has not been picked up after 10 days, THE Pharmacy System SHALL put the medicine back into stock."}},
                           {"ambiguous": [5]}),
        },
    },
    "rental": {
        "format": "openspec",
        "intro": "Customers book rental cars online and return them at a branch.",
        "rules": [
            ("Booking", "Car available", "WHEN a customer books a car AND a car of the chosen class is free AND the customer has a valid driving licence THEN the system confirms the booking"),
            ("Booking", "No car of the class", "WHEN a customer books a car AND the customer has a valid driving licence AND no car of the chosen class is free THEN the system offers a car of a higher class"),
            ("Booking", "No licence", "WHEN a customer books a car AND the customer has no valid driving licence THEN the system rejects the booking"),
            ("Return", "Late return", "WHEN a car is returned more than 2 hours after the agreed time THEN the system charges one extra day"),
            ("Return", "Damage", "WHEN a car is returned with new damage THEN the system charges the repair costs to the customer"),
        ],
        "variants": {
            "direct": ({"add": ("Return", "Damage waiver", "WHEN a car is returned with new damage THEN the system does not charge any repair costs to the customer")},
                       {"conflicts": [[5, 6]]}),
            "overlap": ({"add": ("Return", "Grace period", "WHEN a car is returned less than 3 hours after the agreed time THEN the system charges nothing extra")},
                        {"conflicts": [[4, 6]], "allowed": [[5, 6]]}),
            # "only": must every booking with a licence be confirmed, or are others merely refused?
            "ambiguity1": ({"replace": {3: ("Booking", "Licence check", "WHEN a customer books a car THEN the system confirms bookings only for customers with a valid driving licence")}},
                           {"ambiguous": [3], "allowed": [[1, 3], [2, 3]]}),
            # scope: late or (other branch and no one-way booking), or (late or other branch) and no one-way booking?
            "ambiguity2": ({"replace": {4: ("Return", "Extra day", "WHEN a car is returned more than 2 hours after the agreed time or at another branch and the customer did not book a one-way rental THEN the system charges one extra day")}},
                           {"ambiguous": [4]}),
        },
    },
}

# The third set (eval3), written on 2026-11-18 before the ambiguity questions
# were changed and before conflicts needing two events at once were marked.
SPECS3 = {
    "helpdesk": {
        "format": "ears",
        "intro": "As a customer, I want my support tickets handled quickly, so that my problems get solved.",
        "rules": [
            "WHEN a customer submits a ticket, THE Helpdesk System SHALL assign the ticket to an available agent.",
            "WHEN an agent closes a ticket, THE Helpdesk System SHALL mark the ticket as closed and notify the customer.",
            "WHEN a customer replies to a closed ticket, THE Helpdesk System SHALL reopen the ticket.",
            "WHEN a ticket has had no agent reply for 48 hours or more, THE Helpdesk System SHALL escalate the ticket to a supervisor.",
            "WHEN a ticket is escalated, THE Helpdesk System SHALL notify the supervisor.",
        ],
        "variants": {
            "overlap": ({"add": "WHILE a ticket is marked as spam, THE Helpdesk System SHALL NOT assign the ticket to any agent."},
                        {"conflicts": [[1, 6]]}),
            # boundary: does a reply exactly at 48 hours count as "within"?
            "ambiguity1": ({"replace": {4: "WHEN a ticket has had no agent reply within 48 hours, THE Helpdesk System SHALL escalate the ticket to a supervisor."}},
                           {"kind": "boundary", "ambiguous": [4]}),
            # "if": is the customer notified always, or only for escalated tickets?
            "ambiguity2": ({"replace": {2: "WHEN an agent closes a ticket, THE Helpdesk System SHALL mark the ticket as closed and notify the customer if the ticket was escalated."}},
                           {"kind": "if", "ambiguous": [2]}),
        },
    },
    "doors": {
        "format": "openspec",
        "intro": "Office doors open with an employee badge and stay locked outside working hours.",
        "rules": [
            ("Badge", "Valid badge", "WHEN a badge is presented AND the badge is valid AND it is within working hours THEN the system unlocks the door"),
            ("Badge", "Invalid badge", "WHEN a badge is presented AND the badge is not valid THEN the system keeps the door locked and logs the attempt"),
            ("After hours", "Outside working hours", "WHEN a badge is presented AND it is outside working hours AND the badge holder is not a security guard THEN the system keeps the door locked"),
            ("Doors", "Door left open", "WHEN a door has been open for more than 60 seconds THEN the system sounds an alarm"),
            ("Reception", "Remote unlock", "WHEN the receptionist presses the remote button THEN the system unlocks the front door"),
        ],
        "variants": {
            "overlap": ({"add": ("Safety", "Fire alarm", "WHEN the fire alarm is active THEN the system unlocks all doors")},
                        {"conflicts": [[2, 6], [3, 6]]}),
            # scope: (outside hours or weekend) and not a guard, or outside hours or (weekend and not a guard)?
            "ambiguity1": ({"replace": {3: ("After hours", "Outside working hours", "WHEN a badge is presented AND it is outside working hours or a weekend and the badge holder is not a security guard THEN the system keeps the door locked")}},
                           {"kind": "and/or", "ambiguous": [3], "allowed": [[1, 3]]}),
            # "only": must every valid badge open the door, or are invalid ones merely refused?
            "ambiguity2": ({"replace": {1: ("Badge", "Valid badge", "WHEN a badge is presented AND it is within working hours THEN the system unlocks the door only for a valid badge")}},
                           {"kind": "only", "ambiguous": [1]}),
        },
    },
    "streaming": {
        "format": "ears",
        "intro": "As a parent, I want each profile of our streaming account to show suitable films, so that the children see what they may see.",
        "rules": [
            "WHEN an adult profile starts a film AND the subscription is active, THE Streaming Service SHALL play the film.",
            "WHEN a profile starts a film AND the subscription has expired, THE Streaming Service SHALL show the renewal page.",
            "WHEN a child profile starts a film AND the film is rated 16 or higher, THE Streaming Service SHALL block the film.",
            "WHEN a child profile starts a film AND the film is rated below 16 AND the subscription is active, THE Streaming Service SHALL play the film.",
            "WHEN a parent enters the correct PIN, THE Streaming Service SHALL unlock the child profile for one film.",
        ],
        "variants": {
            "direct": ({"add": "WHEN a child profile starts a film, THE Streaming Service SHALL play the film."},
                       {"conflicts": [[3, 6]]}),
            # "only": must every film below 16 be played, or are others merely not played?
            "ambiguity1": ({"replace": {4: "WHEN a child profile starts a film AND the subscription is active, THE Streaming Service SHALL play the film only if it is rated below 16."}},
                           {"kind": "only", "ambiguous": [4]}),
            # "if": is the profile unlocked always, or only for films rated 18?
            "ambiguity2": ({"replace": {5: "WHEN a parent enters the correct PIN, THE Streaming Service SHALL unlock the child profile and record the event if the film is rated 18."}},
                           {"kind": "if", "ambiguous": [5]}),
        },
    },
    "claims": {
        "format": "openspec",
        "intro": "Policy holders file insurance claims online; small claims are paid automatically.",
        "rules": [
            ("Filing", "Covered damage", "WHEN a policy holder files a claim AND the damage is covered by the policy THEN the system registers the claim"),
            ("Filing", "Damage not covered", "WHEN a policy holder files a claim AND the damage is not covered by the policy THEN the system rejects the claim and explains why"),
            ("Payment", "Small claim", "WHEN a registered claim is below 1000 euros AND it matches no fraud pattern THEN the system pays the claim automatically"),
            ("Payment", "Large claim", "WHEN a registered claim is 1000 euros or more AND it matches no fraud pattern THEN the system assigns the claim to an assessor"),
            ("Fraud", "Fraud suspicion", "WHEN a claim matches a fraud pattern THEN the system assigns the claim to the fraud team"),
        ],
        "variants": {
            "overlap": ({"add": ("Payment", "Unpaid premiums", "WHEN the policy has unpaid premiums THEN the system pays no claim")},
                        {"conflicts": [[3, 6]]}),
            # "if": is every small claim paid, or only those without a fraud pattern?
            "ambiguity1": ({"replace": {3: ("Payment", "Small claim", "WHEN a registered claim is below 1000 euros THEN the system pays the claim automatically and sends a receipt if the claim matches no fraud pattern")}},
                           {"kind": "if", "ambiguous": [3]}),
            # scope: not covered or (lapsed and late), or (not covered or lapsed) and late?
            "ambiguity2": ({"replace": {2: ("Filing", "Damage not covered", "WHEN a policy holder files a claim AND the damage is not covered or the policy has lapsed and the claim is filed late THEN the system rejects the claim and explains why")}},
                           {"kind": "and/or", "ambiguous": [2], "allowed": [[1, 2]]}),
        },
    },
    "gym": {
        "format": "ears",
        "intro": "As a gym member, I want to enter the gym and book classes with my card, so that I can train when I want.",
        "rules": [
            "WHEN a member scans the card AND the membership is active, THE Gym System SHALL open the entrance gate.",
            "WHEN a member scans the card AND the membership has expired, THE Gym System SHALL keep the gate closed and show a renewal message.",
            "WHEN a member books a class AND the class has free places, THE Gym System SHALL confirm the booking.",
            "WHEN a member books a class AND the class is full, THE Gym System SHALL put the member on the waiting list.",
            "WHEN a member cancels a booking at least 2 hours before the class, THE Gym System SHALL give the place to the first member on the waiting list.",
        ],
        "variants": {
            "direct": ({"add": "WHEN a member books a class, THE Gym System SHALL NOT put anyone on a waiting list."},
                       {"conflicts": [[4, 6]]}),
            # "only": must every booking with free places be confirmed, or are others merely refused?
            "ambiguity1": ({"replace": {3: "WHEN a member books a class, THE Gym System SHALL confirm the booking only if the class has free places."}},
                           {"kind": "only", "ambiguous": [3]}),
            # boundary: are 2 and 24 hours "between 2 and 24 hours"?
            "ambiguity2": ({"replace": {5: "WHEN a member cancels a booking between 2 and 24 hours before the class, THE Gym System SHALL give the place to the first member on the waiting list."}},
                           {"kind": "boundary", "ambiguous": [5]}),
        },
    },
    "moderation": {
        "format": "openspec",
        "intro": "Users post comments; comments that look offensive are reviewed by a moderator.",
        "rules": [
            ("Posting", "Clean comment", "WHEN a user posts a comment AND the comment contains no blocked word THEN the system publishes the comment"),
            ("Posting", "Blocked word", "WHEN a user posts a comment AND the comment contains a blocked word THEN the system holds the comment for review"),
            ("Reports", "Reported comment", "WHEN a comment receives its third report THEN the system hides the comment and queues it for review"),
            ("Review", "Approved", "WHEN a moderator approves a comment THEN the system publishes the comment"),
            ("Review", "Rejected", "WHEN a moderator rejects a comment THEN the system deletes the comment and notifies the author"),
        ],
        "variants": {
            "direct": ({"add": ("Review", "Quiet rejection", "WHEN a moderator rejects a comment THEN the system notifies nobody")},
                       {"conflicts": [[5, 6]]}),
            # scope: blocked word or (link and new user), or (blocked word or link) and new user?
            "ambiguity1": ({"replace": {2: ("Posting", "Blocked word", "WHEN a user posts a comment AND the comment contains a blocked word or a link and the user is new THEN the system holds the comment for review")}},
                           {"kind": "and/or", "ambiguous": [2], "allowed": [[1, 2]]}),
            # boundary: exactly three reports, or three or more?
            "ambiguity2": ({"replace": {3: ("Reports", "Reported comment", "WHEN a comment has been reported three times THEN the system hides the comment and queues it for review")}},
                           {"kind": "boundary", "ambiguous": [3]}),
        },
    },
}

# The fourth set (eval4), written on 2026-11-18 after E8 and before steps 17
# (events written as states) and 18 (a second reader) were designed. Like
# eval3, with events in every spec, and with counted events ("for the third
# time"), the kind that E8 showed being written as states.
SPECS4 = {
    "elevator": {
        "format": "ears",
        "intro": "As a building resident, I want the elevator to answer calls and to move safely, so that I can reach my floor.",
        "rules": [
            "WHEN a passenger presses a call button AND the elevator is idle, THE Elevator Controller SHALL close the doors and move the elevator to the calling floor.",
            "WHEN the door sensor detects an obstruction, THE Elevator Controller SHALL open the doors.",
            "WHEN a passenger presses the door-open button AND the elevator is stopped at a floor, THE Elevator Controller SHALL open the doors.",
            "WHEN a passenger presses the alarm button, THE Elevator Controller SHALL connect the cabin to the service line.",
            "WHEN the doors fail to close for the third time in a row, THE Elevator Controller SHALL take the elevator out of service and notify the maintenance team.",
        ],
        "variants": {
            "direct": ({"add": "WHEN the door sensor detects an obstruction, THE Elevator Controller SHALL keep the doors closed."},
                       {"conflicts": [[2, 6]]}),
            # "if": is the cabin always connected, or only when the power has failed?
            "ambiguity1": ({"replace": {4: "WHEN a passenger presses the alarm button, THE Elevator Controller SHALL connect the cabin to the service line and switch on the emergency light if the power has failed."}},
                           {"kind": "if", "ambiguous": [4]}),
            # scope: (idle or parked) and fire mode off, or idle or (parked and fire mode off)?
            "ambiguity2": ({"replace": {1: "WHEN a passenger presses a call button AND the elevator is idle or parked and the fire service mode is off, THE Elevator Controller SHALL close the doors and move the elevator to the calling floor."}},
                           {"kind": "and/or", "ambiguous": [1]}),
        },
    },
    "lockers": {
        "format": "openspec",
        "intro": "Couriers leave parcels in lockers; recipients open their compartment with a pickup code.",
        "rules": [
            ("Delivery", "Free compartment", "WHEN a courier scans a parcel AND a compartment of the right size is free THEN the system opens that compartment and sends a pickup code to the recipient"),
            ("Delivery", "Locker full", "WHEN a courier scans a parcel AND no compartment of the right size is free THEN the system shows the courier the nearest locker with space"),
            ("Pickup", "Correct code", "WHEN a recipient enters a correct pickup code THEN the system opens the compartment of the parcel"),
            ("Pickup", "Wrong code", "WHEN a recipient enters a wrong pickup code for the third time THEN the system locks the keypad for ten minutes and alerts the recipient"),
            ("Expiry", "Not collected", "WHEN a parcel has been in its compartment for more than 72 hours THEN the system sends a last reminder to the recipient"),
        ],
        "variants": {
            "overlap": ({"add": ("Maintenance", "Maintenance mode", "WHEN the locker is in maintenance mode THEN the system opens no compartment")},
                        {"conflicts": [[1, 6], [3, 6]]}),
            # boundary: is a parcel at exactly 72 hours "after 72 hours"?
            "ambiguity1": ({"replace": {5: ("Expiry", "Not collected", "WHEN a parcel is still in its compartment after 72 hours THEN the system sends a last reminder to the recipient")}},
                           {"kind": "boundary", "ambiguous": [5]}),
            # "only": must a correct code open the compartment, or is a wrong one merely refused?
            "ambiguity2": ({"replace": {3: ("Pickup", "Correct code", "WHEN a recipient enters a pickup code THEN the system opens the compartment of the parcel only if the code is correct")}},
                           {"kind": "only", "ambiguous": [3]}),
        },
    },
    "irrigation": {
        "format": "ears",
        "intro": "As a gardener, I want the garden watered automatically, so that the plants get enough water without waste.",
        "rules": [
            "WHEN the schedule starts a watering cycle AND the soil is dry AND no rain is forecast, THE Irrigation Controller SHALL open the water valve.",
            "WHEN the schedule starts a watering cycle AND rain is forecast, THE Irrigation Controller SHALL keep the water valve closed and log the skipped cycle.",
            "WHEN the flow sensor reports a leak, THE Irrigation Controller SHALL close the water valve and alert the gardener.",
            "WHEN the gardener presses the pause button, THE Irrigation Controller SHALL suspend the schedule for 24 hours.",
            "WHEN the soil sensor fails to answer for the third time in a row, THE Irrigation Controller SHALL switch to the fixed backup schedule.",
        ],
        "variants": {
            "direct": ({"add": "WHEN the flow sensor reports a leak, THE Irrigation Controller SHALL keep the water valve open."},
                       {"conflicts": [[3, 6]]}),
            # scope: (dry or hot) and no rain, or dry or (hot and no rain)?
            "ambiguity1": ({"replace": {1: "WHEN the schedule starts a watering cycle AND the soil is dry or the temperature is above 30 degrees and no rain is forecast, THE Irrigation Controller SHALL open the water valve."}},
                           {"kind": "and/or", "ambiguous": [1], "allowed": [[1, 2]]}),
            # "if": is the valve always closed, or only when notifications are on?
            "ambiguity2": ({"replace": {3: "WHEN the flow sensor reports a leak, THE Irrigation Controller SHALL close the water valve and alert the gardener if notifications are switched on."}},
                           {"kind": "if", "ambiguous": [3]}),
        },
    },
    "attendance": {
        "format": "openspec",
        "intro": "Students check in at school with a card; parents are told about absences.",
        "rules": [
            ("Check-in", "On time", "WHEN a student scans the card AND it is before 8:00 THEN the system records the student as present"),
            ("Check-in", "Late", "WHEN a student scans the card AND it is 8:00 or later THEN the system records the student as late"),
            ("Absence", "Missing student", "WHEN the first lesson ends AND a student has not scanned the card AND no illness has been reported for the student THEN the system records the student as absent and sends a message to the parents"),
            ("Absence", "Illness", "WHEN a parent reports an illness THEN the system records the student as excused"),
            ("Late arrivals", "Third late arrival", "WHEN a student is recorded as late for the third time in a term THEN the system asks the class teacher to call the parents"),
        ],
        "variants": {
            "overlap": ({"add": ("Trips", "School trip", "WHEN the class of a student is on a school trip THEN the system records no student of that class as absent")},
                        {"conflicts": [[3, 6]]}),
            # boundary: is a scan at exactly 8:00 "after 8:00"?
            "ambiguity1": ({"replace": {2: ("Check-in", "Late", "WHEN a student scans the card after 8:00 THEN the system records the student as late")}},
                           {"kind": "boundary", "ambiguous": [2]}),
            # "if": is the student always recorded absent, or only without an illness report?
            "ambiguity2": ({"replace": {3: ("Absence", "Missing student", "WHEN the first lesson ends AND a student has not scanned the card THEN the system records the student as absent and sends a message to the parents if no illness has been reported")}},
                           {"kind": "if", "ambiguous": [3], "allowed": [[3, 4]]}),
        },
    },
    "printing": {
        "format": "ears",
        "intro": "As an office worker, I want my print jobs handled reliably, so that I get my pages quickly.",
        "rules": [
            "WHEN a user sends a print job AND the printer is ready, THE Print Server SHALL add the job to the queue.",
            "WHEN a user sends a print job AND the printer is offline, THE Print Server SHALL hold the job and notify the user.",
            "WHEN a user sends a print job of more than 100 pages, THE Print Server SHALL show the user a warning about paper use.",
            "WHEN the printer runs out of paper, THE Print Server SHALL pause the queue and alert the office manager.",
            "WHEN the printer jams for the third time in one day, THE Print Server SHALL take the printer offline and call the service technician.",
        ],
        "variants": {
            "overlap": ({"add": "WHILE the page quota of a user is used up, THE Print Server SHALL NOT add jobs of that user to the queue."},
                        {"conflicts": [[1, 6]]}),
            # boundary: exactly three jams, or three or more?
            "ambiguity1": ({"replace": {5: "WHEN the printer has jammed three times in one day, THE Print Server SHALL take the printer offline and call the service technician."}},
                           {"kind": "boundary", "ambiguous": [5]}),
            # "only": must every job be queued when the printer is ready, or are others merely not queued?
            "ambiguity2": ({"replace": {1: "WHEN a user sends a print job, THE Print Server SHALL add the job to the queue only if the printer is ready."}},
                           {"kind": "only", "ambiguous": [1]}),
        },
    },
    "delivery": {
        "format": "openspec",
        "intro": "Customers order food from restaurants; couriers deliver the orders.",
        "rules": [
            ("Ordering", "Restaurant open", "WHEN a customer places an order AND the restaurant is open AND the address is inside the delivery area THEN the system sends the order to the restaurant"),
            ("Ordering", "Cannot deliver", "WHEN a customer places an order AND the restaurant is closed or the address is outside the delivery area THEN the system rejects the order and suggests other restaurants"),
            ("Dispatch", "Order ready", "WHEN the restaurant marks an order as ready THEN the system assigns the nearest free courier to the order"),
            ("Cancelling", "Customer cancels", "WHEN a customer cancels an order before the restaurant marks it as ready THEN the system refunds the customer and informs the restaurant"),
            ("Delivery", "Second failed attempt", "WHEN a courier fails to deliver an order for the second time THEN the system returns the order to the restaurant and notifies the customer"),
        ],
        "variants": {
            "direct": ({"add": ("Dispatch", "Collection only", "WHEN the restaurant marks an order as ready THEN the system assigns no courier to the order")},
                       {"conflicts": [[3, 6]]}),
            # "only": must every such order be sent, or are others merely not sent?
            "ambiguity1": ({"replace": {1: ("Ordering", "Restaurant open", "WHEN a customer places an order THEN the system sends the order to the restaurant only if the restaurant is open and the address is inside the delivery area")}},
                           {"kind": "only", "ambiguous": [1]}),
            # scope: (closed or outside) and not for pickup, or closed or (outside and not for pickup)?
            "ambiguity2": ({"replace": {2: ("Ordering", "Cannot deliver", "WHEN a customer places an order AND the restaurant is closed or the address is outside the delivery area and the order is not for pickup THEN the system rejects the order and suggests other restaurants")}},
                           {"kind": "and/or", "ambiguous": [2]}),
        },
    },
}

# The fifth set (eval5), written on 2026-11-18 after E9 and before steps 19
# (delete_property) and 20 (failures as events) were changed. Its clean specs
# have counted failures whose outcome clashes with another event's ("the PIN
# check fails for the third time": block; "the cardholder unblocks the card":
# unblock), which eval4 lacked; two conflicts are "remove" against "keep", the
# pattern of delete_property.
SPECS5 = {
    "cards": {
        "format": "ears",
        "intro": "As a cardholder, I want my bank card to work in shops and to be protected when something goes wrong, so that my money is safe.",
        "rules": [
            "WHEN a cardholder pays with the card AND the card is not blocked AND the account has enough funds, THE Card System SHALL approve the payment.",
            "WHEN a cardholder pays with the card AND the account does not have enough funds, THE Card System SHALL decline the payment.",
            "WHEN a PIN check fails for the third time in a row, THE Card System SHALL block the card.",
            "WHEN the cardholder unblocks the card in the banking app, THE Card System SHALL unblock the card.",
            "WHEN a payment is made abroad, THE Card System SHALL send a notification to the cardholder.",
        ],
        "variants": {
            "direct": ({"add": "WHEN a cardholder pays with the card AND the account has enough funds, THE Card System SHALL decline the payment."},
                       {"conflicts": [[1, 6]]}),
            # boundary: is a payment of exactly 500 euros "within the limit"?
            "ambiguity1": ({"replace": {1: "WHEN a cardholder pays with the card AND the card is not blocked AND the account has enough funds AND the payment is within the daily limit of 500 euros, THE Card System SHALL approve the payment."}},
                           {"kind": "boundary", "ambiguous": [1]}),
            # "only": must a confirmed request unblock the card, or are others merely refused?
            "ambiguity2": ({"replace": {4: "WHEN the cardholder asks to unblock the card in the banking app, THE Card System SHALL unblock the card only if the cardholder confirms with a fingerprint."}},
                           {"kind": "only", "ambiguous": [4]}),
        },
    },
    "messages": {
        "format": "openspec",
        "intro": "Members of a team chat send messages to channels.",
        "rules": [
            ("Sending", "Message sent", "WHEN a member sends a message THEN the system delivers the message to the channel"),
            ("Editing", "Message edited", "WHEN a member edits a message THEN the system shows the new text and marks the message as edited"),
            ("Deleting", "Message deleted", "WHEN a member deletes a message THEN the system removes the message"),
            ("Delivery", "Delivery failed", "WHEN the delivery of a message fails for the third time THEN the system marks the message as failed and stops retrying"),
            ("Delivery", "Manual retry", "WHEN a member presses retry on a failed message THEN the system tries again to deliver the message"),
        ],
        "variants": {
            "direct": ({"add": ("Records", None, "The system SHALL keep every message in the archive for five years.")},
                       {"conflicts": [[3, 6]]}),
            # "if": is the new text always shown, or only for messages older than one hour?
            "ambiguity1": ({"replace": {2: ("Editing", "Message edited", "WHEN a member edits a message THEN the system shows the new text and notifies the channel if the message is older than one hour")}},
                           {"kind": "if", "ambiguous": [2]}),
            # scope: (open or admin) and not muted, or open or (admin and not muted)?
            "ambiguity2": ({"replace": {1: ("Sending", "Message sent", "WHEN a member sends a message AND the channel is open or the member is an admin and the member is not muted THEN the system delivers the message to the channel")}},
                           {"kind": "and/or", "ambiguous": [1]}),
        },
    },
    "hotel": {
        "format": "ears",
        "intro": "As a hotel guest, I want to check in at a kiosk and open my room with a key card, so that I do not have to wait at the desk.",
        "rules": [
            "WHEN a guest scans a booking code at the kiosk AND the room is ready, THE Hotel System SHALL issue a key card for the room.",
            "WHEN a guest scans a booking code at the kiosk AND the room is not ready, THE Hotel System SHALL show the time at which the room will be ready.",
            "WHEN a key card is held to a door lock AND the card is valid for the room, THE Hotel System SHALL unlock the door.",
            "WHEN a key card is rejected by a door lock for the third time in a row, THE Hotel System SHALL alert the front desk.",
            "WHEN a guest checks out, THE Hotel System SHALL deactivate the guest's key cards.",
        ],
        "variants": {
            "overlap": ({"add": "WHILE a room is blocked for maintenance, THE Hotel System SHALL NOT issue key cards for the room."},
                        {"conflicts": [[1, 6]]}),
            # boundary: exactly three rejections, or three or more; and is 60 minutes "within an hour"?
            "ambiguity1": ({"replace": {4: "WHEN a key card is rejected by a door lock three times within an hour, THE Hotel System SHALL alert the front desk."}},
                           {"kind": "boundary", "ambiguous": [4]}),
            # "if": are the cards always deactivated, or only when the guest asked for the bill?
            "ambiguity2": ({"replace": {5: "WHEN a guest checks out, THE Hotel System SHALL deactivate the guest's key cards and send the bill by email if the guest asked for it."}},
                           {"kind": "if", "ambiguous": [5]}),
        },
    },
    "backup": {
        "format": "openspec",
        "intro": "A backup service copies the files of each laptop to a server every night.",
        "rules": [
            ("Nightly backup", "Laptop online", "WHEN the nightly backup starts AND the laptop is online THEN the system copies the changed files to the server"),
            ("Nightly backup", "Laptop offline", "WHEN the nightly backup starts AND the laptop is offline THEN the system skips the laptop and records the skip"),
            ("Failures", "Third failure", "WHEN the backup of a laptop fails for the third time in a row THEN the system marks the laptop as unprotected and emails its owner"),
            ("Failures", "Successful backup", "WHEN the backup of a laptop succeeds THEN the system marks the laptop as protected"),
            ("Retention", "Old copies", "WHEN a backup copy is older than one year THEN the system deletes the copy"),
        ],
        "variants": {
            "overlap": ({"add": ("Legal hold", "Legal hold", "WHEN a laptop is under legal hold THEN the system keeps every backup copy of the laptop")},
                        {"conflicts": [[5, 6]]}),
            # boundary: exactly one year, or one year or more?
            "ambiguity1": ({"replace": {5: ("Retention", "Old copies", "WHEN a backup copy has been stored for one year THEN the system deletes the copy")}},
                           {"kind": "boundary", "ambiguous": [5]}),
            # "only": must an online laptop be copied, or are offline ones merely skipped?
            "ambiguity2": ({"replace": {1: ("Nightly backup", "Laptop online", "WHEN the nightly backup starts THEN the system copies the changed files of a laptop to the server only if the laptop is online")}},
                           {"kind": "only", "ambiguous": [1]}),
        },
    },
    "oven": {
        "format": "ears",
        "intro": "As a cook, I want the oven to heat safely and to be controlled from my phone, so that I can cook without worry.",
        "rules": [
            "WHEN the cook starts a program AND the oven door is closed, THE Oven Controller SHALL heat the oven to the program temperature.",
            "WHEN the oven door is opened during a program, THE Oven Controller SHALL pause the heating.",
            "WHEN the temperature sensor fails to respond for the third time in a row, THE Oven Controller SHALL show an error and notify the cook.",
            "WHEN the cook presses boost in the phone app, THE Oven Controller SHALL switch the heating on at full power.",
            "WHEN the program time is over, THE Oven Controller SHALL sound a signal.",
        ],
        "variants": {
            "direct": ({"add": "WHEN the oven door is opened during a program, THE Oven Controller SHALL keep heating at the program temperature."},
                       {"conflicts": [[2, 6]]}),
            # scope: (closed and lock off) or phone, or closed and (lock off or phone)?
            "ambiguity1": ({"replace": {1: "WHEN the cook starts a program AND the oven door is closed and the child lock is off or the program was started from the phone app, THE Oven Controller SHALL heat the oven to the program temperature."}},
                           {"kind": "and/or", "ambiguous": [1], "allowed": [[1, 2]]}),
            # "if": is the heating always paused, or only when the light setting is on?
            "ambiguity2": ({"replace": {2: "WHEN the oven door is opened during a program, THE Oven Controller SHALL pause the heating and switch on the oven light if the light setting is on."}},
                           {"kind": "if", "ambiguous": [2]}),
        },
    },
    "polls": {
        "format": "openspec",
        "intro": "Members vote in online polls; the results are published when a poll closes.",
        "rules": [
            ("Voting", "Valid vote", "WHEN a member casts a vote AND the poll is open AND the member has not voted yet THEN the system counts the vote"),
            ("Voting", "Second vote", "WHEN a member casts a vote AND the member has already voted THEN the system rejects the vote"),
            ("Voting", "Late vote", "WHEN a member casts a vote AND the poll is closed THEN the system rejects the vote"),
            ("Closing", "Poll closed", "WHEN the organizer closes the poll THEN the system publishes the results"),
            ("Integrity", "Check failed", "WHEN the result check fails for the second time THEN the system hides the results and alerts the organizer"),
        ],
        "variants": {
            "overlap": ({"add": ("Membership", "Suspended member", "WHEN a member is suspended THEN the system counts no vote of the member")},
                        {"conflicts": [[1, 6]]}),
            # "only": must the results be published with ten voters, or are others merely not published?
            "ambiguity1": ({"replace": {4: ("Closing", "Poll closed", "WHEN the organizer closes the poll THEN the system publishes the results only if at least ten members voted")}},
                           {"kind": "only", "ambiguous": [4]}),
            # scope: (voted or closed) and not organizer, or voted or (closed and not organizer)?
            "ambiguity2": ({"replace": {2: ("Voting", "Second vote", "WHEN a member casts a vote AND the member has already voted or the poll is closed and the member is not the organizer THEN the system rejects the vote")}},
                           {"kind": "and/or", "ambiguous": [2]}),
        },
    },
}

# The sixth set (eval6), written on 2026-11-19 after E10 and before step 21
# (states read as events) was changed. Four of its planted conflicts pair a
# rule whose WHEN part is a state ("WHEN the station is out of order") with a
# rule that reacts to an event; one is "remove" against "keep" again.
SPECS6 = {
    "charging": {
        "format": "ears",
        "intro": "As an electric car driver, I want to charge at public stations with my app, so that I can pay without a card.",
        "rules": [
            "WHEN a driver plugs in a car AND the driver's account is active, THE Charging System SHALL start charging.",
            "WHEN a driver plugs in a car AND the driver's account is suspended, THE Charging System SHALL refuse to charge and show the reason on the display.",
            "WHEN the battery reaches the charge limit set by the driver, THE Charging System SHALL stop charging.",
            "WHEN the driver presses stop in the app, THE Charging System SHALL stop charging and unlock the cable.",
            "WHEN the station loses its network connection for the second time in an hour, THE Charging System SHALL switch to offline mode.",
        ],
        "variants": {
            "overlap": ({"add": "WHEN the station is out of order, THE Charging System SHALL NOT start charging."},
                        {"conflicts": [[1, 6]]}),
            # boundary: exactly twice, or twice or more; and is 60 minutes "within an hour"?
            "ambiguity1": ({"replace": {5: "WHEN the station loses its network connection twice within an hour, THE Charging System SHALL switch to offline mode."}},
                           {"kind": "boundary", "ambiguous": [5]}),
            # "only": does it cover the unlocking, or stopping and unlocking?
            "ambiguity2": ({"replace": {4: "WHEN the driver presses stop in the app, THE Charging System SHALL stop charging and unlock the cable only if the driver is next to the car."}},
                           {"kind": "only", "ambiguous": [4]}),
        },
    },
    "bikes": {
        "format": "openspec",
        "intro": "Riders rent bikes from docking stations with a phone app.",
        "rules": [
            ("Renting", "Bike available", "WHEN a rider scans a bike AND the rider has no unpaid rides THEN the system unlocks the bike"),
            ("Renting", "Unpaid rides", "WHEN a rider scans a bike AND the rider has an unpaid ride THEN the system keeps the bike locked and asks for payment"),
            ("Returning", "Bike docked", "WHEN a rider docks a bike THEN the system ends the ride and charges the rider"),
            ("Maintenance", "Fault report", "WHEN a bike is reported as broken for the second time THEN the system blocks the bike for rentals"),
            ("Maintenance", "Repair done", "WHEN a mechanic marks a bike as repaired THEN the system makes the bike available for rentals"),
        ],
        "variants": {
            "direct": ({"add": ("Promotions", "Free returns", "WHEN a rider docks a bike THEN the system charges the rider nothing")},
                       {"conflicts": [[3, 6]]}),
            # scope: (second report or brakes fail) and not under repair, or second report or (brakes fail and not under repair)?
            "ambiguity1": ({"replace": {4: ("Maintenance", "Fault report", "WHEN a bike is reported as broken for the second time or its brakes fail a check and it is not under repair THEN the system blocks the bike for rentals")}},
                           {"kind": "and/or", "ambiguous": [4]}),
            # "if": is the ride always ended, or only when it lasted more than 30 minutes?
            "ambiguity2": ({"replace": {3: ("Returning", "Bike docked", "WHEN a rider docks a bike THEN the system ends the ride and charges the rider if the ride lasted more than 30 minutes")}},
                           {"kind": "if", "ambiguous": [3]}),
        },
    },
    "tickets": {
        "format": "ears",
        "intro": "As a concert fan, I want to buy tickets online and enter the venue with my phone, so that I do not need paper tickets.",
        "rules": [
            "WHEN a fan buys a ticket AND seats are left, THE Ticket System SHALL issue an e-ticket.",
            "WHEN a fan buys a ticket AND no seats are left, THE Ticket System SHALL put the fan on the waiting list.",
            "WHEN a fan scans an e-ticket at the entrance AND the e-ticket is valid, THE Ticket System SHALL open the gate.",
            "WHEN a fan returns a ticket, THE Ticket System SHALL refund the price and offer the seat to the waiting list.",
            "WHEN an e-ticket is scanned for the third time in a minute, THE Ticket System SHALL alert security.",
        ],
        "variants": {
            "overlap": ({"add": "WHEN the venue is at full capacity, THE Ticket System SHALL keep the entrance gates closed."},
                        {"conflicts": [[3, 6]]}),
            # boundary: is a return exactly 48 hours before "up to 48 hours before"?
            "ambiguity1": ({"replace": {4: "WHEN a fan returns a ticket up to 48 hours before the concert, THE Ticket System SHALL refund the price and offer the seat to the waiting list."}},
                           {"kind": "boundary", "ambiguous": [4]}),
            # "if": is the e-ticket always issued, or only with the premium package?
            "ambiguity2": ({"replace": {1: "WHEN a fan buys a ticket AND seats are left, THE Ticket System SHALL issue an e-ticket and add a parking pass if the fan chose the premium package."}},
                           {"kind": "if", "ambiguous": [1]}),
        },
    },
    "warehouse": {
        "format": "openspec",
        "intro": "A warehouse system stores incoming goods and ships customer orders.",
        "rules": [
            ("Receiving", "Delivery accepted", "WHEN a truck delivers goods AND the goods match the purchase order THEN the system adds the goods to the stock"),
            ("Receiving", "Delivery refused", "WHEN a truck delivers goods AND the goods do not match the purchase order THEN the system refuses the delivery"),
            ("Shipping", "Order shipped", "WHEN a customer order is ready AND the shipping address is known THEN the system ships the order"),
            ("Stock", "Low stock", "WHEN the stock of an item falls below its minimum THEN the system orders more of the item"),
            ("Stock", "Count mismatch", "WHEN the stock count of an item differs from the records for the third time THEN the system blocks the item for shipping"),
        ],
        "variants": {
            "overlap": ({"add": ("Holidays", "Warehouse closed", "WHEN the warehouse is closed for a holiday THEN the system ships no orders")},
                        {"conflicts": [[3, 6]]}),
            # "only": must every ready order with an address be shipped, or are others merely held?
            "ambiguity1": ({"replace": {3: ("Shipping", "Order shipped", "WHEN a customer order is ready THEN the system ships the order only if the shipping address is known")}},
                           {"kind": "only", "ambiguous": [3]}),
            # scope: (mismatch or damaged) and not trusted, or mismatch or (damaged and not trusted)?
            "ambiguity2": ({"replace": {2: ("Receiving", "Delivery refused", "WHEN a truck delivers goods AND the goods do not match the purchase order or are damaged and the supplier is not trusted THEN the system refuses the delivery")}},
                           {"kind": "and/or", "ambiguous": [2], "allowed": [[1, 2]]}),
        },
    },
    "auctions": {
        "format": "ears",
        "intro": "As a seller, I want to auction items online, so that buyers can bid against each other.",
        "rules": [
            "WHEN a buyer places a bid AND the bid is higher than the current price AND the auction is running, THE Auction System SHALL accept the bid.",
            "WHEN a buyer places a bid AND the bid is not higher than the current price, THE Auction System SHALL reject the bid.",
            "WHEN the auction time runs out AND there is at least one bid, THE Auction System SHALL sell the item to the highest bidder.",
            "WHEN a seller withdraws an item, THE Auction System SHALL delete the listing and notify the bidders.",
            "WHEN a payment of a buyer fails for the second time, THE Auction System SHALL block the buyer from bidding.",
        ],
        "variants": {
            "direct": ({"add": "THE Auction System SHALL keep every listing for seven years for tax audits."},
                       {"conflicts": [[4, 6]]}),
            # "if": is the listing always deleted, or only when bids were placed?
            "ambiguity1": ({"replace": {4: "WHEN a seller withdraws an item, THE Auction System SHALL delete the listing and charge the seller a fee if bids were placed."}},
                           {"kind": "if", "ambiguous": [4]}),
            # "only": must the item be sold when the reserve is reached, or merely not otherwise?
            "ambiguity2": ({"replace": {3: "WHEN the auction time runs out, THE Auction System SHALL sell the item to the highest bidder only if the reserve price was reached."}},
                           {"kind": "only", "ambiguous": [3]}),
        },
    },
    "carwash": {
        "format": "openspec",
        "intro": "Customers pay at a terminal and drive their car through an automatic car wash.",
        "rules": [
            ("Payment", "Paid", "WHEN a customer pays at the terminal AND the wash is free THEN the system opens the entry gate"),
            ("Payment", "Busy", "WHEN a customer pays at the terminal AND another car is being washed THEN the system shows the waiting time"),
            ("Washing", "Start", "WHEN a car is in position AND the entry gate is closed THEN the system starts the selected program"),
            ("Safety", "Emergency stop", "WHEN someone presses the emergency button THEN the system stops all brushes and opens the exit gate"),
            ("Safety", "Sensor fault", "WHEN the position sensor fails for the third time in a day THEN the system closes the wash and calls a technician"),
        ],
        "variants": {
            "overlap": ({"add": ("Weather", "Frost", "WHEN the outside temperature is below zero THEN the system starts no program")},
                        {"conflicts": [[3, 6]]}),
            # boundary: exactly three failures, or three or more?
            "ambiguity1": ({"replace": {5: ("Safety", "Sensor fault", "WHEN the position sensor has failed three times in a day THEN the system closes the wash and calls a technician")}},
                           {"kind": "boundary", "ambiguous": [5]}),
            # scope: (free or subscription) and not too high, or free or (subscription and not too high)?
            "ambiguity2": ({"replace": {1: ("Payment", "Paid", "WHEN a customer pays at the terminal AND the wash is free or the customer has a subscription and the car is not too high THEN the system opens the entry gate")}},
                           {"kind": "and/or", "ambiguous": [1]}),
        },
    },
}

# Folder -> the specs written into it.
# The seventh set (eval7), written on 2026-11-19 after E11 and before steps 23
# ("remove" against "keep") and 24 (fewer flags from the second reader) were
# changed. Three planted conflicts are "remove" against "keep", each worded
# differently; two clean specs remove one thing and keep another, which must
# not clash.
SPECS7 = {
    "photos": {
        "format": "openspec",
        "intro": "Users upload photos to albums and share them with friends.",
        "rules": [
            ("Upload", "Photo uploaded", "WHEN a user uploads a photo AND the photo is smaller than 20 MB THEN the system adds the photo to the album"),
            ("Upload", "Photo too large", "WHEN a user uploads a photo AND the photo is 20 MB or larger THEN the system rejects the photo"),
            ("Sharing", "Album shared", "WHEN a user shares an album with a friend THEN the system sends the friend a link"),
            ("Deleting", "Photo deleted", "WHEN a user deletes a photo THEN the system erases the photo"),
            ("Logging", "Upload log", "WHEN a user uploads a photo THEN the system writes an entry to the upload log and keeps the entry for one year"),
        ],
        "variants": {
            "direct": ({"add": ("Legal", None, "The system SHALL keep every photo for two years.")},
                       {"conflicts": [[4, 6]]}),
            # "only": must the link be sent to friends with an account, or are others merely not sent one?
            "ambiguity1": ({"replace": {3: ("Sharing", "Album shared", "WHEN a user shares an album with a friend THEN the system sends the friend a link only if the friend has an account")}},
                           {"kind": "only", "ambiguous": [3]}),
            # boundary: is a photo of exactly 20 MB "up to 20 MB"?
            "ambiguity2": ({"replace": {1: ("Upload", "Photo uploaded", "WHEN a user uploads a photo of up to 20 MB THEN the system adds the photo to the album")}},
                           {"kind": "boundary", "ambiguous": [1], "allowed": [[1, 2]]}),
        },
    },
    "taxi": {
        "format": "ears",
        "intro": "As a passenger, I want to order a taxi from my phone, so that I get a ride quickly.",
        "rules": [
            "WHEN a passenger requests a ride AND a driver is nearby, THE Taxi System SHALL assign the nearest driver.",
            "WHEN a passenger requests a ride AND no driver is nearby, THE Taxi System SHALL tell the passenger the expected waiting time.",
            "WHEN a driver accepts a ride, THE Taxi System SHALL send the driver's position to the passenger.",
            "WHEN a passenger cancels a ride after the driver has arrived, THE Taxi System SHALL charge a cancellation fee.",
            "WHEN a ride ends, THE Taxi System SHALL charge the fare and ask the passenger for a rating.",
        ],
        "variants": {
            "overlap": ({"add": "WHILE a passenger has an unpaid fare, THE Taxi System SHALL NOT assign drivers to the passenger."},
                        {"conflicts": [[1, 6]]}),
            # "if": is the fare always charged, or only for rides longer than ten minutes?
            "ambiguity1": ({"replace": {5: "WHEN a ride ends, THE Taxi System SHALL charge the fare and ask the passenger for a rating if the ride took longer than ten minutes."}},
                           {"kind": "if", "ambiguous": [5]}),
            # scope: (arrived or five minutes) and not premium, or arrived or (five minutes and not premium)?
            "ambiguity2": ({"replace": {4: "WHEN a passenger cancels a ride after the driver has arrived or after five minutes and the passenger is not a premium member, THE Taxi System SHALL charge a cancellation fee."}},
                           {"kind": "and/or", "ambiguous": [4]}),
        },
    },
    "lab": {
        "format": "openspec",
        "intro": "A laboratory system tracks blood samples from arrival to result.",
        "rules": [
            ("Arrival", "Sample registered", "WHEN a sample arrives AND its label is readable THEN the system registers the sample"),
            ("Arrival", "Unreadable label", "WHEN a sample arrives AND its label is not readable THEN the system rejects the sample and asks for a new one"),
            ("Testing", "Result ready", "WHEN a test is finished THEN the system sends the result to the doctor"),
            ("Testing", "Critical value", "WHEN a test result is below 50 or above 300 THEN the system calls the doctor immediately"),
            ("Disposal", "Sample disposal", "WHEN a sample has been tested THEN the system disposes of the sample"),
        ],
        "variants": {
            "direct": ({"add": ("Archive", None, "The system SHALL keep every tested sample in the freezer for ten years.")},
                       {"conflicts": [[5, 6]]}),
            # boundary: are 50 and 300 inside "the normal range of 50 to 300"?
            "ambiguity1": ({"replace": {4: ("Testing", "Critical value", "WHEN a test result is outside the normal range of 50 to 300 THEN the system calls the doctor immediately")}},
                           {"kind": "boundary", "ambiguous": [4]}),
            # scope: (readable or barcode) and not damaged, or readable or (barcode and not damaged)?
            "ambiguity2": ({"replace": {1: ("Arrival", "Sample registered", "WHEN a sample arrives AND its label is readable or it has a barcode and it is not damaged THEN the system registers the sample")}},
                           {"kind": "and/or", "ambiguous": [1], "allowed": [[1, 2]]}),
        },
    },
    "canteen": {
        "format": "ears",
        "intro": "As a student, I want to pay for lunch with my card at the canteen, so that I do not need cash.",
        "rules": [
            "WHEN a student taps the card at the till AND the card balance covers the meal, THE Canteen System SHALL take the price from the balance.",
            "WHEN a student taps the card at the till AND the card balance does not cover the meal, THE Canteen System SHALL refuse the payment.",
            "WHEN a parent tops up a card, THE Canteen System SHALL add the amount to the card balance.",
            "WHEN the balance of a card falls below 5 euros, THE Canteen System SHALL send a reminder to the parent.",
            "WHEN a student leaves the school, THE Canteen System SHALL close the card account and keep the payment history for one year.",
        ],
        "variants": {
            "overlap": ({"add": "WHILE the canteen is closed for holidays, THE Canteen System SHALL refuse all payments."},
                        {"conflicts": [[1, 6]]}),
            # "if": is the amount always added, or only when it is above 50 euros?
            "ambiguity1": ({"replace": {3: "WHEN a parent tops up a card, THE Canteen System SHALL add the amount to the card balance and send a receipt if the amount is above 50 euros."}},
                           {"kind": "if", "ambiguous": [3]}),
            # "only": must a covered meal be paid, or are others merely refused?
            "ambiguity2": ({"replace": {1: "WHEN a student taps the card at the till, THE Canteen System SHALL take the price from the balance only if the balance covers the meal."}},
                           {"kind": "only", "ambiguous": [1]}),
        },
    },
    "skipass": {
        "format": "openspec",
        "intro": "Skiers pass the lift gates with a ski pass card.",
        "rules": [
            ("Gates", "Valid pass", "WHEN a skier holds a pass to a gate AND the pass is valid for today THEN the system opens the gate"),
            ("Gates", "Invalid pass", "WHEN a skier holds a pass to a gate AND the pass is not valid for today THEN the system keeps the gate closed"),
            ("Gates", "Pass sharing", "WHEN a pass is used at a second gate less than five minutes after the first THEN the system blocks the pass"),
            ("Lifts", "Wind", "WHEN the wind speed at a lift exceeds 80 km/h THEN the system stops the lift"),
            ("Accounts", "Pass lost", "WHEN a skier reports a pass as lost THEN the system deletes the pass and issues a new one"),
        ],
        "variants": {
            "direct": ({"add": ("Records", None, "The system SHALL keep every pass for the whole season.")},
                       {"conflicts": [[5, 6]]}),
            # boundary: are 60 and 80 km/h "between 60 and 80"?
            "ambiguity1": ({"replace": {4: ("Lifts", "Wind", "WHEN the wind speed at a lift is between 60 and 80 km/h THEN the system slows the lift down")}},
                           {"kind": "boundary", "ambiguous": [4]}),
            # "if": is the gate always opened, or only for season passes?
            "ambiguity2": ({"replace": {1: ("Gates", "Valid pass", "WHEN a skier holds a pass to a gate AND the pass is valid for today THEN the system opens the gate and shows the skier's photo if the pass is a season pass")}},
                           {"kind": "if", "ambiguous": [1]}),
        },
    },
    "fleet": {
        "format": "ears",
        "intro": "As an employee, I want to book company cars online, so that I can travel to customers.",
        "rules": [
            "WHEN an employee books a car AND a car is free for the requested day, THE Fleet System SHALL reserve the car.",
            "WHEN an employee books a car AND no car is free for the requested day, THE Fleet System SHALL put the booking on the waiting list.",
            "WHEN an employee returns a car, THE Fleet System SHALL record the mileage and mark the car as free.",
            "WHEN the mileage of a car passes its next service limit, THE Fleet System SHALL book the car for a service.",
            "WHEN an employee reports damage to a car, THE Fleet System SHALL mark the car as unavailable.",
        ],
        "variants": {
            "overlap": ({"add": "WHILE the driving licence of an employee is not verified, THE Fleet System SHALL NOT reserve cars for the employee."},
                        {"conflicts": [[1, 6]]}),
            # scope: (free or manager) and long trip, or free or (manager and long trip)?
            "ambiguity1": ({"replace": {1: "WHEN an employee books a car AND a car is free for the requested day or the employee is a manager and the trip is longer than 100 km, THE Fleet System SHALL reserve the car."}},
                           {"kind": "and/or", "ambiguous": [1], "allowed": [[1, 2]]}),
            # "only": must a confirmed damage make the car unavailable, or merely not otherwise?
            "ambiguity2": ({"replace": {5: "WHEN an employee reports damage to a car, THE Fleet System SHALL mark the car as unavailable only if a mechanic confirms the damage."}},
                           {"kind": "only", "ambiguous": [5]}),
        },
    },
}

# The eighth set (eval8), written on 2026-11-20 after E12 and T15 and before
# step 26 (gaps in which an event happens; conflicts searched only among rules
# that share symbols) was built. New in this set: every spec has a "gap"
# version, in which one of two complementary requirements is removed, so that
# gaps get an expected answer for the first time:
#     gaps     in the gap version: a gap must be reported in which the event
#              of this requirement happens (its other case is no longer covered)
#     covered  in the clean version: both cases of this requirement's event
#              are covered, so a gap in which that event happens is a false alarm
# One conflict is "remove" against "keep" (clinic); the others are a blanket
# prohibition, an opposite outcome on the same trigger, and three exceptions
# written as states.
SPECS8 = {
    "recycling": {
        "format": "openspec",
        "intro": "Customers return empty bottles and cans to a machine and get their deposit back.",
        "rules": [
            ("Returns", "Accepted container", "WHEN a customer inserts a container AND the barcode of the container is on the deposit list THEN the system adds the deposit to the customer's total"),
            ("Returns", "Unknown container", "WHEN a customer inserts a container AND the barcode of the container is not on the deposit list THEN the system gives the container back"),
            ("Payout", "Voucher", "WHEN a customer presses the finish button THEN the system prints a voucher for the total"),
            ("Payout", "Voucher redeemed", "WHEN a cashier scans a voucher AND the voucher has not been used THEN the system pays out the amount and marks the voucher as used"),
            ("Service", "Bin almost full", "WHEN the fill level of the bin for crushed containers exceeds 90 percent THEN the system notifies the store staff"),
        ],
        "variants": {
            "overlap": ({"add": ("Service", "Out of service", "WHEN the machine is out of service THEN the system adds no deposit to any total")},
                        {"conflicts": [[1, 6]]}),
            # boundary: at exactly 90 percent only, or from 90 percent on?
            "ambiguity1": ({"replace": {5: ("Service", "Bin almost full", "WHEN the bin for crushed containers is 90 percent full THEN the system notifies the store staff")}},
                           {"kind": "boundary", "ambiguous": [5]}),
            # "only": must an unused voucher be paid out, or are used ones merely refused?
            "ambiguity2": ({"replace": {4: ("Payout", "Voucher redeemed", "WHEN a cashier scans a voucher THEN the system pays out the amount and marks the voucher as used only if the voucher has not been used")}},
                           {"kind": "only", "ambiguous": [4]}),
            "gap": ({"remove": 2}, {"gaps": [1]}),
        },
        "covered": [1],
    },
    "tolls": {
        "format": "ears",
        "intro": "As a driver, I want to pay the motorway toll at the gate, so that I can continue my trip.",
        "rules": [
            "WHEN a vehicle arrives at the gate AND the vehicle has a valid toll tag, THE Toll System SHALL open the barrier and charge the tag account.",
            "WHEN a vehicle arrives at the gate AND the vehicle has no valid toll tag, THE Toll System SHALL show the price and wait for payment.",
            "WHEN a driver pays the toll at the gate, THE Toll System SHALL open the barrier and print a receipt.",
            "WHEN a card payment is declined for the third time, THE Toll System SHALL call an attendant.",
            "WHEN a vehicle leaves the gate, THE Toll System SHALL close the barrier.",
        ],
        "variants": {
            "direct": ({"add": "THE Toll System SHALL NOT print any receipt."},
                       {"conflicts": [[3, 6]]}),
            # scope: (tag or pass) and lane not reserved, or tag or (pass and lane not reserved)?
            "ambiguity1": ({"replace": {1: "WHEN a vehicle arrives at the gate AND the vehicle has a valid toll tag or a monthly pass and the lane is not reserved for trucks, THE Toll System SHALL open the barrier and charge the tag account."}},
                           {"kind": "and/or", "ambiguous": [1], "allowed": [[1, 2]]}),
            # "if": is the barrier always opened, or only for card payments?
            "ambiguity2": ({"replace": {3: "WHEN a driver pays the toll at the gate, THE Toll System SHALL open the barrier and print a receipt if the payment is made by card."}},
                           {"kind": "if", "ambiguous": [3]}),
            "gap": ({"remove": 2}, {"gaps": [1]}),
        },
        "covered": [1],
    },
    "laundry": {
        "format": "openspec",
        "intro": "Residents book and pay for the washing machines in the shared laundry room.",
        "rules": [
            ("Booking", "Free slot", "WHEN a resident books a time slot AND the slot is free THEN the system reserves the slot for the resident"),
            ("Booking", "Taken slot", "WHEN a resident books a time slot AND the slot is taken THEN the system offers the next free slot"),
            ("Washing", "Start", "WHEN a resident starts a machine THEN the system charges the price of the programme to the resident's account"),
            ("Booking", "Cancelling", "WHEN a resident cancels a booking more than one hour before the slot starts THEN the system frees the slot"),
            ("Booking", "No-show", "WHEN a resident misses a booked slot for the third time in a month THEN the system notifies the caretaker"),
        ],
        "variants": {
            "direct": ({"add": ("Booking", "Fixed bookings", "WHEN a resident cancels a booking more than one hour before the slot starts THEN the system keeps the slot reserved")},
                       {"conflicts": [[4, 6]]}),
            # boundary: exactly one hour before, or one hour or more?
            "ambiguity1": ({"replace": {4: ("Booking", "Cancelling", "WHEN a resident cancels a booking one hour before the slot starts THEN the system frees the slot")}},
                           {"kind": "boundary", "ambiguous": [4]}),
            # scope: (free or caretaker) and room open, or free or (caretaker and room open)?
            "ambiguity2": ({"replace": {1: ("Booking", "Free slot", "WHEN a resident books a time slot AND the slot is free or the resident is the caretaker and the laundry room is open THEN the system reserves the slot for the resident")}},
                           {"kind": "and/or", "ambiguous": [1], "allowed": [[1, 2]]}),
            "gap": ({"remove": 2}, {"gaps": [1]}),
        },
        "covered": [1],
    },
    "clinic": {
        "format": "ears",
        "intro": "As a patient, I want to book and manage my appointments online, so that I do not have to phone the clinic.",
        "rules": [
            "WHEN a patient requests an appointment AND the doctor has a free slot on the requested day, THE Clinic System SHALL book the slot and send a confirmation.",
            "WHEN a patient requests an appointment AND the doctor has no free slot on the requested day, THE Clinic System SHALL offer the next free day.",
            "WHEN a patient cancels an appointment, THE Clinic System SHALL delete the appointment and free the slot.",
            "WHEN a patient misses an appointment for the second time in a year, THE Clinic System SHALL send the patient a warning letter.",
            "WHEN a doctor reports sick, THE Clinic System SHALL cancel the doctor's appointments for that day and notify the patients.",
        ],
        "variants": {
            "direct": ({"add": "THE Clinic System SHALL keep every appointment in the patient's record for five years."},
                       {"conflicts": [[3, 6]]}),
            # "only": must a free slot be booked, or are requests without one merely not booked?
            "ambiguity1": ({"replace": {1: "WHEN a patient requests an appointment, THE Clinic System SHALL book the slot and send a confirmation only if the doctor has a free slot on the requested day."}},
                           {"kind": "only", "ambiguous": [1]}),
            # "if": are the appointments always cancelled, or only without a replacement doctor?
            "ambiguity2": ({"replace": {5: "WHEN a doctor reports sick, THE Clinic System SHALL cancel the doctor's appointments for that day and notify the patients if no replacement doctor is available."}},
                           {"kind": "if", "ambiguous": [5]}),
            "gap": ({"remove": 2}, {"gaps": [1]}),
        },
        "covered": [1],
    },
    "donations": {
        "format": "openspec",
        "intro": "Supporters give money to a charity online, once or every month.",
        "rules": [
            ("Giving", "Card accepted", "WHEN a supporter makes a donation AND the card payment succeeds THEN the system records the donation and sends a thank-you email"),
            ("Giving", "Card declined", "WHEN a supporter makes a donation AND the card payment fails THEN the system shows an error and records nothing"),
            ("Monthly giving", "Monthly charge", "WHEN the first day of a month begins AND a supporter has a monthly donation THEN the system charges the supporter's card"),
            ("Monthly giving", "Stop", "WHEN a supporter stops a monthly donation THEN the system ends the monthly donation and confirms by email"),
            ("Receipts", "Tax receipt", "WHEN a year ends THEN the system sends a tax receipt by post to every supporter who gave more than 100 euros in that year"),
        ],
        "variants": {
            "overlap": ({"add": ("Privacy", "Anonymous supporter", "WHEN a supporter has asked to stay anonymous THEN the system sends the supporter no email")},
                        {"conflicts": [[1, 6], [4, 6]]}),
            # scope: (monthly donation or pledge) and card not expired, or monthly donation or (pledge and card not expired)?
            "ambiguity1": ({"replace": {3: ("Monthly giving", "Monthly charge", "WHEN the first day of a month begins AND a supporter has a monthly donation or a pledge and the supporter's card has not expired THEN the system charges the supporter's card")}},
                           {"kind": "and/or", "ambiguous": [3]}),
            # "only": must a successful payment be recorded, or are failed ones merely not recorded?
            "ambiguity2": ({"replace": {1: ("Giving", "Card accepted", "WHEN a supporter makes a donation THEN the system records the donation and sends a thank-you email only if the card payment succeeds")}},
                           {"kind": "only", "ambiguous": [1]}),
            "gap": ({"remove": 2}, {"gaps": [1]}),
        },
        "covered": [1],
    },
    "meters": {
        "format": "ears",
        "intro": "As a household customer, I want my electricity use read and billed automatically, so that I do not have to send readings.",
        "rules": [
            "WHEN a meter sends a reading AND the reading is not lower than the previous one, THE Metering System SHALL store the reading.",
            "WHEN a meter sends a reading AND the reading is lower than the previous one, THE Metering System SHALL reject the reading and flag the meter for inspection.",
            "WHEN a billing period ends, THE Metering System SHALL create a bill from the stored readings.",
            "WHEN a bill has been unpaid for more than 30 days, THE Metering System SHALL send a reminder to the customer.",
            "WHEN a meter fails to send a reading for the third time in a row, THE Metering System SHALL send a technician.",
        ],
        "variants": {
            "overlap": ({"add": "WHILE a customer is on a payment plan, THE Metering System SHALL NOT send reminders to the customer."},
                        {"conflicts": [[4, 6]]}),
            # boundary: on day 30 only, or from day 30 on?
            "ambiguity1": ({"replace": {4: "WHEN a bill has been unpaid for 30 days, THE Metering System SHALL send a reminder to the customer."}},
                           {"kind": "boundary", "ambiguous": [4]}),
            # "if": is the reading always rejected, or only when the difference is large?
            "ambiguity2": ({"replace": {2: "WHEN a meter sends a reading AND the reading is lower than the previous one, THE Metering System SHALL reject the reading and flag the meter for inspection if the difference is more than 10 kWh."}},
                           {"kind": "if", "ambiguous": [2]}),
            "gap": ({"remove": 2}, {"gaps": [1]}),
        },
        "covered": [1],
    },
}

# A set of its own (size), written on 2026-11-20 together with eval8: one spec
# of 30 requirements. All specs so far have 4 to 6. It shows what a larger
# document does to the read step, to the solver stage and to the findings; it
# is not part of the eval8 numbers.
SPECS_SIZE = {
    "campsite": {
        "format": "ears",
        "intro": "As a camper, I want to book a pitch and use the services of the campsite with my booking card, so that my stay runs smoothly.",
        "rules": [
            "WHEN a camper requests a pitch AND a pitch of the requested size is free for all requested nights, THE Campsite System SHALL reserve the pitch.",
            "WHEN a camper requests a pitch AND no pitch of the requested size is free for all requested nights, THE Campsite System SHALL offer the nearest free dates.",
            "WHEN a camper pays the deposit for a reserved pitch, THE Campsite System SHALL confirm the booking by email.",
            "WHEN the deposit for a reserved pitch has been missing for more than 48 hours, THE Campsite System SHALL send the camper a reminder.",
            "WHEN a camper cancels a booking more than 14 days before arrival, THE Campsite System SHALL refund the deposit.",
            "WHEN a camper cancels a booking 14 days or less before arrival, THE Campsite System SHALL keep the deposit.",
            "WHEN a camper arrives AND the booking is confirmed, THE Campsite System SHALL issue a booking card and show the way to the pitch.",
            "WHEN a camper arrives AND the booking is not confirmed, THE Campsite System SHALL send the camper to the reception desk.",
            "WHEN a camper holds a booking card to the barrier AND the card is valid, THE Campsite System SHALL open the barrier.",
            "WHEN a camper holds a booking card to the barrier AND the card is not valid, THE Campsite System SHALL keep the barrier closed and show a message.",
            "WHEN a vehicle has passed the barrier, THE Campsite System SHALL close the barrier.",
            "WHEN a camper plugs a cable into the power post of the pitch AND the booking includes electricity, THE Campsite System SHALL switch on the power post.",
            "WHEN a camper plugs a cable into the power post of the pitch AND the booking does not include electricity, THE Campsite System SHALL keep the power post off and offer the electricity option.",
            "WHEN the power use of a pitch exceeds 10 amperes, THE Campsite System SHALL notify the camper and the site manager.",
            "WHEN a camper buys shower tokens, THE Campsite System SHALL add the tokens to the booking card.",
            "WHEN a camper holds a booking card to a shower AND the card has at least one token, THE Campsite System SHALL start the shower for five minutes and take one token.",
            "WHEN a camper holds a booking card to a shower AND the card has no token, THE Campsite System SHALL show the price of a token.",
            "WHEN a camper registers a dog, THE Campsite System SHALL add the dog fee to the bill.",
            "WHEN a camper orders bread for the next morning before 18:00, THE Campsite System SHALL add the order to the bakery list.",
            "WHEN a camper orders bread for the next morning at 18:00 or later, THE Campsite System SHALL refuse the order.",
            "WHEN a camper reports a fault on the pitch, THE Campsite System SHALL create a task for the maintenance team.",
            "WHEN a maintenance task has been open for more than 24 hours, THE Campsite System SHALL alert the site manager.",
            "WHEN a camper asks to extend the stay AND the pitch is free for the extra nights, THE Campsite System SHALL extend the booking.",
            "WHEN a camper asks to extend the stay AND the pitch is not free for the extra nights, THE Campsite System SHALL offer another pitch.",
            "WHEN the departure day of a booking begins, THE Campsite System SHALL send the bill to the camper.",
            "WHEN a camper pays the bill, THE Campsite System SHALL send a receipt and mark the booking as paid.",
            "WHEN a camper leaves the campsite AND the bill is paid, THE Campsite System SHALL cancel the booking card.",
            "WHEN a camper leaves the campsite AND the bill is not paid, THE Campsite System SHALL charge the open amount to the stored payment card.",
            "WHEN a booking card is reported lost, THE Campsite System SHALL cancel the card and issue a new one.",
            "WHEN a camper writes a review after the stay, THE Campsite System SHALL publish the review on the campsite page.",
        ],
        "variants": {
            "direct": ({"add": "THE Campsite System SHALL NOT publish any review."},
                       {"conflicts": [[30, 31]]}),
            "overlap": ({"add": "WHILE a storm warning is active, THE Campsite System SHALL keep all power posts switched off."},
                        {"conflicts": [[12, 31]]}),
            "gap": ({"remove": 8}, {"gaps": [7]}),
        },
        "covered": [1, 5, 7, 9, 12, 16, 19, 23, 27],
    },
}

# A second set for size (size2), written on 2026-11-22 before the run that
# tests the larger answer limit of the read step (READ_MAX_TOKENS 8192 ->
# 24576): one spec of 100 requirements, a ferry line. The read answer for 30
# requirements was about 4,000 to 5,000 tokens, so 100 requirements do not fit
# in 8192. The versions are those of `size`: clean, a direct conflict, an
# overlap conflict, a gap. The 20 events in "covered" have both of their cases
# written, so a gap for one of them on the clean spec is a false gap.
SPECS_SIZE2 = {
    "ferry": {
        "format": "ears",
        "intro": "As a passenger of the ferry line, I want to book crossings, bring my vehicle and my pet, and use the services on board, so that my journey runs smoothly.",
        "rules": [
            # booking (1-13)
            "WHEN a passenger requests a crossing AND seats are available on the chosen sailing, THE Ferry System SHALL reserve a seat for the passenger.",
            "WHEN a passenger requests a crossing AND seats are not available on the chosen sailing, THE Ferry System SHALL offer the next sailing with available seats.",
            "WHEN a passenger pays for a reserved seat, THE Ferry System SHALL send an e-ticket by email.",
            "WHEN a reserved seat has been unpaid for more than 30 minutes, THE Ferry System SHALL release the seat.",
            "WHEN a passenger cancels a ticket more than 24 hours before departure, THE Ferry System SHALL refund the full fare.",
            "WHEN a passenger cancels a ticket 24 hours or less before departure, THE Ferry System SHALL refund half of the fare.",
            "WHEN a passenger moves a ticket to another sailing AND seats are available on the new sailing, THE Ferry System SHALL change the ticket to the new sailing.",
            "WHEN a passenger moves a ticket to another sailing AND seats are not available on the new sailing, THE Ferry System SHALL leave the ticket on its sailing and show a message.",
            "WHEN a passenger asks for a printed ticket at the port office, THE Ferry System SHALL print the ticket.",
            "WHEN a passenger books a crossing for a child under 4 years, THE Ferry System SHALL issue a free child ticket.",
            "WHEN a group booking of more than 10 passengers is paid, THE Ferry System SHALL apply a group discount of 10 percent.",
            "WHEN a passenger enters a discount code AND the code is valid, THE Ferry System SHALL reduce the fare by the amount of the code.",
            "WHEN a passenger enters a discount code AND the code is not valid, THE Ferry System SHALL show an error message.",
            # vehicles (14-25)
            "WHEN a passenger adds a vehicle to a booking AND space is available on the car deck, THE Ferry System SHALL reserve a vehicle space.",
            "WHEN a passenger adds a vehicle to a booking AND space is not available on the car deck, THE Ferry System SHALL put the vehicle on the waiting list.",
            "WHEN a passenger adds a vehicle that is taller than 2 metres, THE Ferry System SHALL charge the high-vehicle fare.",
            "WHEN a vehicle arrives at the check-in lane AND its number plate matches a booking, THE Ferry System SHALL assign the vehicle to a boarding lane.",
            "WHEN a vehicle arrives at the check-in lane AND its number plate does not match a booking, THE Ferry System SHALL send the driver to the port office.",
            "WHEN a vehicle is assigned to a boarding lane, THE Ferry System SHALL print a lane card for the driver.",
            "WHEN a driver declares dangerous goods at check-in, THE Ferry System SHALL notify the officer of the watch.",
            "WHEN a booked vehicle has not checked in 30 minutes before departure, THE Ferry System SHALL release its vehicle space.",
            "WHEN a vehicle space is released AND a vehicle is on the waiting list, THE Ferry System SHALL offer the space to the first vehicle on the waiting list.",
            "WHEN a vehicle space is released AND no vehicle is on the waiting list, THE Ferry System SHALL return the space to open sale.",
            "WHEN loading of the car deck begins, THE Ferry System SHALL call the boarding lanes in the order of check-in.",
            "WHEN a vehicle is unloaded at the arrival port, THE Ferry System SHALL mark the vehicle booking as completed.",
            # foot passengers (26-33)
            "WHEN a passenger scans an e-ticket at the gate AND the ticket is valid for the next sailing, THE Ferry System SHALL open the gate.",
            "WHEN a passenger scans an e-ticket at the gate AND the ticket is not valid for the next sailing, THE Ferry System SHALL keep the gate closed and show the sailing the ticket is valid for.",
            "WHEN boarding of foot passengers begins, THE Ferry System SHALL announce the boarding in the terminal.",
            "WHEN boarding closes, THE Ferry System SHALL send the number of boarded passengers to the captain.",
            "WHEN boarding closes AND a ticket holder has not boarded, THE Ferry System SHALL mark the ticket as a no-show.",
            "WHEN a passenger requests boarding assistance while booking, THE Ferry System SHALL book a wheelchair escort for the sailing.",
            "WHEN a passenger with booked assistance arrives at the terminal, THE Ferry System SHALL notify the assistance team.",
            "WHEN a passenger with priority boarding arrives at the terminal, THE Ferry System SHALL direct the passenger to the priority lane.",
            # cabins (34-42)
            "WHEN a passenger books a cabin AND a cabin of the requested class is available, THE Ferry System SHALL reserve the cabin.",
            "WHEN a passenger books a cabin AND a cabin of the requested class is not available, THE Ferry System SHALL offer a cabin of another class.",
            "WHEN a passenger with a cabin booking boards the ship, THE Ferry System SHALL send the cabin number and the door code by text message.",
            "WHEN a passenger enters a door code at a cabin AND the code is correct, THE Ferry System SHALL unlock the cabin door.",
            "WHEN a passenger enters a door code at a cabin AND the code is not correct, THE Ferry System SHALL keep the cabin door locked.",
            "WHEN a passenger reports a fault in a cabin, THE Ferry System SHALL create a task for the housekeeping team.",
            "WHEN a housekeeping task has been open for more than 2 hours, THE Ferry System SHALL alert the purser.",
            "WHEN the ship is 30 minutes from the arrival port, THE Ferry System SHALL remind the cabin passengers to leave their cabins.",
            "WHEN a passenger orders a wake-up call, THE Ferry System SHALL ring the cabin phone at the requested time.",
            # restaurant and shop (43-56)
            "WHEN a passenger orders a meal in the restaurant AND the meal is in stock, THE Ferry System SHALL send the order to the kitchen.",
            "WHEN a passenger orders a meal in the restaurant AND the meal is not in stock, THE Ferry System SHALL show the dishes that are in stock.",
            "WHEN the kitchen marks an order as ready, THE Ferry System SHALL show the order number on the restaurant screen.",
            "WHEN a passenger reserves a restaurant table AND a table is free at the requested time, THE Ferry System SHALL confirm the reservation.",
            "WHEN a passenger reserves a restaurant table AND no table is free at the requested time, THE Ferry System SHALL offer the nearest time with a free table.",
            "WHEN a passenger charges a shop purchase to the cabin, THE Ferry System SHALL add the amount to the cabin bill.",
            "WHEN a passenger pays in the shop by bank card AND the payment is approved, THE Ferry System SHALL print a receipt.",
            "WHEN a passenger pays in the shop by bank card AND the payment is not approved, THE Ferry System SHALL cancel the sale and show a message.",
            "WHEN a passenger buys alcohol in the shop, THE Ferry System SHALL ask the cashier to check the passenger's age.",
            "WHEN the ship enters the waters of the arrival country, THE Ferry System SHALL switch the shop prices to the tax rate of the arrival country.",
            "WHEN the stock of a product in the shop falls below 5 units, THE Ferry System SHALL add the product to the restocking list.",
            "WHEN the shop closes, THE Ferry System SHALL send the day's sales to the head office.",
            "WHEN a passenger orders room service AND the passenger has a cabin, THE Ferry System SHALL deliver the order to the cabin.",
            "WHEN a passenger orders room service AND the passenger does not have a cabin, THE Ferry System SHALL refuse the order and suggest the restaurant.",
            # Wi-Fi and entertainment (57-65)
            "WHEN a passenger connects to the onboard Wi-Fi, THE Ferry System SHALL show the login page.",
            "WHEN a passenger buys a Wi-Fi pass, THE Ferry System SHALL send the pass code by text message.",
            "WHEN a passenger logs in to the Wi-Fi AND the passenger has a valid Wi-Fi pass, THE Ferry System SHALL give internet access until the end of the crossing.",
            "WHEN a passenger logs in to the Wi-Fi AND the passenger does not have a valid Wi-Fi pass, THE Ferry System SHALL offer a free 15-minute session.",
            "WHEN a passenger books a cinema seat AND seats are left for the film, THE Ferry System SHALL reserve the cinema seat.",
            "WHEN a passenger books a cinema seat AND no seats are left for the film, THE Ferry System SHALL show the next showing of the film.",
            "WHEN a film is 10 minutes from its start, THE Ferry System SHALL announce the film on the cabin screens.",
            "WHEN a parent registers a child for the kids' club, THE Ferry System SHALL give the parent a pager.",
            "WHEN the kids' club calls a parent, THE Ferry System SHALL make the parent's pager vibrate.",
            # pets (66-71)
            "WHEN a passenger adds a pet to a booking AND a kennel is available, THE Ferry System SHALL reserve a kennel.",
            "WHEN a passenger adds a pet to a booking AND a kennel is not available, THE Ferry System SHALL offer a pet-friendly cabin.",
            "WHEN a passenger adds a pet to a booking, THE Ferry System SHALL add the pet fee to the fare.",
            "WHEN a passenger with a pet checks in AND the pet's vaccination record is valid, THE Ferry System SHALL issue a pet tag.",
            "WHEN a passenger with a pet checks in AND the pet's vaccination record is not valid, THE Ferry System SHALL refuse the pet and notify the port office.",
            "WHEN the ship has docked at the arrival port, THE Ferry System SHALL tell the passengers with kennels that they can collect their pets.",
            # weather and delays (72-78)
            "WHEN the weather service issues a storm warning for a route, THE Ferry System SHALL notify the operations manager.",
            "WHEN the operator cancels a sailing, THE Ferry System SHALL notify all booked passengers by text message.",
            "WHEN the operator cancels a sailing, THE Ferry System SHALL offer every booked passenger a free rebooking or a full refund.",
            "WHEN a sailing is delayed by more than 60 minutes, THE Ferry System SHALL give each passenger a meal voucher.",
            "WHEN a sailing is delayed by more than 120 minutes, THE Ferry System SHALL give each passenger a travel voucher worth 25 percent of the fare.",
            "WHEN a delay of a sailing is announced, THE Ferry System SHALL update the departure board.",
            "WHEN a passenger asks for a delay certificate, THE Ferry System SHALL email a certificate that states the delay.",
            # accounts and loyalty (79-88)
            "WHEN a customer creates an account, THE Ferry System SHALL send a welcome email.",
            "WHEN a customer with an account completes a crossing, THE Ferry System SHALL add loyalty points for the fare paid.",
            "WHEN a customer completes the tenth crossing of a calendar year, THE Ferry System SHALL upgrade the customer to silver status.",
            "WHEN a silver customer books a crossing, THE Ferry System SHALL give the customer priority boarding.",
            "WHEN a customer pays with loyalty points AND the points cover the fare, THE Ferry System SHALL take the points and issue the ticket.",
            "WHEN a customer pays with loyalty points AND the points do not cover the fare, THE Ferry System SHALL ask the customer to pay the difference by card.",
            "WHEN a customer changes the email address of the account, THE Ferry System SHALL send a confirmation link to the new address.",
            "WHEN a customer enters a wrong password for the third time in a row, THE Ferry System SHALL lock the account for 15 minutes.",
            "WHEN a customer subscribes to the newsletter, THE Ferry System SHALL send a confirmation email.",
            "WHEN a customer unsubscribes from the newsletter, THE Ferry System SHALL confirm the unsubscription by email.",
            # lost property, safety, crew (89-96)
            "WHEN a crew member registers a found item, THE Ferry System SHALL record the description of the item and the sailing.",
            "WHEN a passenger reports a lost item AND a matching found item is registered, THE Ferry System SHALL tell the passenger where to collect it.",
            "WHEN a passenger reports a lost item AND no matching found item is registered, THE Ferry System SHALL record the report and send a reply within 3 days.",
            "WHEN a found item has been unclaimed for more than 90 days, THE Ferry System SHALL hand the item over to a charity.",
            "WHEN a crew member presses the man-overboard button, THE Ferry System SHALL sound the alarm on the bridge and record the ship's position.",
            "WHEN a fire detector raises an alarm, THE Ferry System SHALL show the location of the detector on the bridge panel.",
            "WHEN a crew member starts a shift, THE Ferry System SHALL record the start time.",
            "WHEN a crew member has worked more than 12 hours in one shift, THE Ferry System SHALL alert the chief officer.",
            # after the crossing (97-100)
            "WHEN the ship has docked at the arrival port, THE Ferry System SHALL announce that passengers may leave the ship.",
            "WHEN a passenger leaves the ship, THE Ferry System SHALL mark the ticket as used.",
            "WHEN a passenger asks for an invoice, THE Ferry System SHALL email an invoice with the company's tax number.",
            "WHEN a passenger writes a review after the crossing, THE Ferry System SHALL publish the review on the route page.",
        ],
        "variants": {
            "direct": ({"add": "THE Ferry System SHALL NOT print tickets."},
                       {"conflicts": [[9, 101]]}),
            "overlap": ({"add": "WHILE a security alert is active in the terminal, THE Ferry System SHALL keep all gates closed."},
                        {"conflicts": [[26, 101]]}),
            "gap": ({"remove": 18}, {"gaps": [17]}),
        },
        "covered": [1, 5, 7, 12, 14, 17, 22, 26, 34, 37, 43, 46, 49, 55, 59, 61, 66, 69, 83, 90],
    },
}

# Written on 2026-11-23, after T19 and before the parentheses repair of the
# facts vote. Same design as eval8: six new domains, three with a direct and
# three with an overlap conflict, each kind of ambiguity in three specs, and a
# gap version that removes the second of two complementary requirements.
SPECS9 = {
    "crossing": {
        "format": "ears",
        "intro": "As a road user, I want the level crossing to close while a train passes, so that I can cross the railway safely.",
        "rules": [
            "WHEN a train approaches the crossing AND the barriers are working, THE Crossing System SHALL lower the barriers and switch on the warning lights.",
            "WHEN a train approaches the crossing AND the barriers are not working, THE Crossing System SHALL tell the train driver to stop before the crossing.",
            "WHEN a train has passed the crossing, THE Crossing System SHALL raise the barriers and switch off the warning lights.",
            "WHEN a barrier fails to lower for the third time in a week, THE Crossing System SHALL report the crossing to maintenance.",
            "WHEN a vehicle has stood on the crossing for more than 20 seconds, THE Crossing System SHALL warn the signal box.",
        ],
        "variants": {
            "direct": ({"add": "WHEN a train has passed the crossing, THE Crossing System SHALL keep the barriers down."},
                       {"conflicts": [[3, 6]]}),
            # boundary: after exactly 20 seconds only, or from 20 seconds on?
            "ambiguity1": ({"replace": {5: "WHEN a vehicle has stood on the crossing for 20 seconds, THE Crossing System SHALL warn the signal box."}},
                           {"kind": "boundary", "ambiguous": [5]}),
            # "if": are the barriers always raised, or only when no other train comes?
            "ambiguity2": ({"replace": {3: "WHEN a train has passed the crossing, THE Crossing System SHALL raise the barriers and switch off the warning lights if no other train is approaching."}},
                           {"kind": "if", "ambiguous": [3]}),
            "gap": ({"remove": 2}, {"gaps": [1]}),
        },
        "covered": [1],
    },
    "grants": {
        "format": "openspec",
        "intro": "Researchers apply online for small research grants.",
        "rules": [
            ("Applications", "Complete application", "WHEN a researcher submits an application AND all required documents are attached THEN the system sends the application to two reviewers"),
            ("Applications", "Incomplete application", "WHEN a researcher submits an application AND a required document is missing THEN the system returns the application to the researcher"),
            ("Decisions", "Funding", "WHEN the committee approves an application THEN the system transfers the first payment to the researcher's institution"),
            ("Reviews", "Late reviewer", "WHEN a reviewer misses the review deadline for the second time THEN the system removes the reviewer from the panel"),
            ("Reporting", "Final report", "WHEN a project ends THEN the system asks the researcher for a final report"),
        ],
        "variants": {
            "overlap": ({"add": ("Decisions", "Budget used up", "WHEN the grant budget of the year is used up THEN the system makes no payments")},
                        {"conflicts": [[3, 6]]}),
            # "only": must a complete application be sent, or are incomplete ones merely not sent?
            "ambiguity1": ({"replace": {1: ("Applications", "Complete application", "WHEN a researcher submits an application THEN the system sends the application to two reviewers only if all required documents are attached")}},
                           {"kind": "only", "ambiguous": [1]}),
            # scope: (researcher or institution) and budget allows, or researcher or (institution and budget allows)?
            "ambiguity2": ({"replace": {3: ("Decisions", "Funding", "WHEN the committee approves an application AND the researcher has signed the contract or the institution has signed it and the budget allows it THEN the system transfers the first payment to the researcher's institution")}},
                           {"kind": "and/or", "ambiguous": [3]}),
            "gap": ({"remove": 2}, {"gaps": [1]}),
        },
        "covered": [1],
    },
    "shelter": {
        "format": "openspec",
        "intro": "People adopt cats and dogs from an animal shelter through its website.",
        "rules": [
            ("Adoption", "Home check passed", "WHEN a person applies to adopt an animal AND the person has passed the home check THEN the system reserves the animal for the person"),
            ("Adoption", "Home check not passed", "WHEN a person applies to adopt an animal AND the person has not passed the home check THEN the system rejects the application and tells the person why"),
            ("Adoption", "Handover", "WHEN the adoption fee is paid THEN the system marks the animal as adopted and removes it from the website"),
            ("Website", "Long stay", "WHEN an animal has been in the shelter for more than 90 days THEN the system features the animal on the home page"),
            ("Volunteers", "Missed shifts", "WHEN a volunteer misses a shift for the third time THEN the system informs the volunteer coordinator"),
        ],
        "variants": {
            "direct": ({"add": ("Records", None, "The system SHALL keep every adopted animal on the website.")},
                       {"conflicts": [[3, 6]]}),
            # boundary: on day 90 only, or from day 90 on?
            "ambiguity1": ({"replace": {4: ("Website", "Long stay", "WHEN an animal has been in the shelter for 90 days THEN the system features the animal on the home page")}},
                           {"kind": "boundary", "ambiguous": [4]}),
            # "if": is the animal always marked as adopted, or only when it is microchipped?
            "ambiguity2": ({"replace": {3: ("Adoption", "Handover", "WHEN the adoption fee is paid THEN the system marks the animal as adopted and removes it from the website if the animal is microchipped")}},
                           {"kind": "if", "ambiguous": [3]}),
            "gap": ({"remove": 2}, {"gaps": [1]}),
        },
        "covered": [1],
    },
    "pool": {
        "format": "ears",
        "intro": "As a swimmer, I want to enter the public pool with my card, so that I do not have to queue at the till.",
        "rules": [
            "WHEN a swimmer holds a card at the entry gate AND the card has entries left, THE Pool System SHALL open the gate and deduct one entry.",
            "WHEN a swimmer holds a card at the entry gate AND the card has no entries left, THE Pool System SHALL keep the gate closed and show where to buy more entries.",
            "WHEN the water temperature drops below 24 degrees, THE Pool System SHALL alert the pool manager.",
            "WHEN a swimmer leaves through the exit gate, THE Pool System SHALL record the time of exit.",
            "WHEN a card is reported lost for the second time, THE Pool System SHALL block the card and charge a replacement fee.",
        ],
        "variants": {
            "overlap": ({"add": "WHILE the pool is closed for cleaning, THE Pool System SHALL keep the entry gate closed."},
                        {"conflicts": [[1, 6]]}),
            # scope: (entries left or season pass) and pool open, or entries left or (season pass and pool open)?
            "ambiguity1": ({"replace": {1: "WHEN a swimmer holds a card at the entry gate AND the card has entries left or the swimmer has a season pass and the pool is open, THE Pool System SHALL open the gate and deduct one entry."}},
                           {"kind": "and/or", "ambiguous": [1], "allowed": [[1, 2]]}),
            # "only": must a card with entries open the gate, or are cards without entries merely refused?
            "ambiguity2": ({"replace": {1: "WHEN a swimmer holds a card at the entry gate, THE Pool System SHALL open the gate and deduct one entry only if the card has entries left."}},
                           {"kind": "only", "ambiguous": [1]}),
            "gap": ({"remove": 2}, {"gaps": [1]}),
        },
        "covered": [1],
    },
    "topup": {
        "format": "openspec",
        "intro": "Customers of a prepaid mobile network add credit to their phones.",
        "rules": [
            ("Top-up", "Payment accepted", "WHEN a customer buys credit AND the payment is accepted THEN the system adds the credit to the balance and sends a text message"),
            ("Top-up", "Payment refused", "WHEN a customer buys credit AND the payment is refused THEN the system leaves the balance unchanged and shows the reason"),
            ("Calls", "Low balance", "WHEN the balance falls below 2 euros THEN the system sends the customer a warning"),
            ("Calls", "Empty balance", "WHEN the balance reaches zero during a call THEN the system ends the call"),
            ("Security", "Wrong PIN", "WHEN a customer enters a wrong PIN for the third time THEN the system locks the account for 24 hours"),
        ],
        "variants": {
            "direct": ({"add": ("Calls", "Calls never cut", "WHEN the balance reaches zero during a call THEN the system lets the call continue")},
                       {"conflicts": [[4, 6]]}),
            # boundary: at exactly 2 euros only, or at 2 euros and below?
            "ambiguity1": ({"replace": {3: ("Calls", "Low balance", "WHEN the balance falls to 2 euros THEN the system sends the customer a warning")}},
                           {"kind": "boundary", "ambiguous": [3]}),
            # "only": must an accepted payment be added, or are refused ones merely not added?
            "ambiguity2": ({"replace": {1: ("Top-up", "Payment accepted", "WHEN a customer buys credit THEN the system adds the credit to the balance and sends a text message only if the payment is accepted")}},
                           {"kind": "only", "ambiguous": [1]}),
            "gap": ({"remove": 2}, {"gaps": [1]}),
        },
        "covered": [1],
    },
    "kindergarten": {
        "format": "ears",
        "intro": "As a parent, I want the kindergarten to check who picks up my child, so that my child goes home only with people I trust.",
        "rules": [
            "WHEN an adult comes to pick up a child AND the adult is on the child's pick-up list, THE Kindergarten System SHALL let the child go and record the time.",
            "WHEN an adult comes to pick up a child AND the adult is not on the child's pick-up list, THE Kindergarten System SHALL keep the child inside and call the parents.",
            "WHEN a child is absent without notice, THE Kindergarten System SHALL send a text message to the parents.",
            "WHEN a parent arrives after closing time for the third time in a month, THE Kindergarten System SHALL charge a late fee.",
            "WHEN a child has a fever, THE Kindergarten System SHALL call the parents and move the child to the quiet room.",
        ],
        "variants": {
            "overlap": ({"add": "WHILE the parents have turned off notifications, THE Kindergarten System SHALL NOT send text messages to the parents."},
                        {"conflicts": [[3, 6]]}),
            # scope: (on the list or teacher) and parents agreed, or on the list or (teacher and parents agreed)?
            "ambiguity1": ({"replace": {1: "WHEN an adult comes to pick up a child AND the adult is on the child's pick-up list or the adult is a teacher and the parents have agreed by phone, THE Kindergarten System SHALL let the child go and record the time."}},
                           {"kind": "and/or", "ambiguous": [1], "allowed": [[1, 2]]}),
            # "if": are the parents always called, or only for a high fever?
            "ambiguity2": ({"replace": {5: "WHEN a child has a fever, THE Kindergarten System SHALL call the parents and move the child to the quiet room if the fever is above 39 degrees."}},
                           {"kind": "if", "ambiguous": [5]}),
            "gap": ({"remove": 2}, {"gaps": [1]}),
        },
        "covered": [1],
    },
}

# Written on 2026-11-23, after E15 and before the doubtful mark on gaps. The
# design of eval8, except that 3 of the 6 specs (baggage, inspection,
# passports) name the condition of requirements 1 and 2 with two words
# ("within the weight limit" / "overweight"), the case that gave all false gaps
# so far; the other 3 use one condition and its negation.
SPECS10 = {
    "baggage": {
        "format": "ears",
        "intro": "As a passenger, I want to drop my bag at a machine, so that I do not have to queue at the check-in desk.",
        "rules": [
            "WHEN a passenger drops a bag at the machine AND the bag is within the weight limit, THE Baggage System SHALL accept the bag and print a bag tag.",
            "WHEN a passenger drops a bag at the machine AND the bag is overweight, THE Baggage System SHALL return the bag and show the fee for the extra weight.",
            "WHEN a passenger scans a boarding pass AND the flight closes in less than 40 minutes, THE Baggage System SHALL send the passenger to the service desk.",
            "WHEN the belt behind the machine jams for the third time in an hour, THE Baggage System SHALL call a technician.",
            "WHEN a passenger presses the help button, THE Baggage System SHALL call an agent to the machine.",
        ],
        "variants": {
            "overlap": ({"add": "WHILE the sorting hall is out of order, THE Baggage System SHALL NOT accept any bag."},
                        {"conflicts": [[1, 6]]}),
            # boundary: in exactly 40 minutes only, or in 40 minutes or less?
            "ambiguity1": ({"replace": {3: "WHEN a passenger scans a boarding pass AND the flight closes in 40 minutes, THE Baggage System SHALL send the passenger to the service desk."}},
                           {"kind": "boundary", "ambiguous": [3]}),
            # "if": is the bag always accepted, or only after online check-in?
            "ambiguity2": ({"replace": {1: "WHEN a passenger drops a bag at the machine AND the bag is within the weight limit, THE Baggage System SHALL accept the bag and print a bag tag if the passenger has checked in online."}},
                           {"kind": "if", "ambiguous": [1]}),
            "gap": ({"remove": 2}, {"gaps": [1]}),
        },
        "covered": [1],
    },
    "allotments": {
        "format": "openspec",
        "intro": "Residents rent garden plots from the town's allotment association.",
        "rules": [
            ("Renting", "Plot available", "WHEN a resident applies for a plot AND a plot is available THEN the system assigns the plot to the resident and sends the contract"),
            ("Renting", "No plot available", "WHEN a resident applies for a plot AND no plot is available THEN the system puts the resident on the waiting list"),
            ("Fees", "Yearly fee", "WHEN the gardening year begins THEN the system sends every tenant an invoice for the yearly fee"),
            ("Upkeep", "Neglected plot", "WHEN an inspector reports a neglected plot for the third time THEN the system ends the tenant's contract"),
            ("Upkeep", "Broken tap", "WHEN a tenant reports a broken water tap THEN the system informs the caretaker"),
        ],
        "variants": {
            "direct": ({"add": ("Contracts", None, "The system SHALL never end a tenant's contract.")},
                       {"conflicts": [[4, 6]]}),
            # "only": must a plot be assigned when one is available, or are applicants merely refused without one?
            "ambiguity1": ({"replace": {1: ("Renting", "Plot available", "WHEN a resident applies for a plot THEN the system assigns the plot to the resident and sends the contract only if a plot is available")}},
                           {"kind": "only", "ambiguous": [1]}),
            # scope: (plot or shed) and not on the board, or plot or (shed and not on the board)?
            "ambiguity2": ({"replace": {3: ("Fees", "Yearly fee", "WHEN the gardening year begins AND a tenant has a plot or a shed and is not a member of the board THEN the system sends the tenant an invoice for the yearly fee")}},
                           {"kind": "and/or", "ambiguous": [3]}),
            "gap": ({"remove": 2}, {"gaps": [1]}),
        },
        "covered": [1],
    },
    "inspection": {
        "format": "ears",
        "intro": "As a car owner, I want the yearly safety test of my car recorded online, so that I can prove that the car is roadworthy.",
        "rules": [
            "WHEN an inspector finishes a test AND the car passes the test, THE Inspection System SHALL issue a certificate and set the date of the next test.",
            "WHEN an inspector finishes a test AND the car fails the test, THE Inspection System SHALL list the defects and book a retest.",
            "WHEN a certificate expires, THE Inspection System SHALL send the owner a reminder.",
            "WHEN a car fails the test for the third time in a row, THE Inspection System SHALL report the car to the road authority.",
            "WHEN an owner pays the test fee, THE Inspection System SHALL send a receipt by email.",
        ],
        "variants": {
            "direct": ({"add": "WHEN an inspector finishes a test, THE Inspection System SHALL NOT issue a certificate."},
                       {"conflicts": [[1, 6]]}),
            # scope: (passes or minor defects) and brakes work, or passes or (minor defects and brakes work)?
            "ambiguity1": ({"replace": {1: "WHEN an inspector finishes a test AND the car passes the test or the defects are minor and the brakes work, THE Inspection System SHALL issue a certificate and set the date of the next test."}},
                           {"kind": "and/or", "ambiguous": [1], "allowed": [[1, 2]]}),
            # "if": is the retest always booked, or only when the owner asks?
            "ambiguity2": ({"replace": {2: "WHEN an inspector finishes a test AND the car fails the test, THE Inspection System SHALL list the defects and book a retest if the owner asks for one."}},
                           {"kind": "if", "ambiguous": [2]}),
            "gap": ({"remove": 2}, {"gaps": [1]}),
        },
        "covered": [1],
    },
    "visitors": {
        "format": "openspec",
        "intro": "Visitors check in at the entrance of a hospital ward.",
        "rules": [
            ("Check-in", "Listed visitor", "WHEN a visitor checks in at a ward AND the visitor is on the patient's visitor list THEN the system opens the ward door and prints a visitor badge"),
            ("Check-in", "Unlisted visitor", "WHEN a visitor checks in at a ward AND the visitor is not on the patient's visitor list THEN the system keeps the ward door closed and calls a nurse"),
            ("Hours", "End of visiting time", "WHEN visiting time ends THEN the system reminds all visitors to leave"),
            ("Safety", "Badge not returned", "WHEN a visitor leaves without returning the badge for the second time THEN the system informs the ward manager"),
            ("Hours", "Long visit", "WHEN a visitor has stayed for more than 2 hours THEN the system asks the visitor to make room for others"),
        ],
        "variants": {
            "overlap": ({"add": ("Safety", "Isolation", "WHEN the patient is in isolation THEN the system keeps the ward door closed for visitors")},
                        {"conflicts": [[1, 6]]}),
            # boundary: after exactly 2 hours only, or from 2 hours on?
            "ambiguity1": ({"replace": {5: ("Hours", "Long visit", "WHEN a visitor has stayed for 2 hours THEN the system asks the visitor to make room for others")}},
                           {"kind": "boundary", "ambiguous": [5]}),
            # "only": must a listed visitor be let in, or are unlisted ones merely kept out?
            "ambiguity2": ({"replace": {1: ("Check-in", "Listed visitor", "WHEN a visitor checks in at a ward THEN the system opens the ward door and prints a visitor badge only if the visitor is on the patient's visitor list")}},
                           {"kind": "only", "ambiguous": [1]}),
            "gap": ({"remove": 2}, {"gaps": [1]}),
        },
        "covered": [1],
    },
    "fuel": {
        "format": "ears",
        "intro": "As a driver, I want to pay at the fuel pump with my card, so that I do not have to go into the shop.",
        "rules": [
            "WHEN a driver inserts a card at the pump AND the card is authorised, THE Pump System SHALL unlock the nozzle and show the price per litre.",
            "WHEN a driver inserts a card at the pump AND the card is not authorised, THE Pump System SHALL keep the nozzle locked and return the card.",
            "WHEN a driver hangs up the nozzle, THE Pump System SHALL charge the card for the fuel taken and print a receipt.",
            "WHEN a card is refused for the third time in a row at the same pump, THE Pump System SHALL alert the shop staff.",
            "WHEN the fuel tank of the station holds less than 500 litres, THE Pump System SHALL order a delivery.",
        ],
        "variants": {
            "direct": ({"add": "WHEN a driver hangs up the nozzle, THE Pump System SHALL release the payment hold without charging the card."},
                       {"conflicts": [[3, 6]]}),
            # boundary: at exactly 500 litres only, or at 500 litres and below?
            "ambiguity1": ({"replace": {5: "WHEN the fuel tank of the station is down to 500 litres, THE Pump System SHALL order a delivery."}},
                           {"kind": "boundary", "ambiguous": [5]}),
            # "if": is the card always charged, or only when the driver asks for a receipt?
            "ambiguity2": ({"replace": {3: "WHEN a driver hangs up the nozzle, THE Pump System SHALL charge the card for the fuel taken and print a receipt if the driver asks for one."}},
                           {"kind": "if", "ambiguous": [3]}),
            "gap": ({"remove": 2}, {"gaps": [1]}),
        },
        "covered": [1],
    },
    "passports": {
        "format": "openspec",
        "intro": "Citizens renew their passports online.",
        "rules": [
            ("Renewal", "Valid old passport", "WHEN a citizen applies for a new passport AND the old passport is still valid THEN the system accepts the application online"),
            ("Renewal", "Expired old passport", "WHEN a citizen applies for a new passport AND the old passport has expired THEN the system books an appointment at the passport office"),
            ("Payment", "Fee", "WHEN a citizen pays the passport fee THEN the system starts the production of the passport"),
            ("Delivery", "Ready", "WHEN a new passport is ready THEN the system sends the citizen a text message"),
            ("Security", "Lost passports", "WHEN a citizen reports a passport lost for the second time in five years THEN the system asks the citizen to come to the office in person"),
        ],
        "variants": {
            "overlap": ({"add": ("Security", "Travel ban", "WHEN a court has banned the citizen from travelling THEN the system blocks the production of any passport for the citizen")},
                        {"conflicts": [[3, 6]]}),
            # "only": must production start when the photo meets the rules, or is it merely held back otherwise?
            "ambiguity1": ({"replace": {3: ("Payment", "Fee", "WHEN a citizen pays the passport fee THEN the system starts the production of the passport only if the photo meets the rules")}},
                           {"kind": "only", "ambiguous": [3]}),
            # scope: (still valid or identity card) and abroad, or still valid or (identity card and abroad)?
            "ambiguity2": ({"replace": {1: ("Renewal", "Valid old passport", "WHEN a citizen applies for a new passport AND the old passport is still valid or the citizen has an identity card and lives abroad THEN the system accepts the application online")}},
                           {"kind": "and/or", "ambiguous": [1], "allowed": [[1, 2]]}),
            "gap": ({"remove": 2}, {"gaps": [1]}),
        },
        "covered": [1],
    },
}

SPECS12 = {
    "beds": {
        "format": "ears",
        "intro": "As a ward nurse, I want beds assigned to arriving patients, so that nobody waits in the corridor.",
        "rules": [
            "WHEN a patient arrives on the ward AND a bed is free, THE Bed System SHALL assign a bed to the patient and inform the nurse.",
            "WHEN a patient arrives on the ward AND no bed is free, THE Bed System SHALL put the patient on the waiting list of the ward.",
            "WHEN a patient is discharged, THE Bed System SHALL release the patient's bed and mark it for cleaning.",
            "WHEN a bed is reported broken for the second time in a month, THE Bed System SHALL order a replacement.",
            "WHEN a bed has been marked for cleaning for more than 2 hours, THE Bed System SHALL alert the cleaning team.",
        ],
        "variants": {
            "direct": ({"add": "WHEN a patient is discharged, THE Bed System SHALL hold the patient's bed for 24 hours."},
                       {"conflicts": [[3, 6]]}),
            "overlap": ({"add": "WHILE the ward is under quarantine, THE Bed System SHALL give no bed to anyone."},
                        {"conflicts": [[1, 6]]}),
            # boundary: after exactly 2 hours only, or from 2 hours on?
            "ambiguity1": ({"replace": {5: "WHEN a bed has been marked for cleaning for 2 hours, THE Bed System SHALL alert the cleaning team."}},
                           {"kind": "boundary", "ambiguous": [5]}),
            # "only": must a bed be assigned when one is free, or are patients merely not placed without one?
            "ambiguity2": ({"replace": {1: "WHEN a patient arrives on the ward, THE Bed System SHALL assign a bed to the patient and inform the nurse only if a bed is free."}},
                           {"kind": "only", "ambiguous": [1]}),
            "gap": ({"remove": 2}, {"gaps": [1]}),
        },
        "covered": [1],
    },
    "timesheets": {
        "format": "openspec",
        "intro": "Employees record their working hours, and their managers approve them.",
        "rules": [
            ("Submission", "Complete week", "WHEN an employee submits a timesheet AND every working day has an entry THEN the system sends the timesheet to the manager"),
            ("Submission", "Missing days", "WHEN an employee submits a timesheet AND a working day has no entry THEN the system returns the timesheet to the employee"),
            ("Approval", "Approved", "WHEN a manager approves a timesheet THEN the system locks the timesheet and passes the hours to payroll"),
            ("Reminders", "Third late timesheet", "WHEN an employee is late with the timesheet for the third time in a year THEN the system informs the department head"),
            ("Overtime", "Long week", "WHEN a timesheet has more than 48 hours in a week THEN the system asks the manager for a comment"),
        ],
        "variants": {
            "direct": ({"add": ("Corrections", "After approval", "WHEN a manager approves a timesheet THEN the system leaves the timesheet open for corrections by the employee")},
                       {"conflicts": [[3, 6]]}),
            "overlap": ({"add": ("Audits", "Under audit", "WHEN the department is under audit THEN the system withholds all timesheets from the managers")},
                        {"conflicts": [[1, 6]]}),
            # scope: (more than 48 hours or Sunday work) and under 18, or more than 48 hours or (Sunday work and under 18)?
            "ambiguity1": ({"replace": {5: ("Overtime", "Long week", "WHEN a timesheet has more than 48 hours in a week or work on a Sunday and the employee is under 18 THEN the system asks the manager for a comment")}},
                           {"kind": "and/or", "ambiguous": [5]}),
            # "if": is the timesheet always locked, or only for employees paid by the hour?
            "ambiguity2": ({"replace": {3: ("Approval", "Approved", "WHEN a manager approves a timesheet THEN the system locks the timesheet and passes the hours to payroll if the employee is paid by the hour")}},
                           {"kind": "if", "ambiguous": [3]}),
            "gap": ({"remove": 2}, {"gaps": [1]}),
        },
        "covered": [1],
    },
    "aquarium": {
        "format": "ears",
        "intro": "As the keeper of a public aquarium, I want the tank controller to look after water and feeding, so that the fish stay healthy.",
        "rules": [
            "WHEN the feeding time comes AND the feeder is not empty, THE Tank Controller SHALL release a portion of food into the tank.",
            "WHEN the feeding time comes AND the feeder is empty, THE Tank Controller SHALL alert the keeper.",
            "WHEN the water temperature falls below 24 degrees, THE Tank Controller SHALL switch the heater on.",
            "WHEN the filter clogs for the third time in a week, THE Tank Controller SHALL ask for a new filter cartridge.",
            "WHEN the water level is more than 5 centimetres below the mark, THE Tank Controller SHALL open the refill valve.",
        ],
        "variants": {
            "direct": ({"add": "WHEN the water temperature falls below 24 degrees, THE Tank Controller SHALL cut the power to the heater."},
                       {"conflicts": [[3, 6]]}),
            "overlap": ({"add": "WHILE the tank is being treated with medicine, THE Tank Controller SHALL keep all food out of the tank."},
                        {"conflicts": [[1, 6]]}),
            # boundary: at exactly 5 centimetres only, or at 5 centimetres and more?
            "ambiguity1": ({"replace": {5: "WHEN the water level is 5 centimetres below the mark, THE Tank Controller SHALL open the refill valve."}},
                           {"kind": "boundary", "ambiguous": [5]}),
            # "only": must food be released when the feeder is not empty, or is it merely held back otherwise?
            "ambiguity2": ({"replace": {1: "WHEN the feeding time comes, THE Tank Controller SHALL release a portion of food into the tank only if the feeder is not empty."}},
                           {"kind": "only", "ambiguous": [1]}),
            "gap": ({"remove": 2}, {"gaps": [1]}),
        },
        "covered": [1],
    },
    "cloakroom": {
        "format": "openspec",
        "intro": "Guests of a theatre leave their coats at the cloakroom and get them back with a token.",
        "rules": [
            ("Hand-in", "Hook free", "WHEN a guest hands in a coat AND a hook is free THEN the system assigns a hook and prints a token"),
            ("Hand-in", "Cloakroom full", "WHEN a guest hands in a coat AND no hook is free THEN the system sends the guest to the second cloakroom"),
            ("Return", "Token shown", "WHEN a guest shows a token THEN the system releases the coat to the guest and deletes the token record"),
            ("Lost tokens", "Second lost token", "WHEN a guest reports a lost token for the second time in a season THEN the system asks the guest for an identity card"),
            ("Left behind", "Unclaimed coat", "WHEN a coat has been on its hook for more than 30 days THEN the system adds the coat to the list of unclaimed coats"),
        ],
        "variants": {
            "direct": ({"add": ("Records", None, "The system SHALL keep every token record for two years.")},
                       {"conflicts": [[3, 6]]}),
            "overlap": ({"add": ("Performances", "Performance running", "WHEN a performance is running THEN the system holds back all coats")},
                        {"conflicts": [[3, 6]]}),
            # boundary: after exactly 30 days only, or from 30 days on?
            "ambiguity1": ({"replace": {5: ("Left behind", "Unclaimed coat", "WHEN a coat has been on its hook for 30 days THEN the system adds the coat to the list of unclaimed coats")}},
                           {"kind": "boundary", "ambiguous": [5]}),
            # "if": is the coat always released, or only when the fee is paid?
            "ambiguity2": ({"replace": {3: ("Return", "Token shown", "WHEN a guest shows a token THEN the system releases the coat to the guest and deletes the token record if the cloakroom fee is paid")}},
                           {"kind": "if", "ambiguous": [3]}),
            "gap": ({"remove": 2}, {"gaps": [1]}),
        },
        "covered": [1],
    },
    "turbine": {
        "format": "ears",
        "intro": "As the operator of a wind farm, I want each turbine to protect itself, so that faults and bad weather do no damage.",
        "rules": [
            "WHEN an operator sends the start command AND the turbine has no open fault, THE Turbine Controller SHALL release the brake and start the rotor.",
            "WHEN an operator sends the start command AND the turbine has an open fault, THE Turbine Controller SHALL refuse the command and show the fault.",
            "WHEN the wind direction changes by more than 10 degrees, THE Turbine Controller SHALL turn the nacelle into the wind.",
            "WHEN the vibration sensor trips for the third time in a day, THE Turbine Controller SHALL call the maintenance crew.",
            "WHEN the gearbox oil is hotter than 90 degrees, THE Turbine Controller SHALL lower the power output.",
        ],
        "variants": {
            "direct": ({"add": "WHEN the wind direction changes by more than 10 degrees, THE Turbine Controller SHALL leave the nacelle where it is."},
                       {"conflicts": [[3, 6]]}),
            "overlap": ({"add": "WHILE ice is detected on the blades, THE Turbine Controller SHALL hold the rotor still."},
                        {"conflicts": [[1, 6]]}),
            # scope: (oil or generator hot) and full power, or oil hot or (generator hot and full power)?
            "ambiguity1": ({"replace": {5: "WHEN the gearbox oil is hotter than 90 degrees or the generator is hotter than 120 degrees and the turbine runs at full power, THE Turbine Controller SHALL lower the power output."}},
                           {"kind": "and/or", "ambiguous": [5]}),
            # "only": must the rotor start when there is no open fault, or is it merely kept still otherwise?
            "ambiguity2": ({"replace": {1: "WHEN an operator sends the start command, THE Turbine Controller SHALL release the brake and start the rotor only if the turbine has no open fault."}},
                           {"kind": "only", "ambiguous": [1]}),
            "gap": ({"remove": 2}, {"gaps": [1]}),
        },
        "covered": [1],
    },
    "payroll": {
        "format": "openspec",
        "intro": "A company pays its employees every month and gives them their payslips online.",
        "rules": [
            ("Monthly pay", "Bank details known", "WHEN the pay run starts AND the bank details of an employee are known THEN the system transfers the salary and publishes the payslip"),
            ("Monthly pay", "Bank details missing", "WHEN the pay run starts AND the bank details of an employee are not known THEN the system informs the payroll clerk"),
            ("Leavers", "Employee leaves", "WHEN an employee leaves the company THEN the system closes the employee's account and deletes the employee's payslips"),
            ("Corrections", "Third correction", "WHEN the salary of an employee is corrected for the third time in a year THEN the system informs the head of finance"),
            ("Bonuses", "Large bonus", "WHEN a bonus is higher than 5000 euros THEN the system asks a director for approval"),
        ],
        "variants": {
            "direct": ({"add": ("Records", None, "The system SHALL keep every payslip for ten years.")},
                       {"conflicts": [[3, 6]]}),
            "overlap": ({"add": ("Monthly pay", "Unpaid leave", "WHEN an employee is on unpaid leave THEN the system pays the employee nothing")},
                        {"conflicts": [[1, 6]]}),
            # scope: (higher than 5000 or in shares) and a manager, or higher than 5000 or (in shares and a manager)?
            "ambiguity1": ({"replace": {5: ("Bonuses", "Large bonus", "WHEN a bonus is higher than 5000 euros or paid in shares and the employee is a manager THEN the system asks a director for approval")}},
                           {"kind": "and/or", "ambiguous": [5]}),
            # "if": is the salary always transferred, or only for employees with electronic payslips?
            "ambiguity2": ({"replace": {1: ("Monthly pay", "Bank details known", "WHEN the pay run starts AND the bank details of an employee are known THEN the system transfers the salary and publishes the payslip if the employee has asked for electronic payslips")}},
                           {"kind": "if", "ambiguous": [1]}),
            "gap": ({"remove": 2}, {"gaps": [1]}),
        },
        "covered": [1],
    },
}

# eval11: OpenSpec projects, each with one change (see the module docstring).
#   specs     capability -> (purpose, requirements): what exists before the change
#   changes   version -> the change: its folder name, the "why" of its
#             proposal, its delta (capability -> ADDED / MODIFIED / REMOVED,
#             and a purpose if the capability is new), and expected.json
# A requirement is (name, its SHALL sentence, [(scenario name, "WHEN ... THEN ...")]);
# a removed one is (name, reason, migration). "narrow" stands for a MODIFIED
# delta that keeps only the first scenario of that requirement; the gap it
# must give is filled in by write_projects.
PROJECTS11 = {
    "museum": {
        "specs": {
            "admission": ("Visitors buy day tickets and enter the museum through a gate.", [
                ("Ticket sale", "The system SHALL sell day tickets at the entrance.", [
                    ("Places left", "WHEN a visitor asks for a day ticket AND places are left for the day THEN the system sells the ticket and prints it"),
                    ("Sold out", "WHEN a visitor asks for a day ticket AND no places are left for the day THEN the system offers the visitor a ticket for the next day"),
                ]),
                ("Members", "The system SHALL let members in without a day ticket.", [
                    ("Member card", "WHEN a member scans a member card at the gate THEN the system opens the gate"),
                ]),
            ]),
            "programme": ("The museum offers guided tours and hosts private events.", [
                ("Guided tours", "The system SHALL take bookings for guided tours.", [
                    ("Tour booking", "WHEN a visitor books a guided tour THEN the system reserves a place on the tour and sends a confirmation"),
                ]),
                ("Private events", "The system SHALL announce private events.", [
                    ("Announcement", "WHEN a private event is taking place in the museum THEN the system shows a notice at the entrance"),
                ]),
                ("No-shows", "The system SHALL keep track of visitors who miss their tours.", [
                    ("Second missed tour", "WHEN a visitor misses a booked tour for the second time THEN the system asks the visitor to pay in advance for the next booking"),
                ]),
            ]),
        },
        "changes": {
            "clean": {
                "name": "add-audio-guides",
                "why": "Visitors keep asking for audio guides at the ticket desk.",
                "delta": {"audio-guides": {
                    "purpose": "The museum lends audio guides to visitors for the length of their visit.",
                    "ADDED": [("Lending", "The system SHALL lend audio guides to visitors.", [
                        ("Guide in stock", "WHEN a visitor asks for an audio guide AND an audio guide is in stock THEN the system hands out an audio guide and records the loan"),
                        ("None in stock", "WHEN a visitor asks for an audio guide AND no audio guide is in stock THEN the system offers the visitor the guide as a phone app"),
                    ])]}},
                "expected": {"covered": ["audio-guides/Lending/Guide in stock", "audio-guides/Lending/None in stock"]},
            },
            "direct": {
                "name": "add-interest-list",
                "why": "Tours are often booked by people who then do not come.",
                "delta": {"programme": {"ADDED": [("Interest list", "The system SHALL collect interest in a tour before places are given out.", [
                    ("Booking request", "WHEN a visitor books a guided tour THEN the system reserves no place on the tour and adds the visitor to the list of interested visitors"),
                ])]}},
                "expected": {"conflicts": [["programme/Guided tours/Tour booking", "programme/Interest list/Booking request"]]},
            },
            "modified": {
                "name": "close-gate-during-private-events",
                "why": "Members walked into private events.",
                "delta": {"programme": {"MODIFIED": [("Private events", "The system SHALL announce private events and keep other people out.", [
                    ("Announcement", "WHEN a private event is taking place in the museum THEN the system shows a notice at the entrance and does not open the gate for members"),
                ])]}},
                "expected": {"conflicts": [["programme/Private events/Announcement", "admission/Members/Member card"]]},
            },
            "gap": {
                "name": "add-school-groups",
                "why": "Schools visit in groups and should not queue for single tickets.",
                "delta": {"admission": {"ADDED": [("School groups", "The system SHALL admit a school group with one ticket.", [
                    ("Registered group", "WHEN a teacher arrives with a school group AND the group is registered THEN the system prints one group ticket"),
                ])]}},
                "expected": {"gaps": ["admission/School groups/Registered group"]},
            },
            "narrowed": {
                "name": "drop-next-day-offer",
                "why": "Tickets for the next day are now sold online only.",
                "narrow": ("admission", "Ticket sale"),
            },
        },
    },
    "coworking": {
        "specs": {
            "desks": ("Members book desks by the day and enter the building with a badge.", [
                ("Desk booking", "The system SHALL let members book a desk for a day.", [
                    ("Desk free", "WHEN a member books a desk for a day AND a desk is free on that day THEN the system confirms the booking and assigns a desk"),
                    ("No desk free", "WHEN a member books a desk for a day AND no desk is free on that day THEN the system puts the member on the waiting list for that day"),
                ]),
                ("Entrance", "The system SHALL let members into the building.", [
                    ("Badge at the entrance", "WHEN a member holds a badge to the reader at the entrance THEN the system unlocks the entrance door"),
                ]),
            ]),
            "building": ("Services of the building that all members share.", [
                ("Post", "The system SHALL tell members about their post.", [
                    ("Parcel arrives", "WHEN a parcel arrives for a member THEN the system sends the member a message"),
                ]),
                ("Cleaning", "The system SHALL announce the weekly deep cleaning.", [
                    ("Cleaning in progress", "WHEN the weekly deep cleaning is in progress THEN the system shows a notice on the screens"),
                ]),
                ("Printer", "The system SHALL keep the shared printer working.", [
                    ("Third paper jam", "WHEN the printer reports a paper jam for the third time in a day THEN the system calls the service company"),
                ]),
            ]),
        },
        "changes": {
            "clean": {
                "name": "add-guest-passes",
                "why": "Members bring guests, and nobody knows who is in the building.",
                "delta": {"building": {
                    "ADDED": [("Guests", "The system SHALL register guests at the reception.", [
                        ("Host present", "WHEN a guest arrives at the reception AND the host is in the building THEN the system prints a guest pass and informs the host"),
                        ("Host absent", "WHEN a guest arrives at the reception AND the host is not in the building THEN the system asks the guest to wait and calls the host"),
                    ])],
                    "REMOVED": [("Printer", "The printer is replaced by a leased one that the supplier monitors.", "None. The supplier's own service takes over.")]}},
                "expected": {"covered": ["building/Guests/Host present", "building/Guests/Host absent"]},
            },
            "overlap": {
                "name": "add-billing-holds",
                "why": "Some members book desks for months without paying.",
                "delta": {"billing": {
                    "purpose": "Invoices for memberships, and what happens when they are not paid.",
                    "ADDED": [("Overdue invoices", "The system SHALL limit members who have not paid.", [
                        ("Invoice overdue", "WHEN a member has an overdue invoice THEN the system does not confirm any booking of the member"),
                    ])]}},
                "expected": {"conflicts": [["desks/Desk booking/Desk free", "billing/Overdue invoices/Invoice overdue"]]},
            },
            "modified": {
                "name": "lock-door-during-cleaning",
                "why": "The cleaners were disturbed by members coming in.",
                "delta": {"building": {"MODIFIED": [("Cleaning", "The system SHALL announce the weekly deep cleaning and keep the building empty during it.", [
                    ("Cleaning in progress", "WHEN the weekly deep cleaning is in progress THEN the system shows a notice on the screens and does not unlock the entrance door"),
                ])]}},
                "expected": {"conflicts": [["building/Cleaning/Cleaning in progress", "desks/Entrance/Badge at the entrance"]]},
            },
            "gap": {
                "name": "add-meeting-rooms",
                "why": "Members want to book meeting rooms as they book desks.",
                "delta": {"desks": {"ADDED": [("Meeting rooms", "The system SHALL let members book meeting rooms by the hour.", [
                    ("Room free", "WHEN a member books a meeting room AND the room is free at that time THEN the system reserves the room and adds it to the member's calendar"),
                ])]}},
                "expected": {"gaps": ["desks/Meeting rooms/Room free"]},
            },
            "narrowed": {
                "name": "drop-desk-waiting-list",
                "why": "The waiting list for desks was hardly used.",
                "narrow": ("desks", "Desk booking"),
            },
        },
    },
    "marina": {
        "specs": {
            "berths": ("Visiting boats get a guest berth and pay for their stay.", [
                ("Guest berths", "The system SHALL give guest berths to visiting boats.", [
                    ("Berth free", "WHEN a skipper asks for a guest berth AND a guest berth is free THEN the system assigns the berth and shows its number"),
                    ("No berth free", "WHEN a skipper asks for a guest berth AND no guest berth is free THEN the system sends the skipper to the anchorage"),
                ]),
                ("Departure", "The system SHALL close the stay when a boat leaves.", [
                    ("Boat leaves", "WHEN a skipper reports the departure of the boat THEN the system frees the berth and sends the invoice for the stay"),
                ]),
            ]),
            "crane": ("Skippers book the boat crane of the harbour.", [
                ("Crane slots", "The system SHALL take bookings for the boat crane.", [
                    ("Crane booking", "WHEN a skipper books the crane THEN the system reserves a crane slot and sends the time to the skipper"),
                ]),
            ]),
            "harbour": ("The weather service and the shore power of the harbour.", [
                ("Weather", "The system SHALL pass on storm warnings.", [
                    ("Storm warning", "WHEN a storm warning is in force THEN the system shows the warning on the harbour screens"),
                ]),
                ("Shore power", "The system SHALL watch the shore power of the pontoons.", [
                    ("Third outage", "WHEN the shore power of a pontoon fails for the third time in a week THEN the system calls the electrician"),
                ]),
            ]),
        },
        "changes": {
            "clean": {
                "name": "add-pump-out-station",
                "why": "The harbour gets a station for waste water.",
                "delta": {"harbour": {"ADDED": [("Pump-out", "The system SHALL manage the pump-out station.", [
                    ("Station free", "WHEN a skipper asks for the pump-out station AND the station is free THEN the system unlocks the station for the boat"),
                    ("Station in use", "WHEN a skipper asks for the pump-out station AND the station is not free THEN the system adds the boat to the queue for the station"),
                ])]}},
                "expected": {"covered": ["harbour/Pump-out/Station free", "harbour/Pump-out/Station in use"]},
            },
            "direct": {
                "name": "keep-berths-of-season-guests",
                "why": "Season guests lose their berth every time they sail out for a day.",
                "delta": {"berths": {"ADDED": [("Season guests", "The system SHALL keep berths for boats that come back.", [
                    ("Day trip", "WHEN a skipper reports the departure of the boat THEN the system does not free the berth and keeps it for the boat's return"),
                ])]}},
                "expected": {"conflicts": [["berths/Departure/Boat leaves", "berths/Season guests/Day trip"]]},
            },
            "modified": {
                "name": "no-crane-in-storms",
                "why": "The crane must not work in strong wind.",
                "delta": {"harbour": {"MODIFIED": [("Weather", "The system SHALL pass on storm warnings and stop work that is unsafe in a storm.", [
                    ("Storm warning", "WHEN a storm warning is in force THEN the system shows the warning on the harbour screens and does not reserve any crane slot"),
                ])]}},
                "expected": {"conflicts": [["harbour/Weather/Storm warning", "crane/Crane slots/Crane booking"]]},
            },
            "gap": {
                "name": "add-winter-storage",
                "why": "Owners ask to leave their boats ashore over the winter.",
                "delta": {"berths": {"ADDED": [("Winter storage", "The system SHALL take requests for winter storage ashore.", [
                    ("Place ashore free", "WHEN an owner asks for winter storage AND a place ashore is free THEN the system reserves the place and sends the price"),
                ])]}},
                "expected": {"gaps": ["berths/Winter storage/Place ashore free"]},
            },
            "narrowed": {
                "name": "drop-anchorage-referral",
                "why": "The anchorage is closed for dredging.",
                "narrow": ("berths", "Guest berths"),
            },
        },
    },
    "cinema": {
        "specs": {
            "screenings": ("Customers buy seats for film screenings and enter the hall with their ticket.", [
                ("Seat sale", "The system SHALL sell seats for screenings.", [
                    ("Seats left", "WHEN a customer asks for a seat at a screening AND seats are left for the screening THEN the system sells the seat and shows its number"),
                    ("Sold out", "WHEN a customer asks for a seat at a screening AND no seats are left for the screening THEN the system offers the customer the next screening of the film"),
                ]),
                ("Admission", "The system SHALL check tickets at the hall door.", [
                    ("Ticket scan", "WHEN a customer scans a ticket at the hall door THEN the system lets the customer into the hall"),
                ]),
            ]),
            "operations": ("What the staff of the cinema is told and asked to do.", [
                ("Snack orders", "The system SHALL take snack orders from the seats.", [
                    ("Order from a seat", "WHEN a customer orders snacks from a seat THEN the system sends the order to the kiosk and charges the customer's card"),
                ]),
                ("Projector", "The system SHALL report projector trouble.", [
                    ("Projector fault", "WHEN the projector of a hall is out of order THEN the system informs the technician on duty"),
                ]),
                ("Cleaning", "The system SHALL react to complaints about dirty halls.", [
                    ("Third complaint", "WHEN customers complain about a dirty hall for the third time in a week THEN the system orders an extra cleaning"),
                ]),
            ]),
        },
        "changes": {
            "clean": {
                "name": "add-lost-property",
                "why": "Customers ask every day for things they left in a hall.",
                "delta": {"operations": {
                    "ADDED": [("Lost property", "The system SHALL answer questions about lost property.", [
                        ("Item found", "WHEN a customer asks about a lost item AND the item is in the lost property box THEN the system tells the customer where to collect the item"),
                        ("Item not found", "WHEN a customer asks about a lost item AND the item is not in the lost property box THEN the system records a search request"),
                    ])],
                    "REMOVED": [("Cleaning", "Every hall is now cleaned after every screening.", "None.")]}},
                "expected": {"covered": ["operations/Lost property/Item found", "operations/Lost property/Item not found"]},
            },
            "overlap": {
                "name": "enforce-age-ratings",
                "why": "The cinema was fined for letting children into a film rated 16.",
                "delta": {"screenings": {"ADDED": [("Age rating", "The system SHALL enforce the age rating of a film.", [
                    ("Under age", "WHEN the customer is younger than the age rating of the film THEN the system does not let the customer into the hall"),
                ])]}},
                "expected": {"conflicts": [["screenings/Admission/Ticket scan", "screenings/Age rating/Under age"]]},
            },
            "modified": {
                "name": "stop-sales-on-projector-fault",
                "why": "Seats were sold for a hall whose projector was broken.",
                "delta": {"operations": {"MODIFIED": [("Projector", "The system SHALL report projector trouble and stop the sale of seats.", [
                    ("Projector fault", "WHEN the projector of a hall is out of order THEN the system informs the technician on duty and does not sell any seat for that hall"),
                ])]}},
                "expected": {"conflicts": [["operations/Projector/Projector fault", "screenings/Seat sale/Seats left"]]},
            },
            "gap": {
                "name": "add-private-screenings",
                "why": "Schools ask for screenings of their own.",
                "delta": {"screenings": {"ADDED": [("Private screenings", "The system SHALL take requests for private screenings.", [
                    ("Hall free", "WHEN a school asks for a private screening AND a hall is free at that time THEN the system books the hall and sends an offer"),
                ])]}},
                "expected": {"gaps": ["screenings/Private screenings/Hall free"]},
            },
            "narrowed": {
                "name": "drop-next-screening-offer",
                "why": "Customers found the offer of another screening confusing.",
                "narrow": ("screenings", "Seat sale"),
            },
        },
    },
    "conference": {
        "specs": {
            "registration": ("People sign up for the conference and get their badge on arrival.", [
                ("Sign-up", "The system SHALL register participants.", [
                    ("Places left", "WHEN a person signs up for the conference AND places are left THEN the system registers the person and sends an invoice"),
                    ("Conference full", "WHEN a person signs up for the conference AND no places are left THEN the system adds the person to the waiting list"),
                ]),
                ("Badges", "The system SHALL hand out badges on arrival.", [
                    ("Arrival", "WHEN a participant arrives at the welcome desk THEN the system prints the participant's badge"),
                ]),
            ]),
            "sessions": ("The talks, their speakers and the questions of the audience.", [
                ("Questions", "The system SHALL collect questions for the speakers.", [
                    ("Question sent", "WHEN a participant sends a question during a talk THEN the system shows the question to the moderator"),
                ]),
                ("Slides", "The system SHALL watch the deadline for the slides.", [
                    ("Second missed deadline", "WHEN a speaker misses the deadline for the slides for the second time THEN the system informs the programme chair"),
                ]),
            ]),
            "payments": ("The invoices of the participants.", [
                ("Overdue invoices", "The system SHALL remind participants who have not paid.", [
                    ("Invoice overdue", "WHEN the invoice of a participant is overdue THEN the system sends the participant a reminder"),
                ]),
            ]),
        },
        "changes": {
            "clean": {
                "name": "add-workshops",
                "why": "The conference gets a day of workshops with few places each.",
                "delta": {"sessions": {"ADDED": [("Workshops", "The system SHALL take bookings for workshops.", [
                    ("Workshop has places", "WHEN a participant books a workshop AND the workshop has places left THEN the system adds the participant to the workshop"),
                    ("Workshop full", "WHEN a participant books a workshop AND the workshop has no places left THEN the system suggests another workshop at the same time"),
                ])]}},
                "expected": {"covered": ["sessions/Workshops/Workshop has places", "sessions/Workshops/Workshop full"]},
            },
            "direct": {
                "name": "go-paperless",
                "why": "The organisers want to avoid printed material.",
                "delta": {"registration": {"ADDED": [("Paperless arrival", "The system SHALL avoid printed material at the welcome desk.", [
                    ("Code on the phone", "WHEN a participant arrives at the welcome desk THEN the system prints no badge and shows a code on the participant's phone"),
                ])]}},
                "expected": {"conflicts": [["registration/Badges/Arrival", "registration/Paperless arrival/Code on the phone"]]},
            },
            "modified": {
                "name": "no-badge-without-payment",
                "why": "Some participants attended without ever paying.",
                "delta": {"payments": {"MODIFIED": [("Overdue invoices", "The system SHALL remind participants who have not paid and hold back their badge.", [
                    ("Invoice overdue", "WHEN the invoice of a participant is overdue THEN the system sends the participant a reminder and does not print the participant's badge"),
                ])]}},
                "expected": {"conflicts": [["payments/Overdue invoices/Invoice overdue", "registration/Badges/Arrival"]]},
            },
            "gap": {
                "name": "add-student-price",
                "why": "Students asked for a lower price.",
                "delta": {"registration": {"ADDED": [("Student price", "The system SHALL give students a lower price.", [
                    ("Valid student card", "WHEN a person asks for the student price AND the student card is valid THEN the system lowers the price on the invoice"),
                ])]}},
                "expected": {"gaps": ["registration/Student price/Valid student card"]},
            },
            "narrowed": {
                "name": "close-conference-waiting-list",
                "why": "Nobody on the waiting list ever got a place.",
                "narrow": ("registration", "Sign-up"),
            },
        },
    },
    "foodbank": {
        "specs": {
            "intake": ("Donors bring food, and volunteers check it and put it into the stock.", [
                ("Deliveries", "The system SHALL record the food that donors deliver.", [
                    ("Within date", "WHEN a donor delivers food AND the food is within its use-by date THEN the system adds the food to the stock and prints a receipt"),
                    ("Past date", "WHEN a donor delivers food AND the food is not within its use-by date THEN the system refuses the food and records the reason"),
                ]),
                ("Cold room", "The system SHALL find a place for chilled goods.", [
                    ("Chilled goods", "WHEN a volunteer scans chilled goods at the door THEN the system assigns a shelf in the cold room"),
                ]),
            ]),
            "counter": ("Households collect a food parcel at the counter once a week.", [
                ("Collection", "The system SHALL hand out food parcels at the counter.", [
                    ("Card scanned", "WHEN a client scans the household card at the counter THEN the system releases a food parcel for the household"),
                ]),
                ("Stock count", "The system SHALL announce the yearly stock count.", [
                    ("Count in progress", "WHEN the yearly stock count is in progress THEN the system shows a notice at the counter"),
                ]),
                ("Missed collections", "The system SHALL notice households that stop coming.", [
                    ("Third missed collection", "WHEN a household misses its collection for the third time in a row THEN the system informs the social worker"),
                ]),
            ]),
        },
        "changes": {
            "clean": {
                "name": "add-diet-parcels",
                "why": "Some clients cannot eat what is in the standard parcel.",
                "delta": {"counter": {
                    "ADDED": [("Diet parcels", "The system SHALL offer gluten-free parcels.", [
                        ("Parcel in stock", "WHEN a client asks for a gluten-free parcel AND a gluten-free parcel is in stock THEN the system hands out the gluten-free parcel"),
                        ("None in stock", "WHEN a client asks for a gluten-free parcel AND no gluten-free parcel is in stock THEN the system notes the request for the next week"),
                    ])],
                    "REMOVED": [("Missed collections", "The social workers now keep their own list.", "None.")]}},
                "expected": {"covered": ["counter/Diet parcels/Parcel in stock", "counter/Diet parcels/None in stock"]},
            },
            "overlap": {
                "name": "expire-registrations",
                "why": "Households that had moved away were still collecting parcels.",
                "delta": {"counter": {"ADDED": [("Registration", "The system SHALL keep the register of households up to date.", [
                    ("Registration expired", "WHEN the registration of a household has expired THEN the system does not release any food parcel for the household"),
                ])]}},
                "expected": {"conflicts": [["counter/Collection/Card scanned", "counter/Registration/Registration expired"]]},
            },
            "modified": {
                "name": "freeze-stock-during-count",
                "why": "Food that arrived during the count was counted twice.",
                "delta": {"counter": {"MODIFIED": [("Stock count", "The system SHALL announce the yearly stock count and keep the stock unchanged during it.", [
                    ("Count in progress", "WHEN the yearly stock count is in progress THEN the system shows a notice at the counter and does not add any food to the stock"),
                ])]}},
                "expected": {"conflicts": [["counter/Stock count/Count in progress", "intake/Deliveries/Within date"]]},
            },
            "gap": {
                "name": "add-shop-surplus",
                "why": "Shops offer food that they cannot sell any more.",
                "delta": {"intake": {"ADDED": [("Shop surplus", "The system SHALL collect surplus food from shops.", [
                    ("Van free", "WHEN a shop offers surplus food AND a van is free THEN the system plans a pick-up and confirms it to the shop"),
                ])]}},
                "expected": {"gaps": ["intake/Shop surplus/Van free"]},
            },
            "narrowed": {
                "name": "stop-recording-refused-food",
                "why": "Volunteers now turn away food past its date before it reaches the system.",
                "narrow": ("intake", "Deliveries"),
            },
        },
    },
}

# Folder -> the specs written into it.
def _spec16(intro: str, rules: list, direct: tuple, direct_with: int, overlap: tuple, overlap_with: int,
            second_case: int, covered: list) -> dict:
    """One spec of eval16 or eval17: its scenarios and its three planted versions.

    direct, direct_with    the scenario that the direct version adds, and the number of the
                           scenario it clashes with (numbers count from 1, in the document)
    overlap, overlap_with  the same for the overlap version
    second_case            the scenario that the gap version removes: the second of two
                           complementary cases. The one before it is then left alone
    covered                the scenarios whose event has both of its cases in the clean spec
    """
    added = len(rules) + 1
    return {"format": "openspec", "intro": intro, "rules": rules, "covered": covered,
            "variants": {"direct": ({"add": direct}, {"conflicts": [[direct_with, added]]}),
                         "overlap": ({"add": overlap}, {"conflicts": [[overlap_with, added]]}),
                         "gap": ({"remove": second_case}, {"gaps": [second_case - 1]})}}


SPECS16 = {
    "backup": _spec16(
        "A command-line tool, `bak`, copies folders into a repository of snapshots.",
        [("Init", "New repository", "WHEN the user runs `bak init` AND the repository folder is empty THEN the tool creates the repository layout AND writes a `config.toml` with the default settings AND prints the path of the repository"),
         ("Init", "Folder in use", "WHEN the user runs `bak init` AND the repository folder is not empty THEN the tool prints \"repository folder is not empty\" AND exits with code 1"),
         ("Run", "Destination reachable", "WHEN the user runs `bak run` AND the destination is reachable THEN the tool writes a new snapshot AND records the snapshot in the index AND prints the size of the snapshot"),
         ("Run", "Destination not reachable", "WHEN the user runs `bak run` AND the destination is not reachable THEN the tool prints \"destination not reachable\" AND exits with code 2 AND leaves the index unchanged"),
         ("Run", "Plan", "WHEN the user runs `bak plan` THEN the tool lists the files that would be copied AND writes nothing to the destination"),
         ("Restore", "Snapshot found", "WHEN the user runs `bak restore <id>` AND the snapshot exists THEN the tool copies the files of the snapshot to the target folder AND prints the number of files restored"),
         ("Restore", "Snapshot missing", "WHEN the user runs `bak restore <id>` AND the snapshot does not exist THEN the tool prints \"no such snapshot\" AND lists the ids of the last five snapshots AND exits with code 3"),
         ("Restore", "Mount", "WHEN the user runs `bak mount <id>` THEN the tool shows the snapshot as a read-only folder AND prints the path of that folder"),
         ("Prune", "Old snapshots", "WHEN the user runs `bak prune` AND the repository has more than 30 snapshots THEN the tool deletes the oldest snapshots down to 30 AND prints the ids that were deleted"),
         ("Prune", "Nothing to prune", "WHEN the user runs `bak prune` AND the repository has at most 30 snapshots THEN the tool prints \"nothing to prune\" AND deletes nothing"),
         ("Verify", "Checksums match", "WHEN the user runs `bak verify` AND every checksum matches THEN the tool prints \"repository is intact\" AND exits with code 0"),
         ("Verify", "Checksum mismatch", "WHEN the user runs `bak verify` AND a checksum does not match THEN the tool prints the path of each damaged file AND marks the snapshot as damaged in the index AND exits with code 4"),
         ("Logging", "Verbose", "WHEN the `--verbose` flag is given THEN the tool prints one line for every file it reads"),
         ("Logging", "Failed runs", "WHEN a run fails for the third time in a row THEN the tool sends a notification to the address in `config.toml`")],
        ("Retries", "Wait for the destination", "WHEN the user runs `bak run` AND the destination is not reachable THEN the tool waits until the destination answers AND exits with code 0"), 4,
        ("Locking", "Repository locked", "WHEN the repository is locked by another process THEN the tool does not write any snapshot"), 3,
        10, [1, 3, 6, 9, 11]),
    "registry": _spec16(
        "A private registry stores the packages of a company and serves them to its build machines.",
        [("Publish", "New version", "WHEN a maintainer publishes a package version AND the version does not exist yet THEN the registry stores the archive AND adds the version to the package index AND returns status 201"),
         ("Publish", "Version exists", "WHEN a maintainer publishes a package version AND the version exists already THEN the registry rejects the upload AND returns status 409 AND leaves the stored archive unchanged"),
         ("Publish", "Upload too large", "WHEN an upload grows beyond 50 megabytes THEN the registry returns status 413 AND deletes the partial upload"),
         ("Install", "Version published", "WHEN a client requests a package version AND the version is published THEN the registry sends the archive AND increases the download counter"),
         ("Install", "Version not published", "WHEN a client requests a package version AND the version is not published THEN the registry returns status 404 AND lists the published versions of the package in the answer"),
         ("Yank", "Version yanked", "WHEN a maintainer yanks a version THEN the registry marks the version as yanked AND keeps the archive in storage AND removes the version from the list of installable versions"),
         ("Yank", "Version restored", "WHEN a maintainer restores a yanked version THEN the registry removes the yanked mark AND adds the version to the list of installable versions"),
         ("Tokens", "Token created", "WHEN a maintainer creates a token AND the maintainer has fewer than 10 tokens THEN the registry issues the token AND shows the token once"),
         ("Tokens", "Token limit", "WHEN a maintainer creates a token AND the maintainer has 10 tokens THEN the registry refuses with \"token limit reached\" AND issues no token"),
         ("Tokens", "Unused token", "WHEN a token has not been used for 90 days THEN the registry revokes the token AND sends a notice to the maintainer"),
         ("Search", "Matches", "WHEN a client searches for a name AND at least one package matches THEN the registry returns the matching packages sorted by downloads"),
         ("Search", "No match", "WHEN a client searches for a name AND no package matches THEN the registry returns an empty list AND status 200"),
         ("Abuse", "Rate limit", "WHEN a client sends more than 100 requests in a minute THEN the registry answers with status 429 AND adds a `Retry-After` header"),
         ("Abuse", "Failed sign-ins", "WHEN a maintainer fails to sign in for the fifth time in an hour THEN the registry locks the account of the maintainer for one hour")],
        ("Overwrites", "Republish", "WHEN a maintainer publishes a package version AND the version exists already THEN the registry replaces the stored archive AND returns status 200"), 2,
        ("Maintenance", "Read-only mode", "WHEN the registry is in read-only mode THEN the registry does not store any archive"), 1,
        12, [1, 4, 8, 11]),
    "logship": _spec16(
        "An agent reads log files on a server and ships them in batches to a collector.",
        [("Sources", "Valid configuration", "WHEN the agent starts AND the configuration file is valid THEN the agent opens every source file listed in it AND remembers the last read position of each file AND writes \"agent started\" to its own log"),
         ("Sources", "Invalid configuration", "WHEN the agent starts AND the configuration file is not valid THEN the agent prints the line of the first error AND exits with code 78"),
         ("Sources", "Rotation", "WHEN a source file is rotated THEN the agent finishes reading the old file AND opens the new file at its beginning"),
         ("Shipping", "Collector reachable", "WHEN a batch is ready AND the collector is reachable THEN the agent sends the batch AND waits for the acknowledgement AND deletes the batch from the buffer"),
         ("Shipping", "Collector not reachable", "WHEN a batch is ready AND the collector is not reachable THEN the agent keeps the batch in the buffer AND tries again after 30 seconds"),
         ("Shipping", "Malformed batch", "WHEN the collector rejects a batch as malformed THEN the agent moves the batch to the dead-letter folder AND writes the reason to its own log"),
         ("Buffer", "Buffer full", "WHEN the buffer grows beyond 500 megabytes THEN the agent stops reading the source files AND raises the `buffer_full` alert"),
         ("Buffer", "Buffer drained", "WHEN the buffer falls below 400 megabytes THEN the agent resumes reading the source files AND clears the `buffer_full` alert"),
         ("Filters", "Drop filter", "WHEN a log line matches a drop filter THEN the agent discards the line AND counts it in the `dropped_lines` metric"),
         ("Filters", "Secrets", "WHEN a log line contains a field marked as secret THEN the agent replaces the value of the field by `***` before the line is sent"),
         ("Shutdown", "Buffer empty", "WHEN the agent receives the stop signal AND the buffer is empty THEN the agent saves the read positions AND exits with code 0"),
         ("Shutdown", "Buffer not empty", "WHEN the agent receives the stop signal AND the buffer is not empty THEN the agent sends the remaining batches for at most 10 seconds AND saves the read positions AND exits with code 0"),
         ("Health", "Health endpoint", "WHEN the health endpoint is queried THEN the agent answers with its version AND the size of the buffer AND the time of the last acknowledged batch"),
         ("Health", "Collector down", "WHEN sending a batch fails for the tenth time in a row THEN the agent raises the `collector_down` alert")],
        ("Data loss", "Drop on outage", "WHEN a batch is ready AND the collector is not reachable THEN the agent deletes the batch from the buffer AND counts it in the `lost_batches` metric"), 5,
        ("Maintenance window", "Shipping paused", "WHEN shipping is paused by the operator THEN the agent does not send any batch"), 4,
        12, [1, 4, 11]),
    "thumbs": _spec16(
        "A service stores uploaded images and renders thumbnails of them on request.",
        [("Upload", "Supported format", "WHEN a client uploads an image AND the format is supported THEN the service stores the original AND returns the id of the image AND queues the standard sizes for rendering"),
         ("Upload", "Unsupported format", "WHEN a client uploads an image AND the format is not supported THEN the service returns status 415 AND names the supported formats in the answer AND stores nothing"),
         ("Upload", "Metadata", "WHEN a client asks for the metadata of an image THEN the service returns the width AND the height AND the format of the original"),
         ("Rendering", "Cached size", "WHEN a thumbnail is requested AND the size was rendered before THEN the service sends the cached thumbnail AND sets the `X-Cache` header to `hit`"),
         ("Rendering", "New size", "WHEN a thumbnail is requested AND the size was not rendered before THEN the service renders the thumbnail AND stores it in the cache AND sets the `X-Cache` header to `miss`"),
         ("Rendering", "Slow rendering", "WHEN rendering a thumbnail takes longer than 5 seconds THEN the service cancels the rendering AND returns status 504"),
         ("Purge", "No legal hold", "WHEN an owner deletes an image AND the image has no legal hold THEN the service deletes the original AND deletes every cached thumbnail AND returns status 204"),
         ("Purge", "Legal hold", "WHEN an owner deletes an image AND the image has a legal hold THEN the service refuses with status 423 AND keeps the original"),
         ("Cache", "Disk pressure", "WHEN the cache grows beyond 80 percent of its disk THEN the service evicts the thumbnails that were not requested for the longest time"),
         ("Cache", "Cache cleared", "WHEN the operator runs `thumbs cache clear` THEN the service deletes every cached thumbnail AND prints the number of files deleted"),
         ("Usage", "Paid plan", "WHEN an account asks for its usage AND the account has a paid plan THEN the service returns the bytes stored AND the bytes left in the quota"),
         ("Usage", "No paid plan", "WHEN an account asks for its usage AND the account has no paid plan THEN the service returns the bytes stored AND a link to the plans"),
         ("Watermarks", "Watermark option", "WHEN an account switches the `watermark` option on THEN the service asks for the watermark image AND shows a preview"),
         ("Abuse", "Unknown images", "WHEN a client requests a thumbnail of an unknown image for the twentieth time in a minute THEN the service blocks the address of the client for ten minutes")],
        ("Freshness", "Always render", "WHEN a thumbnail is requested AND the size was rendered before THEN the service renders the thumbnail again AND sets the `X-Cache` header to `miss`"), 4,
        ("Legal", "Frozen account", "WHEN the account of an owner is frozen THEN the service does not delete any original"), 7,
        12, [1, 4, 7, 11]),
    "runner": _spec16(
        "A build runner takes the commits of a repository and runs their pipeline.",
        [("Queue", "Pipeline file present", "WHEN a commit is pushed AND the branch has a pipeline file THEN the runner creates a job AND puts the job in the queue AND reports the status `queued` to the repository"),
         ("Queue", "No pipeline file", "WHEN a commit is pushed AND the branch has no pipeline file THEN the runner creates no job AND reports the status `skipped` to the repository"),
         ("Running", "Cache found", "WHEN a job starts AND its cache key is found THEN the runner restores the cache AND prints \"cache restored\" in the job log"),
         ("Running", "Cache not found", "WHEN a job starts AND its cache key is not found THEN the runner starts with an empty workspace AND prints \"cache miss\" in the job log"),
         ("Running", "Step fails", "WHEN a step exits with a code other than 0 THEN the runner stops the job AND reports the status `failed` AND keeps the workspace for 24 hours"),
         ("Running", "Last step passes", "WHEN the last step of a job exits with code 0 THEN the runner reports the status `passed` AND uploads the artifacts AND saves the cache"),
         ("Limits", "Job too long", "WHEN a job passes 60 minutes of run time THEN the runner kills the job AND reports the status `timed out`"),
         ("Limits", "Log too long", "WHEN a job log grows beyond 10 megabytes THEN the runner truncates the log AND adds the line \"log truncated\""),
         ("Cancel", "Running job", "WHEN a user cancels a job AND the job is running THEN the runner stops the current step AND reports the status `cancelled` AND deletes the workspace"),
         ("Cancel", "Queued job", "WHEN a user cancels a job AND the job is not running THEN the runner removes the job from the queue AND reports the status `cancelled`"),
         ("Secrets", "Masking", "WHEN a line of a job log contains the value of a secret THEN the runner replaces the value by `[masked]`"),
         ("Secrets", "Forks", "WHEN a maintainer approves the pipeline of a fork THEN the runner records the name of the maintainer AND shows the approval on the pull request"),
         ("Retries", "Lost connection", "WHEN a build machine loses its connection during a job THEN the runner puts the job back in the queue AND reports the status `queued`"),
         ("Retries", "Third retry", "WHEN the same job is put back in the queue for the third time THEN the runner reports the status `failed` AND notifies the author of the commit")],
        ("Debugging", "Keep going", "WHEN a step exits with a code other than 0 THEN the runner continues with the next step AND reports the status `unstable`"), 5,
        ("Freeze", "Deploy freeze", "WHEN a deploy freeze is in force THEN the runner does not upload any artifacts"), 6,
        10, [1, 3, 9]),
    "filesync": _spec16(
        "A client keeps the folders of two devices of one user the same.",
        [("Pairing", "Valid code", "WHEN the user enters a pairing code AND the code is valid THEN the client stores the key of the other device AND shows the name of the other device AND starts the first sync"),
         ("Pairing", "Invalid code", "WHEN the user enters a pairing code AND the code is not valid THEN the client shows \"pairing code not accepted\" AND stores no key"),
         ("Sync", "Other device online", "WHEN a local file changes AND the other device is online THEN the client sends the new version AND waits for the confirmation AND marks the file as synced"),
         ("Sync", "Other device offline", "WHEN a local file changes AND the other device is not online THEN the client marks the file as pending AND adds the file to the outbox"),
         ("Sync", "Device returns", "WHEN the other device comes online THEN the client sends every file in the outbox in the order of their changes"),
         ("Conflicts", "Changed on both devices", "WHEN the client finds that a file was changed on both devices since the last sync THEN the client keeps both versions AND renames the older one with the suffix `.conflict` AND shows a notification"),
         ("Conflicts", "Conflict resolved", "WHEN the user resolves a conflict THEN the client deletes the version that was not chosen AND marks the file as synced"),
         ("Ignore", "New pattern", "WHEN the user adds a pattern to `.fsyignore` THEN the client lists the files that match the pattern AND asks whether to remove them from the other device"),
         ("Pause", "Sync paused", "WHEN the user pauses the sync THEN the client finishes the transfer in progress AND shows the status `paused`"),
         ("Pause", "Low battery", "WHEN the battery of the device falls below 15 percent THEN the client lowers the sync frequency to once an hour"),
         ("Deletions", "Trash enabled", "WHEN a file is deleted locally AND the trash is enabled THEN the client moves the copy on the other device to the trash AND keeps it there for 30 days"),
         ("Deletions", "Trash not enabled", "WHEN a file is deleted locally AND the trash is not enabled THEN the client deletes the copy on the other device AND writes the deletion to the history"),
         ("Errors", "Repeated failure", "WHEN the transfer of a file fails for the fifth time in a row THEN the client stops retrying the file AND lists the file under `needs attention`"),
         ("Errors", "Disk full", "WHEN the other device reports that its disk is full THEN the client shows \"no space on the other device\" AND pauses the sync")],
        ("Offline", "Drop offline changes", "WHEN a local file changes AND the other device is not online THEN the client discards the change AND marks the file as synced"), 4,
        ("Metered network", "Metered connection", "WHEN the device is on a metered connection THEN the client does not send any new version"), 3,
        12, [1, 3, 11]),
}

SPECS17 = {
    "deploy": _spec16(
        "A command-line tool, `dep`, releases a service to an environment.",
        [("Release", "Healthy build", "WHEN the user runs `dep release` AND the build passes its health check THEN the tool sets the release state to `live` AND prints the address of the service"),
         ("Release", "Unhealthy build", "WHEN the user runs `dep release` AND the build does not pass its health check THEN the tool sets the release state to `rolled back` AND keeps the previous version running"),
         ("Status", "Release running", "WHEN the user runs `dep status` AND a release is in progress THEN the tool prints `in progress` AND the number of instances already replaced"),
         ("Status", "No release running", "WHEN the user runs `dep status` AND no release is in progress THEN the tool prints the state of the last release"),
         ("Regions", "Region known", "WHEN the user runs `dep region set <name>` AND the name is one of `eu-west`, `us-east` or `ap-south` THEN the tool stores the region in `.dep/config`"),
         ("Regions", "Region unknown", "WHEN the user runs `dep region set <name>` AND the name is not one of `eu-west`, `us-east` or `ap-south` THEN the tool prints \"unknown region\" AND exits with code 64"),
         ("Rollback", "Previous version kept", "WHEN the user runs `dep rollback` AND a previous version exists THEN the tool starts the previous version AND sets the release state to `rolled back`"),
         ("Rollback", "Nothing to roll back to", "WHEN the user runs `dep rollback` AND no previous version exists THEN the tool prints \"nothing to roll back to\" AND exits with code 3"),
         ("Logs", "Logs shown", "WHEN the user runs `dep logs` THEN the tool prints the last 100 lines of the service"),
         ("Alerts", "Third failed release", "WHEN a release is rolled back for the third time in a day THEN the tool notifies the channel `#ops-alerts`")],
        ("Force", "Release anyway", "WHEN the user runs `dep release` AND the build does not pass its health check THEN the tool sets the release state to `live`"), 2,
        ("Freeze", "Change freeze", "WHEN a change freeze is in force THEN the tool does not set the release state to `live`"), 1,
        8, [1, 3, 5, 7]),
    "issues": _spec16(
        "A tracker keeps the issues of a software project.",
        [("Triage", "Reproduced", "WHEN a maintainer triages an issue AND the issue can be reproduced THEN the tracker sets the state of the issue to `in review` AND assigns the issue to the maintainer"),
         ("Triage", "Not reproduced", "WHEN a maintainer triages an issue AND the issue cannot be reproduced THEN the tracker sets the state of the issue to `needs info` AND asks the reporter for steps"),
         ("Closing", "Fix merged", "WHEN a maintainer closes an issue AND a fix is merged THEN the tracker sets the state of the issue to `done` AND adds the issue to the release notes"),
         ("Closing", "No fix merged", "WHEN a maintainer closes an issue AND no fix is merged THEN the tracker sets the state of the issue to `not planned`"),
         ("Labels", "Known label", "WHEN a member adds a label AND the label is one of `kind:bug`, `kind:feature` or `kind:docs` THEN the tracker shows the label on the issue"),
         ("Labels", "Unknown label", "WHEN a member adds a label AND the label is not one of `kind:bug`, `kind:feature` or `kind:docs` THEN the tracker answers with status 422"),
         ("Reopening", "Closed recently", "WHEN the reporter reopens an issue AND the issue was closed less than 30 days ago THEN the tracker sets the state of the issue to `in review`"),
         ("Reopening", "Closed long ago", "WHEN the reporter reopens an issue AND the issue was not closed less than 30 days ago THEN the tracker asks the reporter to open a new issue"),
         ("Search", "Issues listed", "WHEN a member searches the issues THEN the tracker lists the matching issues with their state"),
         ("Spam", "Third report", "WHEN an account is reported for spam for the third time THEN the tracker blocks the account")],
        ("Fast lane", "Skip the review", "WHEN a maintainer triages an issue AND the issue can be reproduced THEN the tracker sets the state of the issue to `done`"), 1,
        ("Archive", "Archived project", "WHEN the project is archived THEN the tracker does not add any issue to the release notes"), 3,
        8, [1, 3, 5, 7]),
    "dns": _spec16(
        "A service manages the DNS records of the domains of its customers.",
        [("Records", "Valid record", "WHEN a customer adds a record AND the record is valid THEN the service stores the record AND sets the zone state to `pending-sync`"),
         ("Records", "Invalid record", "WHEN a customer adds a record AND the record is not valid THEN the service answers with status 400 AND names the field that is wrong"),
         ("Sync", "Name servers reachable", "WHEN a zone is synced AND the name servers are reachable THEN the service sets the zone state to `in-sync` AND writes the serial number to the log"),
         ("Sync", "Name servers not reachable", "WHEN a zone is synced AND the name servers are not reachable THEN the service sets the zone state to `sync-failed` AND tries again after 60 seconds"),
         ("Lookup", "Name exists", "WHEN a client looks up a name AND the name exists in the zone THEN the service answers with the record AND the code `NOERROR`"),
         ("Lookup", "Name missing", "WHEN a client looks up a name AND the name does not exist in the zone THEN the service answers with the code `NXDOMAIN`"),
         ("Transfer", "Code accepted", "WHEN a customer transfers a domain AND the transfer code is correct THEN the service starts the transfer AND sets the domain state to `transfer-out`"),
         ("Transfer", "Code refused", "WHEN a customer transfers a domain AND the transfer code is not correct THEN the service answers with status 403"),
         ("Expiry", "Domain expires", "WHEN a domain passes its expiry date THEN the service sends a reminder to the customer"),
         ("Abuse", "Fifth wrong code", "WHEN a wrong transfer code is entered for the fifth time for a domain THEN the service writes the address of the customer to the abuse log")],
        ("Optimistic sync", "Assume success", "WHEN a zone is synced AND the name servers are not reachable THEN the service sets the zone state to `in-sync`"), 4,
        ("Legal", "Disputed domain", "WHEN a domain is under dispute THEN the service does not start any transfer"), 7,
        8, [1, 3, 5, 7]),
    "payments": _spec16(
        "A gateway takes card payments for online shops.",
        [("Authorisation", "Card accepted", "WHEN a shop asks for an authorisation AND the card is accepted THEN the gateway sets the payment state to `auth-only` AND returns status 201"),
         ("Authorisation", "Card refused", "WHEN a shop asks for an authorisation AND the card is not accepted THEN the gateway sets the payment state to `declined` AND returns status 402"),
         ("Capture", "Within the limit", "WHEN a shop captures a payment AND the amount is at most the authorised amount THEN the gateway sets the payment state to `captured` AND books the amount"),
         ("Capture", "Over the limit", "WHEN a shop captures a payment AND the amount is above the authorised amount THEN the gateway returns status 409 AND books nothing"),
         ("Refunds", "Refund in time", "WHEN a shop refunds a payment AND the payment is at most 180 days old THEN the gateway sets the payment state to `refunded` AND returns the amount to the card"),
         ("Refunds", "Refund too late", "WHEN a shop refunds a payment AND the payment is more than 180 days old THEN the gateway returns status 422"),
         ("Currencies", "Known currency", "WHEN a shop sets its currency AND the currency is one of `EUR`, `USD` or `RON` THEN the gateway stores the currency of the shop"),
         ("Currencies", "Unknown currency", "WHEN a shop sets its currency AND the currency is not one of `EUR`, `USD` or `RON` THEN the gateway returns status 400"),
         ("Statements", "Day closed", "WHEN the gateway closes the books of a day THEN the gateway sends each shop a statement"),
         ("Fraud", "Third refused card", "WHEN a card is refused for the third time in an hour THEN the gateway reports the card to the fraud desk")],
        ("Soft declines", "Accept anyway", "WHEN a shop asks for an authorisation AND the card is not accepted THEN the gateway sets the payment state to `auth-only`"), 2,
        ("Disputes", "Open dispute", "WHEN a payment has an open dispute THEN the gateway does not return any amount to the card"), 5,
        6, [1, 3, 5, 7]),
    "mailq": _spec16(
        "A mail server queues outgoing messages and delivers them.",
        [("Delivery", "Message accepted", "WHEN the queue runner tries a message AND the receiving server accepts the message THEN the server sets the message state to `sent` AND writes the delivery to the log"),
         ("Delivery", "Message not accepted", "WHEN the queue runner tries a message AND the receiving server does not accept the message THEN the server sets the message state to `deferred` AND tries again after 15 minutes"),
         ("Submission", "Sender allowed", "WHEN a client submits a message AND the sender is allowed THEN the server puts the message in the queue AND answers with the code `250`"),
         ("Submission", "Sender not allowed", "WHEN a client submits a message AND the sender is not allowed THEN the server answers with the code `550` AND stores nothing"),
         ("Filtering", "Spam", "WHEN the filter scores a message AND the score is above 5 THEN the server adds the header `X-Spam-Flag: YES` AND moves the message to the folder `spam-quarantine`"),
         ("Filtering", "Not spam", "WHEN the filter scores a message AND the score is at most 5 THEN the server adds the header `X-Spam-Flag: NO`"),
         ("Bounces", "Unknown recipient", "WHEN a receiving server reports an unknown recipient THEN the server sends a notice to the sender"),
         ("Queue", "Queue listed", "WHEN the operator runs `mailq list` THEN the server prints the id AND the state AND the age of every message in the queue"),
         ("Queue", "Message deleted", "WHEN the operator runs `mailq rm <id>` THEN the server deletes the message AND writes the id to the log"),
         ("Queue", "Old message", "WHEN a message stays in the queue for more than 5 days THEN the server sends a warning to the operator")],
        ("Fail fast", "No retries", "WHEN the queue runner tries a message AND the receiving server does not accept the message THEN the server sets the message state to `bounced`"), 2,
        ("Maintenance", "Submission closed", "WHEN the server is in maintenance mode THEN the server does not put any message in the queue"), 3,
        4, [1, 3, 5]),
    "flags": _spec16(
        "A service switches features on and off for the users of an application.",
        [("Evaluation", "Flag exists", "WHEN a client asks for a flag AND the flag exists THEN the service answers with the value of the flag AND the reason `rule-match`"),
         ("Evaluation", "Flag missing", "WHEN a client asks for a flag AND the flag does not exist THEN the service answers with the value `off` AND the reason `flag-not-found`"),
         ("Rollout", "Checks pass", "WHEN an operator advances a rollout AND the health checks pass THEN the service sets the rollout stage to `50-50` AND writes the change to the audit log"),
         ("Rollout", "Checks fail", "WHEN an operator advances a rollout AND the health checks do not pass THEN the service sets the rollout stage to `halted` AND alerts the owner of the flag"),
         ("Environments", "Known environment", "WHEN an operator copies a flag AND the target is one of `staging`, `prod-eu` or `prod-us` THEN the service creates the flag in the target"),
         ("Environments", "Unknown environment", "WHEN an operator copies a flag AND the target is not one of `staging`, `prod-eu` or `prod-us` THEN the service answers with status 404"),
         ("History", "History shown", "WHEN an operator asks for the history of a flag THEN the service lists every change of the flag with its author"),
         ("Archiving", "Flag unused", "WHEN an operator archives a flag AND no client asked for the flag in the last 30 days THEN the service moves the flag to the archive"),
         ("Archiving", "Flag in use", "WHEN an operator archives a flag AND a client asked for the flag in the last 30 days THEN the service refuses with \"flag is in use\""),
         ("Limits", "Third failed rollout", "WHEN the health checks of a rollout fail for the third time THEN the service sends a report to the owner of the flag")],
        ("Bold rollouts", "Advance anyway", "WHEN an operator advances a rollout AND the health checks do not pass THEN the service sets the rollout stage to `50-50`"), 4,
        ("Freeze", "Release freeze", "WHEN a release freeze is in force THEN the service does not create any flag in a target"), 5,
        9, [1, 3, 5, 8]),
}

def _spec18(intro: str, rules: list, direct: tuple, direct_with: int, limit: tuple, other: tuple,
            second_case: int, covered: list) -> dict:
    """One eval18 spec: 7 scenarios and its four planted versions.

    direct, direct_with  the scenario that the direct version adds, and the number of the
                         scenario it clashes with (numbers count from 1, in the document)
    limit                (number, scenario): the scenario with a limit, reworded for ambiguity1
    other                (kind, number, scenario): the scenario reworded for ambiguity2, and the
                         kind of its ambiguity ("only", "ifscope" or "andor")
    second_case          the scenario that the gap version removes: the second of two
                         complementary cases
    covered              the scenarios whose event has both of its cases in the clean spec
    """
    kind, number, reworded = other
    return {"format": "openspec", "intro": intro, "rules": rules, "covered": covered,
            "variants": {"direct": ({"add": direct}, {"conflicts": [[direct_with, len(rules) + 1]]}),
                         "ambiguity1": ({"replace": {limit[0]: limit[1]}}, {"kind": "boundary", "ambiguous": [limit[0]]}),
                         "ambiguity2": ({"replace": {number: reworded}}, {"kind": kind, "ambiguous": [number]}),
                         "gap": ({"remove": second_case}, {"gaps": [second_case - 1]})}}


SPECS18 = {
    "vault": _spec18(
        "A command-line tool, `vlt`, keeps the secrets of a team.",
        [("Read", "Secret exists", "WHEN the user runs `vlt get <name>` AND the secret exists THEN the tool prints the value of the secret AND writes the access to the audit log"),
         ("Read", "Secret missing", "WHEN the user runs `vlt get <name>` AND the secret does not exist THEN the tool prints \"no such secret\" AND exits with code 4"),
         ("Write", "Secret stored", "WHEN the user runs `vlt set <name>` THEN the tool stores the new value AND keeps the previous value as a version"),
         ("Lock", "Wrong passphrase", "WHEN the user enters a wrong passphrase for the third time THEN the tool locks the vault"),
         ("Rotation", "Old secret", "WHEN a secret is older than 90 days THEN the tool marks the secret as `stale`"),
         ("Sharing", "Receiver in the team", "WHEN the user runs `vlt share <name>` AND the receiver is a member of the team THEN the tool sends the secret to the receiver"),
         ("Sharing", "Receiver not in the team", "WHEN the user runs `vlt share <name>` AND the receiver is not a member of the team THEN the tool refuses with \"receiver is not in the team\"")],
        ("Offline", "Empty answer", "WHEN the user runs `vlt get <name>` AND the secret does not exist THEN the tool prints an empty value AND exits with code 0"), 2,
        (5, ("Rotation", "Old secret", "WHEN the age of a secret reaches 90 days THEN the tool marks the secret as `stale`")),
        ("only", 6, ("Sharing", "Receiver in the team", "WHEN the user runs `vlt share <name>` THEN the tool sends the secret to the receiver only if the receiver is a member of the team")),
        7, [1, 6]),
    "scheduler": _spec18(
        "A service runs the jobs of a team at the times they ask for.",
        [("Start", "Worker free", "WHEN a job is due AND a worker is free THEN the service starts the job AND sets the job state to `running`"),
         ("Start", "No worker free", "WHEN a job is due AND no worker is free THEN the service puts the job in the queue AND sets the job state to `waiting`"),
         ("Finish", "Job succeeds", "WHEN a job exits with code 0 THEN the service sets the job state to `done` AND stores the output"),
         ("Finish", "Job fails", "WHEN a job exits with a code other than 0 THEN the service sets the job state to `failed` AND sends the log to the owner"),
         ("Timeouts", "Job too long", "WHEN a job runs for more than 60 minutes THEN the service stops the job"),
         ("Retries", "Third failure", "WHEN a job fails for the third time in a row THEN the service disables the job"),
         ("Pause", "Schedule paused", "WHEN the owner pauses a schedule THEN the service shows the schedule as `paused` AND writes the pause to the history")],
        ("Overload", "Drop the job", "WHEN a job is due AND no worker is free THEN the service drops the job AND sets the job state to `skipped`"), 2,
        (5, ("Timeouts", "Job too long", "WHEN the run time of a job reaches 60 minutes THEN the service stops the job")),
        ("ifscope", 4, ("Finish", "Job fails", "WHEN a job exits with a code other than 0 THEN the service sets the job state to `failed` and sends the log to the owner if the owner asked for alerts")),
        2, [1]),
    "webhooks": _spec18(
        "A service delivers the events of an application to the addresses of its customers.",
        [("Delivery", "Endpoint answers", "WHEN the service sends an event AND the endpoint answers with status 200 THEN the service marks the delivery as `delivered`"),
         ("Delivery", "Endpoint fails", "WHEN the service sends an event AND the endpoint does not answer with status 200 THEN the service marks the delivery as `failed` AND schedules another attempt"),
         ("Signing", "Secret set", "WHEN a customer sets a signing secret THEN the service signs every event with the secret AND adds the header `X-Signature`"),
         ("Retries", "Attempts used up", "WHEN the delivery of an event fails for the fifth time THEN the service disables the endpoint AND sends an email to the customer"),
         ("Retention", "Old events", "WHEN an event is older than 30 days THEN the service deletes the payload of the event"),
         ("Replay", "Payload stored", "WHEN a customer replays an event AND the payload is still stored THEN the service sends the event again"),
         ("Replay", "Payload gone", "WHEN a customer replays an event AND the payload is not stored any more THEN the service answers with status 410")],
        ("Lenient", "Any answer counts", "WHEN the service sends an event AND the endpoint does not answer with status 200 THEN the service marks the delivery as `delivered`"), 2,
        (5, ("Retention", "Old events", "WHEN the age of an event reaches 30 days THEN the service deletes the payload of the event")),
        ("andor", 6, ("Replay", "Payload stored", "WHEN a customer replays an event AND the payload is still stored or the customer has the archive plan and the event is at most a year old THEN the service sends the event again")),
        7, [1, 6]),
    "linter": _spec18(
        "A command-line tool, `lnt`, checks the source files of a project.",
        [("Check", "Clean files", "WHEN the user runs `lnt check` AND no file has a finding THEN the tool prints \"all files pass\" AND exits with code 0"),
         ("Check", "Findings", "WHEN the user runs `lnt check` AND a file has a finding THEN the tool prints each finding with its file and line AND exits with code 1"),
         ("Fix", "Automatic fix", "WHEN the user runs `lnt fix` AND the finding has an automatic fix THEN the tool rewrites the file AND keeps a copy with the suffix `.orig`"),
         ("Fix", "No automatic fix", "WHEN the user runs `lnt fix` AND the finding has no automatic fix THEN the tool leaves the file unchanged AND lists the finding as `manual`"),
         ("Configuration", "Unknown rule", "WHEN the configuration names a rule that does not exist THEN the tool prints the name of the rule AND exits with code 2"),
         ("Cache", "Large cache", "WHEN the cache is larger than 500 megabytes THEN the tool deletes the oldest entries"),
         ("Ignoring", "File ignored", "WHEN the user runs `lnt ignore <file>` THEN the tool adds the file to `.lntignore`")],
        ("Soft mode", "Warnings only", "WHEN the user runs `lnt check` AND a file has a finding THEN the tool prints a summary AND exits with code 0"), 2,
        (6, ("Cache", "Large cache", "WHEN the size of the cache reaches 500 megabytes THEN the tool deletes the oldest entries")),
        ("only", 3, ("Fix", "Automatic fix", "WHEN the user runs `lnt fix` THEN the tool rewrites the file only if the finding has an automatic fix")),
        4, [1, 3]),
    "migrate": _spec18(
        "A command-line tool, `mig`, applies the schema changes of an application to its database.",
        [("Apply", "Change pending", "WHEN the user runs `mig up` AND a change is pending THEN the tool applies the change AND records it in the table `schema_history`"),
         ("Apply", "Nothing pending", "WHEN the user runs `mig up` AND no change is pending THEN the tool prints \"database is up to date\" AND exits with code 0"),
         ("Revert", "Reversible change", "WHEN the user runs `mig down` AND the last change is reversible THEN the tool reverts the change AND removes it from the table `schema_history`"),
         ("Revert", "Irreversible change", "WHEN the user runs `mig down` AND the last change is not reversible THEN the tool prints \"cannot revert\" AND exits with code 5"),
         ("Locking", "Lock held long", "WHEN another process holds the migration lock for more than 10 minutes THEN the tool prints the owner of the lock"),
         ("Checks", "Edited change", "WHEN an applied change was edited afterwards THEN the tool prints the name of the change AND exits with code 6"),
         ("Status", "Status shown", "WHEN the user runs `mig status` THEN the tool lists every change with its state")],
        ("Strict", "Fail when idle", "WHEN the user runs `mig up` AND no change is pending THEN the tool prints \"nothing to apply\" AND exits with code 1"), 2,
        (5, ("Locking", "Lock held long", "WHEN the time that another process holds the migration lock reaches 10 minutes THEN the tool prints the owner of the lock")),
        ("ifscope", 6, ("Checks", "Edited change", "WHEN an applied change was edited afterwards THEN the tool prints the name of the change and exits with code 6 if the flag `--strict` is set")),
        4, [1, 3]),
    "pager": _spec18(
        "A service calls the engineers on duty when an alert comes in.",
        [("Paging", "Engineer on duty", "WHEN an alert comes in AND an engineer is on duty THEN the service pages the engineer AND sets the alert state to `paged`"),
         ("Paging", "Nobody on duty", "WHEN an alert comes in AND no engineer is on duty THEN the service pages the team lead AND sets the alert state to `escalated`"),
         ("Acknowledging", "Alert acknowledged", "WHEN an engineer acknowledges an alert THEN the service sets the alert state to `acknowledged` AND stops the reminders"),
         ("Reminders", "No answer", "WHEN a page is not acknowledged for more than 15 minutes THEN the service pages the next engineer in the rota"),
         ("Resolving", "Alert resolved", "WHEN an engineer resolves an alert THEN the service sets the alert state to `resolved` AND writes the duration to the report"),
         ("Rota", "Swap accepted", "WHEN an engineer asks for a swap AND the other engineer accepts THEN the service exchanges the two shifts in the rota"),
         ("Rota", "Swap not accepted", "WHEN an engineer asks for a swap AND the other engineer does not accept THEN the service keeps the rota AND informs the engineer")],
        ("Silence", "Nobody to wake", "WHEN an alert comes in AND no engineer is on duty THEN the service sets the alert state to `ignored`"), 2,
        (4, ("Reminders", "No answer", "WHEN the time without an acknowledgement of a page reaches 15 minutes THEN the service pages the next engineer in the rota")),
        ("only", 6, ("Rota", "Swap accepted", "WHEN an engineer asks for a swap THEN the service exchanges the two shifts in the rota only if the other engineer accepts")),
        7, [1, 6]),
}

def _spec19(intro: str, rules: list, direct: tuple, direct_with: int, overlap1: tuple, overlap1_with: int,
            overlap2: tuple, overlap2_with: int, second_case: int, covered: list) -> dict:
    """One eval19 spec: 8 scenarios and its four planted versions.

    The last two scenarios are the pair whose conditions exclude each other by
    their meaning; nothing is expected about them.

    direct, direct_with      the scenario that the direct version adds, and the number of the
                             scenario it clashes with (numbers count from 1, in the document)
    overlap1, overlap1_with  the same for a scenario whose condition is a mode of the system
    overlap2, overlap2_with  the same for a scenario whose condition is about the thing that
                             the existing scenario is about
    second_case              the scenario that the gap version removes: the second of two
                             complementary cases
    covered                  the scenarios whose event has both of its cases in the clean spec
    """
    added = len(rules) + 1
    return {"format": "openspec", "intro": intro, "rules": rules, "covered": covered,
            "variants": {"direct": ({"add": direct}, {"conflicts": [[direct_with, added]]}),
                         "overlap1": ({"add": overlap1}, {"conflicts": [[overlap1_with, added]]}),
                         "overlap2": ({"add": overlap2}, {"conflicts": [[overlap2_with, added]]}),
                         "gap": ({"remove": second_case}, {"gaps": [second_case - 1]})}}


SPECS19 = {
    "playlists": _spec19(
        "A service keeps the playlists of its users.",
        [("Adding", "Track available", "WHEN a user adds a track to a playlist AND the track is available in the country of the user THEN the service appends the track to the playlist AND sets the track state to `playable`"),
         ("Adding", "Track not available", "WHEN a user adds a track to a playlist AND the track is not available in the country of the user THEN the service appends the track to the playlist AND sets the track state to `greyed out`"),
         ("Sharing", "Public playlist", "WHEN a user asks for a share link AND the playlist is public THEN the service answers with status 200 AND returns the link of the playlist"),
         ("Sharing", "Private playlist", "WHEN a user asks for a share link AND the playlist is not public THEN the service answers with status 403"),
         ("Deleting", "Playlist deleted", "WHEN a user deletes a playlist THEN the service moves the playlist to the trash"),
         ("Offline", "Kept on the device", "WHEN a playlist is marked for offline use THEN the service keeps the tracks of the playlist on the device"),
         ("Cover", "Empty playlist", "WHEN a playlist has no tracks THEN the service sets the cover of the playlist to `blank`"),
         ("Cover", "Album image", "WHEN the first track of a playlist has an album image THEN the service sets the cover of the playlist to `album`")],
        ("Open links", "Link for everyone", "WHEN a user asks for a share link AND the playlist is not public THEN the service answers with status 200"), 4,
        ("Storage", "Device almost full", "WHEN the storage of the device is almost full THEN the service keeps no tracks of any playlist on the device"), 6,
        ("Followers", "Followed playlist", "WHEN a playlist is followed by other users THEN the service does not move the playlist to the trash"), 5,
        4, [1, 3]),
    "greenhouse": _spec19(
        "A controller runs the vents, the pump and the lamps of a greenhouse.",
        [("Vents", "Hot and calm", "WHEN the air in the greenhouse becomes too hot AND the wind is calm THEN the controller opens the roof vents"),
         ("Vents", "Hot and windy", "WHEN the air in the greenhouse becomes too hot AND the wind is not calm THEN the controller keeps the roof vents closed AND starts the fans"),
         ("Watering", "Soil dry", "WHEN the morning check runs AND the soil is dry THEN the controller starts the pump"),
         ("Watering", "Soil not dry", "WHEN the morning check runs AND the soil is not dry THEN the controller leaves the pump off"),
         ("Lamps", "Dark day", "WHEN the daylight sensor reports a dark day THEN the controller switches the grow lamps on"),
         ("Frost", "Frost forecast", "WHEN frost is forecast for the night THEN the controller sets the heater mode to `night`"),
         ("Tank light", "Tank empty", "WHEN the water tank is empty THEN the controller sets the tank light to `red`"),
         ("Tank light", "Water frozen", "WHEN the water in the tank is frozen THEN the controller sets the tank light to `blue`")],
        ("Extra watering", "Water anyway", "WHEN the morning check runs AND the soil is not dry THEN the controller starts the pump"), 4,
        ("Tariff", "Peak price", "WHEN the price of electricity is at its daily peak THEN the controller switches the grow lamps off"), 5,
        ("Service", "Heater in service", "WHEN the heater is in its yearly service THEN the controller sets the heater mode to `off`"), 6,
        4, [1, 3]),
    "holds": _spec19(
        "A library system keeps the books that readers have asked for on a hold shelf.",
        [("Placing", "Copy in the branch", "WHEN a reader places a hold AND a copy is in the branch THEN the system puts the copy on the hold shelf AND sends the pickup message"),
         ("Placing", "No copy in the branch", "WHEN a reader places a hold AND no copy is in the branch THEN the system adds the reader to the waiting list"),
         ("Pickup", "Card valid", "WHEN a reader scans a card at the hold shelf AND the card is valid THEN the system checks the book out to the reader"),
         ("Pickup", "Card not valid", "WHEN a reader scans a card at the hold shelf AND the card is not valid THEN the system checks no book out to the reader AND shows \"see the desk\""),
         ("Shelf", "Shelf label", "WHEN a copy is put on the hold shelf THEN the system prints a label with the name of the reader"),
         ("Transfer", "Other branch", "WHEN a reader asks to collect a hold at another branch THEN the system sends the book to that branch"),
         ("Notice", "No holds", "WHEN a reader has no holds THEN the system sets the pickup notice of the reader to `none`"),
         ("Notice", "Hold ready", "WHEN a hold of a reader is ready on the shelf THEN the system sets the pickup notice of the reader to `ready`")],
        ("Closed list", "No waiting", "WHEN a reader places a hold AND no copy is in the branch THEN the system does not add the reader to the waiting list AND shows \"not available\""), 2,
        ("Renovation", "Branch closed", "WHEN a branch is closed for renovation THEN the system sends no book to that branch"), 6,
        ("Fines", "Account blocked", "WHEN the account of the reader is blocked for unpaid fines THEN the system checks no book out to the reader"), 3,
        4, [1, 3]),
    "gates": _spec19(
        "A gate system lets visitors into a stadium.",
        [("Entry", "Ticket valid", "WHEN a visitor scans a ticket AND the ticket is valid for the match of the day THEN the gate opens the turnstile AND marks the ticket as used"),
         ("Entry", "Ticket not valid", "WHEN a visitor scans a ticket AND the ticket is not valid for the match of the day THEN the gate keeps the turnstile closed AND shows \"ticket not valid\""),
         ("Bags", "Bag within the limit", "WHEN a steward checks a bag AND the bag is within the size limit THEN the gate prints a bag tag"),
         ("Bags", "Bag too large", "WHEN a steward checks a bag AND the bag is not within the size limit THEN the gate prints a cloakroom slip"),
         ("Board", "Stand full", "WHEN the last free seat of a stand is taken THEN the gate shows the stand as full on the board"),
         ("Re-entry", "Visitor leaves", "WHEN a visitor leaves through the turnstile THEN the gate issues a re-entry pass"),
         ("Lane sign", "No match", "WHEN no match is scheduled for the day THEN the gate sets the lane sign to `closed`"),
         ("Lane sign", "Match started", "WHEN the match of the day has started THEN the gate sets the lane sign to `late entry`")],
        ("Open doors", "Let everyone in", "WHEN a visitor scans a ticket AND the ticket is not valid for the match of the day THEN the gate opens the turnstile"), 2,
        ("Evacuation", "Stadium evacuated", "WHEN the stadium is being evacuated THEN the gate issues no re-entry pass"), 6,
        ("Banned", "Ticket holder banned", "WHEN the holder of a ticket is on the list of banned visitors THEN the gate keeps the turnstile closed"), 1,
        4, [1, 3]),
    "photos": _spec19(
        "A command-line tool, `pho`, keeps the photos of a family in albums.",
        [("Import", "New photo", "WHEN the user runs `pho import <file>` AND the photo is not in the archive THEN the tool copies the photo into the archive AND prints the id of the photo"),
         ("Import", "Known photo", "WHEN the user runs `pho import <file>` AND the photo is already in the archive THEN the tool copies nothing AND prints \"already imported\""),
         ("Export", "Album exists", "WHEN the user runs `pho export <album>` AND the album exists THEN the tool writes a zip file of the album AND exits with code 0"),
         ("Export", "Album missing", "WHEN the user runs `pho export <album>` AND the album does not exist THEN the tool prints \"no such album\" AND exits with code 3"),
         ("Tags", "Tag added", "WHEN the user runs `pho tag <photo> <word>` THEN the tool adds the word to the tags of the photo"),
         ("Sharing", "Album shared", "WHEN the user runs `pho share <album>` THEN the tool creates a public link for the album"),
         ("Thumbnail", "Empty album", "WHEN an album has no photos THEN the tool sets the thumbnail of the album to `placeholder`"),
         ("Thumbnail", "Video first", "WHEN the newest photo of an album is a video still THEN the tool sets the thumbnail of the album to `video`")],
        ("Lenient export", "Empty archive file", "WHEN the user runs `pho export <album>` AND the album does not exist THEN the tool writes an empty zip file AND exits with code 0"), 4,
        ("Read-only", "Archive read-only", "WHEN the archive is in read-only mode THEN the tool creates no public link for any album"), 6,
        ("Locked photos", "Photo locked", "WHEN a photo is marked as locked THEN the tool adds no word to the tags of the photo"), 5,
        4, [1, 3]),
    "freezers": _spec19(
        "A monitor watches the freezers of a laboratory.",
        [("Door", "Closed in time", "WHEN a freezer door is opened AND it is closed again within a minute THEN the monitor writes the opening to the log"),
         ("Door", "Left open", "WHEN a freezer door is opened AND it is not closed again within a minute THEN the monitor writes the opening to the log AND sounds the door alarm"),
         ("Readings", "In range", "WHEN a temperature reading arrives AND the reading is within the range of the freezer THEN the monitor stores the reading"),
         ("Readings", "Out of range", "WHEN a temperature reading arrives AND the reading is not within the range of the freezer THEN the monitor stores the reading AND pages the technician on duty"),
         ("Samples", "Sample registered", "WHEN a researcher registers a sample THEN the monitor assigns the sample a shelf position"),
         ("Defrost", "Defrost due", "WHEN a freezer has run for half a year without a defrost THEN the monitor puts a defrost on the calendar"),
         ("Status light", "Switched off", "WHEN a freezer is switched off THEN the monitor sets the status light of the freezer to `grey`"),
         ("Status light", "Compressor running", "WHEN the compressor of a freezer is running THEN the monitor sets the status light of the freezer to `green`")],
        ("Quiet nights", "No page", "WHEN a temperature reading arrives AND the reading is not within the range of the freezer THEN the monitor stores the reading AND does not page the technician on duty"), 4,
        ("Studies", "Running study", "WHEN a freezer holds the samples of a running study THEN the monitor puts no defrost on the calendar"), 6,
        ("Capacity", "Shelves full", "WHEN every shelf of the freezers is full THEN the monitor assigns the sample no shelf position"), 5,
        4, [1, 3]),
}

SPECS34 = {
    "sauna": {
        "format": "ears",
        "intro": "As the attendant of a public sauna, I want the sauna controller to run the rooms, so that guests are safe.",
        "rules": [
            "WHEN a guest books a sauna room AND a room is free, THE Sauna Controller SHALL unlock the room for the guest.",
            "WHEN a guest books a sauna room AND no room is free, THE Sauna Controller SHALL offer the guest the next free hour.",
            "WHEN a guest presses the help button, THE Sauna Controller SHALL call the attendant.",
            "WHEN the door of a room is left open for the third time in a day, THE Sauna Controller SHALL show a reminder on the door.",
            "WHEN the humidity in a room is above 60 percent, THE Sauna Controller SHALL start the fan.",
        ],
        "variants": {
            "direct": ({"add": "WHEN a guest presses the help button, THE Sauna Controller SHALL leave the attendant undisturbed."},
                       {"conflicts": [[3, 6]]}),
            "overlap": ({"add": "WHILE the rooms are being disinfected, THE Sauna Controller SHALL keep every room locked."},
                        {"conflicts": [[1, 6]]}),
            # boundary: at exactly 60 percent only, or from 60 percent on?
            "ambiguity1": ({"replace": {5: "WHEN the humidity in a room is 60 percent, THE Sauna Controller SHALL start the fan."}},
                           {"kind": "boundary", "ambiguous": [5]}),
            # "only": must the room be unlocked when one is free, or is it merely not unlocked otherwise?
            "ambiguity2": ({"replace": {1: "WHEN a guest books a sauna room, THE Sauna Controller SHALL unlock the room for the guest only if a room is free."}},
                           {"kind": "only", "ambiguous": [1]}),
            "gap": ({"remove": 2}, {"gaps": [1]}),
        },
        "covered": [1],
    },
    "chess": {
        "format": "openspec",
        "intro": "Players enter the tournaments of a chess club and report their results.",
        "rules": [
            ("Entry", "Place free", "WHEN a player enters a tournament AND a place is free THEN the system adds the player to the starting list"),
            ("Entry", "Tournament full", "WHEN a player enters a tournament AND no place is free THEN the system puts the player on the reserve list"),
            ("Results", "Result reported", "WHEN a player reports the result of a game THEN the system records the result and publishes it on the club board"),
            ("Fair play", "Second late arrival", "WHEN a player arrives late for a game for the second time in a tournament THEN the system informs the arbiter"),
            ("Clocks", "Long game", "WHEN a game has lasted more than 4 hours THEN the system asks the arbiter to adjourn the game"),
        ],
        "variants": {
            "direct": ({"add": ("Privacy", "Result kept private", "WHEN a player reports the result of a game THEN the system keeps the result out of public view")},
                       {"conflicts": [[3, 6]]}),
            "overlap": ({"add": ("Pairings", "Pairings being drawn", "WHEN the arbiter is drawing the pairings THEN the system admits nobody to the starting list")},
                        {"conflicts": [[1, 6]]}),
            # scope: (more than 4 hours or a break is asked for) and both agree, or more than 4 hours or (asked and agreed)?
            "ambiguity1": ({"replace": {5: ("Clocks", "Long game", "WHEN a game has lasted more than 4 hours or a player asks for a break and both players agree THEN the system asks the arbiter to adjourn the game")}},
                           {"kind": "and/or", "ambiguous": [5]}),
            # "if": is the result always recorded, or only when the opponent confirms it?
            "ambiguity2": ({"replace": {3: ("Results", "Result reported", "WHEN a player reports the result of a game THEN the system records the result and publishes it on the club board if the opponent confirms it")}},
                           {"kind": "if", "ambiguous": [3]}),
            "gap": ({"remove": 2}, {"gaps": [1]}),
        },
        "covered": [1],
    },
    "windmill": {
        "format": "ears",
        "intro": "As the miller of a working windmill, I want the mill controller to run the sails and the stones, so that flour is ground safely.",
        "rules": [
            "WHEN a farmer delivers grain AND the grain is dry, THE Mill Controller SHALL pour the grain into the hopper.",
            "WHEN a farmer delivers grain AND the grain is not dry, THE Mill Controller SHALL send the grain to the drying floor.",
            "WHEN the wind rises above force 7, THE Mill Controller SHALL turn the sails out of the wind.",
            "WHEN a millstone runs hot for the second time in a week, THE Mill Controller SHALL ask for the stone to be dressed.",
            "WHEN the flour bin is more than 90 percent full, THE Mill Controller SHALL stop the stones.",
        ],
        "variants": {
            "direct": ({"add": "WHEN the wind rises above force 7, THE Mill Controller SHALL keep the sails facing the wind."},
                       {"conflicts": [[3, 6]]}),
            "overlap": ({"add": "WHILE the hopper is being cleaned, THE Mill Controller SHALL keep all grain out of the hopper."},
                        {"conflicts": [[1, 6]]}),
            # boundary: at exactly 90 percent only, or from 90 percent on?
            "ambiguity1": ({"replace": {5: "WHEN the flour bin is 90 percent full, THE Mill Controller SHALL stop the stones."}},
                           {"kind": "boundary", "ambiguous": [5]}),
            # "only": must dry grain be poured in, or is grain merely kept out when it is not dry?
            "ambiguity2": ({"replace": {1: "WHEN a farmer delivers grain, THE Mill Controller SHALL pour the grain into the hopper only if the grain is dry."}},
                           {"kind": "only", "ambiguous": [1]}),
            "gap": ({"remove": 2}, {"gaps": [1]}),
        },
        "covered": [1],
    },
    "fishmarket": {
        "format": "openspec",
        "intro": "Fishers land their catch at a fish market, and buyers bid for it.",
        "rules": [
            ("Landing", "Catch passes", "WHEN a fisher lands a box of fish AND the box passes the freshness test THEN the system puts the box up for auction"),
            ("Landing", "Catch fails", "WHEN a fisher lands a box of fish AND the box does not pass the freshness test THEN the system sends the box to the fishmeal plant"),
            ("Auction", "Box sold", "WHEN a buyer wins the auction of a box THEN the system bills the buyer and releases the box to the buyer"),
            ("Complaints", "Third complaint", "WHEN a buyer complains about a fisher for the third time in a year THEN the system informs the market board"),
            ("Cooling", "Warm hall", "WHEN the temperature in the hall is above 4 degrees THEN the system switches the cooling on"),
        ],
        "variants": {
            "direct": ({"add": ("Quarantine", "Box held", "WHEN a buyer wins the auction of a box THEN the system holds the box back in the hall")},
                       {"conflicts": [[3, 6]]}),
            "overlap": ({"add": ("Inspection", "Inspection day", "WHEN the food inspector is checking the hall THEN the system puts no box up for auction")},
                        {"conflicts": [[1, 6]]}),
            # scope: (above 4 degrees or doors open) and an auction runs, or above 4 degrees or (doors open and an auction runs)?
            "ambiguity1": ({"replace": {5: ("Cooling", "Warm hall", "WHEN the temperature in the hall is above 4 degrees or the doors are open and an auction is running THEN the system switches the cooling on")}},
                           {"kind": "and/or", "ambiguous": [5]}),
            # "if": is the buyer always billed, or only a buyer with a cold van?
            "ambiguity2": ({"replace": {3: ("Auction", "Box sold", "WHEN a buyer wins the auction of a box THEN the system bills the buyer and releases the box to the buyer if the buyer has a cold van")}},
                           {"kind": "if", "ambiguous": [3]}),
            "gap": ({"remove": 2}, {"gaps": [1]}),
        },
        "covered": [1],
    },
}

SETS = {"eval": SPECS, "eval2": SPECS2, "eval3": SPECS3, "eval4": SPECS4, "eval5": SPECS5,
        "eval6": SPECS6, "eval7": SPECS7, "eval8": SPECS8, "eval9": SPECS9, "eval10": SPECS10,
        "eval12": SPECS12, "size": SPECS_SIZE, "size2": SPECS_SIZE2, "eval16": SPECS16, "eval17": SPECS17,
        "eval18": SPECS18, "eval19": SPECS19, "eval34": SPECS34}


def _project13(capabilities: tuple, first, second, doors, pair, single, ban, notice, added, removal: dict) -> dict:
    """One eval13 project from its nine existing scenarios and what the changes say.

    capabilities  the names of its two spec files, with their purpose: ((name, purpose), (name, purpose))
    first, second two requirements with one scenario each: the two complementary cases of one event
    doors         a requirement with two complementary scenarios; its first one is in the old conflict
    pair          a requirement with two complementary scenarios (the "narrowed" change drops the second)
    single        the only requirement for its event (the "retired" change removes it)
    ban           a state requirement that forbids what the first scenario of `doors` demands: the old conflict
    notice        a state requirement, and the words that the "modified" change adds to it: it then
                  forbids what `first` demands
    added         the requirement that the "clean" change adds
    removal       the words for the changes: their names and reasons, and the reworded sibling scenario
    """
    (a, a_purpose), (b, b_purpose) = capabilities
    notice_requirement, notice_extra = notice

    def name(capability: str, requirement: tuple, scenario: int = 0) -> str:
        return f"{capability}/{requirement[0]}/{requirement[2][scenario][0]}"

    old = [[name(a, doors), name(b, ban)]]
    notice_name, notice_sentence, [(notice_scenario, notice_text)] = notice_requirement
    reworded = (doors[0], doors[1], [doors[2][0], (doors[2][1][0], doors[2][1][1] + removal["sibling_extra"])])
    changes = {
        "clean": {"name": removal["clean"][0], "why": removal["clean"][1],
                  "delta": {b: {"ADDED": [added]}},
                  "expected": {"covered": [name(b, added, 0), name(b, added, 1)], "nothing": True}},
        "modified": {"name": removal["modified"][0], "why": removal["modified"][1],
                     "delta": {b: {"MODIFIED": [(notice_name, notice_sentence,
                                                 [(notice_scenario, notice_text + notice_extra)])]}},
                     "expected": {"conflicts": [[name(b, notice_requirement), name(a, first)]]}},
        "removed": {"name": removal["removed"][0], "why": removal["removed"][1],
                    "delta": {a: {"REMOVED": [(second[0], removal["removed"][1], "None.")]}},
                    "expected": {"gaps": [name(a, first)]}},
        "narrowed": {"name": removal["narrowed"][0], "why": removal["narrowed"][1], "narrow": (b, pair[0])},
        "retired": {"name": removal["retired"][0], "why": removal["retired"][1],
                    "delta": {b: {"REMOVED": [(single[0], removal["retired"][1], "None.")]}},
                    "expected": {"nothing": True}},
        "sibling": {"name": removal["sibling"][0], "why": removal["sibling"][1],
                    "delta": {a: {"MODIFIED": [reworded]}},
                    "expected": {"nothing": True}},
    }
    return {"specs": {a: (a_purpose, [first, second, doors]), b: (b_purpose, [pair, single, ban, notice_requirement])},
            "old": old, "changes": changes}


PROJECTS13 = {
    "dorm": _project13(
        (("rooms", "Students move into a dormitory and open their rooms with a card."),
         ("house", "What the dormitory offers besides the rooms, and when it is closed.")),
        ("Move-in with deposit", "The system SHALL hand out a room when the deposit is paid.", [
            ("Deposit paid", "WHEN a student arrives to move in AND the deposit is paid THEN the system assigns a room and activates the student's card")]),
        ("Move-in without deposit", "The system SHALL hold back the room until the deposit is paid.", [
            ("Deposit not paid", "WHEN a student arrives to move in AND the deposit is not paid THEN the system sends the student to the housing office")]),
        ("Room doors", "The system SHALL control the room doors by card.", [
            ("Valid card", "WHEN a student holds the card to a room door AND the card is valid for that room THEN the system unlocks the room door"),
            ("Other card", "WHEN a student holds the card to a room door AND the card is not valid for that room THEN the system keeps the room door locked")]),
        ("Guests", "The system SHALL register overnight guests.", [
            ("Guest nights left", "WHEN a student registers an overnight guest AND the student has guest nights left THEN the system issues a guest pass"),
            ("No guest nights left", "WHEN a student registers an overnight guest AND the student has no guest nights left THEN the system refuses the registration")]),
        ("Bicycle cellar", "The system SHALL manage the bicycle cellar.", [
            ("Place in the cellar", "WHEN a student asks for a place in the bicycle cellar THEN the system assigns a stand and adds the student to the cellar list")]),
        ("Winter break", "The system SHALL close the house over the winter break.", [
            ("House closed", "WHEN the house is closed for the winter break THEN the system does not unlock any room door")]),
        (("Fire drills", "The system SHALL announce fire drills.", [
            ("Drill running", "WHEN a fire drill is running THEN the system shows a notice on the hall screens")]),
         " and does not assign any room"),
        ("Registered mail", "The system SHALL tell students about registered mail.", [
            ("Student in the house", "WHEN registered mail arrives for a student AND the student is in the house THEN the system informs the student at once"),
            ("Student away", "WHEN registered mail arrives for a student AND the student is not in the house THEN the system keeps the mail at the desk and sends an email")]),
        {"clean": ("add-registered-mail", "Registered letters were left lying at the desk for weeks."),
         "modified": ("no-move-in-during-drills", "A student moved in during a fire drill and was not counted."),
         "removed": ("drop-housing-office-referral", "The housing office has closed its counter."),
         "narrowed": ("drop-guest-refusal", "Refusals are now handled by the house tutors."),
         "retired": ("close-bicycle-cellar", "The bicycle cellar is turned into a storage room."),
         "sibling": ("record-door-attempts", "Security wants to know about attempts with a wrong card."),
         "sibling_extra": " and records the attempt"}),
    "courses": _project13(
        (("enrolment", "People enrol in the courses of a language school and pay for them."),
         ("school", "Lessons, certificates, and what the school announces.")),
        ("Enrolment with a test", "The system SHALL place people by their test result.", [
            ("Test taken", "WHEN a person enrols in a course AND the person has taken the placement test THEN the system assigns the person to a group and sends the timetable")]),
        ("Enrolment without a test", "The system SHALL ask new people to take the placement test.", [
            ("Test not taken", "WHEN a person enrols in a course AND the person has not taken the placement test THEN the system books a placement test for the person")]),
        ("Course fees", "The system SHALL collect the course fee.", [
            ("Card accepted", "WHEN a student pays the course fee AND the card is accepted THEN the system issues a receipt"),
            ("Card declined", "WHEN a student pays the course fee AND the card is not accepted THEN the system asks for another means of payment")]),
        ("Missed lessons", "The system SHALL handle lessons that a student cannot attend.", [
            ("Notice in time", "WHEN a student cancels a lesson AND the lesson is more than 24 hours away THEN the system offers a replacement lesson"),
            ("Late notice", "WHEN a student cancels a lesson AND the lesson is not more than 24 hours away THEN the system counts the lesson as taken")]),
        ("Certificates", "The system SHALL issue certificates.", [
            ("Course completed", "WHEN a student completes a course THEN the system issues a certificate of attendance")]),
        ("Audit", "The system SHALL freeze the books during an audit.", [
            ("Audit running", "WHEN the accounts of the school are being audited THEN the system does not issue any receipt")]),
        (("Teacher absence", "The system SHALL announce lessons that do not take place.", [
            ("Teacher ill", "WHEN a teacher is ill THEN the system shows the cancelled lessons in the app")]),
         " and does not assign anyone to a group"),
        ("Conversation club", "The system SHALL take sign-ups for the conversation club.", [
            ("Places left", "WHEN a student signs up for the conversation club AND places are left THEN the system adds the student to the club list"),
            ("Club full", "WHEN a student signs up for the conversation club AND no places are left THEN the system suggests the next club date")]),
        {"clean": ("add-conversation-club", "Students asked for a place to practise speaking."),
         "modified": ("no-new-groups-while-a-teacher-is-ill", "New students were put into groups that had no teacher."),
         "removed": ("drop-placement-test-booking", "Placement tests are now taken on the website before enrolment."),
         "narrowed": ("drop-late-notice-rule", "Counting a cancelled lesson as taken led to many complaints."),
         "retired": ("stop-certificates", "Certificates are issued by the examination board from now on."),
         "sibling": ("hold-place-after-declined-card", "Students lost their place when a card payment failed."),
         "sibling_extra": " and keeps the place for three days"}),
    "bloodbank": _project13(
        (("donors", "Donors check in to give blood and hear about their test results."),
         ("operations", "Orders of the hospitals, the fridges, and what the staff is told.")),
        ("Donors who may give", "The system SHALL admit donors who may give blood.", [
            ("Last donation long ago", "WHEN a donor checks in AND the last donation of the donor is more than 8 weeks ago THEN the system prints a donation form and calls the donor")]),
        ("Donors who must wait", "The system SHALL turn away donors who gave blood recently.", [
            ("Last donation recent", "WHEN a donor checks in AND the last donation of the donor is not more than 8 weeks ago THEN the system tells the donor the next possible date")]),
        ("Test results", "The system SHALL tell donors their test results.", [
            ("Normal result", "WHEN a test result arrives AND the result is normal THEN the system sends the donor a letter of thanks"),
            ("Abnormal result", "WHEN a test result arrives AND the result is not normal THEN the system asks the donor to call the doctor")]),
        ("Hospital orders", "The system SHALL serve the orders of the hospitals.", [
            ("In stock", "WHEN a hospital orders blood AND the blood group is in stock THEN the system reserves the units and prints a delivery note"),
            ("Not in stock", "WHEN a hospital orders blood AND the blood group is not in stock THEN the system asks the neighbouring blood bank")]),
        ("Fridges", "The system SHALL watch the fridges.", [
            ("Fridge too warm", "WHEN a fridge reports a temperature above 6 degrees THEN the system alerts the technician on duty")]),
        ("Postal strike", "The system SHALL hold back the post during a strike.", [
            ("Strike", "WHEN the postal service is on strike THEN the system does not send any letter")]),
        (("Stocktaking", "The system SHALL announce the stocktaking.", [
            ("Stocktaking running", "WHEN the stocktaking is running THEN the system shows a notice to the staff")]),
         " and does not print any donation form"),
        ("Donation drives", "The system SHALL plan donation drives at companies.", [
            ("Bus free", "WHEN a company asks for a donation drive AND the donation bus is free on that day THEN the system books the bus and confirms the date"),
            ("Bus not free", "WHEN a company asks for a donation drive AND the donation bus is not free on that day THEN the system offers the company another date")]),
        {"clean": ("add-donation-drives", "Companies ask for donation drives on their premises."),
         "modified": ("no-donations-during-stocktaking", "Donations taken during the stocktaking were counted twice."),
         "removed": ("drop-next-date-notice", "The donor app now shows the next possible date."),
         "narrowed": ("stop-asking-the-neighbours", "The neighbouring blood bank has closed."),
         "retired": ("retire-fridge-alarm", "The new fridges call the technician themselves."),
         "sibling": ("block-donors-with-abnormal-results", "A donor with an abnormal result came back and donated again."),
         "sibling_extra": " and blocks further donations"}),
    "permits": _project13(
        (("applications", "Builders apply for building permits and get a decision."),
         ("office", "Site visits, old files, and when the permit office holds back.")),
        ("Complete applications", "The system SHALL take in complete applications.", [
            ("All plans attached", "WHEN a builder submits an application AND all plans are attached THEN the system registers the application and assigns a case officer")]),
        ("Incomplete applications", "The system SHALL send back incomplete applications.", [
            ("Plans missing", "WHEN a builder submits an application AND not all plans are attached THEN the system returns the application to the builder")]),
        ("Decisions", "The system SHALL make decisions known.", [
            ("Permit granted", "WHEN a case officer decides an application AND the permit is granted THEN the system publishes the decision on the notice board"),
            ("Permit refused", "WHEN a case officer decides an application AND the permit is not granted THEN the system sends the reasons to the builder")]),
        ("Site visits", "The system SHALL plan site visits.", [
            ("Inspector available", "WHEN a case officer asks for a site visit AND an inspector is available that week THEN the system books the visit and informs the builder"),
            ("No inspector", "WHEN a case officer asks for a site visit AND no inspector is available that week THEN the system puts the visit on the waiting list")]),
        ("Old files", "The system SHALL fetch old files on request.", [
            ("File requested", "WHEN a citizen asks to see an old file THEN the system orders the file from the archive")]),
        ("Election silence", "The system SHALL publish nothing during an election campaign.", [
            ("Campaign running", "WHEN an election campaign is running THEN the system does not publish any decision on the notice board")]),
        (("Staff training", "The system SHALL announce days on which the office is closed for training.", [
            ("Office closed", "WHEN the office is closed for staff training THEN the system shows the closing on the website")]),
         " and does not register any application"),
        ("Objections", "The system SHALL take objections from neighbours.", [
            ("Period open", "WHEN a neighbour files an objection AND the objection period is open THEN the system adds the objection to the case"),
            ("Period over", "WHEN a neighbour files an objection AND the objection period is not open THEN the system rejects the objection and explains why")]),
        {"clean": ("add-objections", "Neighbours had no way to object online."),
         "modified": ("no-registration-on-training-days", "Applications that came in on training days got a wrong date."),
         "removed": ("drop-return-of-incomplete-applications", "Incomplete applications are now completed by phone."),
         "narrowed": ("drop-visit-waiting-list", "The waiting list for site visits was never looked at."),
         "retired": ("close-file-requests", "Old files are now public on the archive's own website."),
         "sibling": ("send-refusals-by-registered-mail", "Builders claimed they never got the reasons."),
         "sibling_extra": " by registered mail"}),
    "newsroom": _project13(
        (("articles", "Reporters hand in articles, and editors review and publish them."),
         ("desk", "Photos, corrections, and the state of the newsroom and its website.")),
        ("Articles with sources", "The system SHALL pass on articles that name their sources.", [
            ("Source list attached", "WHEN a reporter submits an article AND the article has a source list THEN the system sends the article to the editor on duty")]),
        ("Articles without sources", "The system SHALL send back articles that name no sources.", [
            ("No source list", "WHEN a reporter submits an article AND the article has no source list THEN the system returns the article to the reporter")]),
        ("Review", "The system SHALL act on the review of an editor.", [
            ("Approved", "WHEN an editor reviews an article AND the article is approved THEN the system publishes the article on the website"),
            ("Not approved", "WHEN an editor reviews an article AND the article is not approved THEN the system sends the notes of the editor to the reporter")]),
        ("Photos", "The system SHALL find photos for articles.", [
            ("Photo in the archive", "WHEN an editor asks for a photo AND a fitting photo is in the archive THEN the system attaches the photo to the article"),
            ("No photo in the archive", "WHEN an editor asks for a photo AND no fitting photo is in the archive THEN the system sends a request to the photo desk")]),
        ("Corrections", "The system SHALL follow up on errors that readers report.", [
            ("Error reported", "WHEN a reader reports an error in an article THEN the system opens a correction case for the article")]),
        ("Maintenance", "The system SHALL keep the website unchanged during maintenance.", [
            ("Maintenance mode", "WHEN the website is in maintenance mode THEN the system does not publish any article on the website")]),
        (("Night hours", "The system SHALL tell reporters whom to reach at night.", [
            ("No editor on duty", "WHEN no editor is on duty THEN the system shows the night contact to the reporters")]),
         " and does not send any article to the editor on duty"),
        ("Interview room", "The system SHALL plan the use of the interview room.", [
            ("Room free", "WHEN a reporter asks for the interview room AND the room is free at that time THEN the system books the room for the reporter"),
            ("Room not free", "WHEN a reporter asks for the interview room AND the room is not free at that time THEN the system offers the reporter the next free hour")]),
        {"clean": ("add-interview-room", "Two interviews were planned in the same room at the same time."),
         "modified": ("hold-articles-at-night", "Articles sent at night were lost in an empty inbox."),
         "removed": ("drop-return-of-unsourced-articles", "Source lists are now enforced by the editor program itself."),
         "narrowed": ("drop-photo-desk-requests", "The photo desk has been merged into the archive."),
         "retired": ("retire-reader-corrections", "Corrections are handled by the reader editor's own tool."),
         "sibling": ("back-to-draft-after-review", "Rejected articles stayed in the review queue."),
         "sibling_extra": " and sets the article back to draft"}),
    "makerspace": _project13(
        (("machines", "Members of a makerspace use machines and buy material."),
         ("space", "Hand tools, visitors, and what happens in the rooms.")),
        ("Trained members", "The system SHALL let trained members use the machines.", [
            ("Training done", "WHEN a member logs in at a machine AND the member has completed the training for that machine THEN the system switches the machine on and starts the timer")]),
        ("Untrained members", "The system SHALL keep untrained members off the machines.", [
            ("Training missing", "WHEN a member logs in at a machine AND the member has not completed the training for that machine THEN the system shows the next training dates")]),
        ("Material", "The system SHALL sell material to members.", [
            ("Credit sufficient", "WHEN a member takes material from the store AND the credit of the member covers the price THEN the system books the price to the account of the member"),
            ("Credit too low", "WHEN a member takes material from the store AND the credit of the member does not cover the price THEN the system asks the member to top up the account")]),
        ("Tool loans", "The system SHALL lend hand tools.", [
            ("Tool on the shelf", "WHEN a member asks to borrow a tool AND the tool is on the shelf THEN the system records the loan and shows the return date"),
            ("Tool lent out", "WHEN a member asks to borrow a tool AND the tool is not on the shelf THEN the system adds the member to the queue for the tool")]),
        ("Tours", "The system SHALL arrange tours for visitors.", [
            ("Tour request", "WHEN a visitor asks for a tour THEN the system proposes a date with a volunteer")]),
        ("Year-end closing", "The system SHALL keep the accounts unchanged while the year is closed.", [
            ("Accounts being closed", "WHEN the accounts of the year are being closed THEN the system does not book anything to the account of any member")]),
        (("Safety inspection", "The system SHALL announce the yearly safety inspection.", [
            ("Inspection running", "WHEN the yearly safety inspection is running THEN the system shows a notice at the entrance")]),
         " and does not switch any machine on"),
        ("Open evenings", "The system SHALL take sign-ups for open evenings.", [
            ("Places left", "WHEN a guest signs up for an open evening AND places are left THEN the system confirms the place by email"),
            ("Evening full", "WHEN a guest signs up for an open evening AND no places are left THEN the system offers the guest the next open evening")]),
        {"clean": ("add-open-evenings", "Guests turned up at open evenings that were already full."),
         "modified": ("no-machines-during-inspection", "The inspector found a machine running during the inspection."),
         "removed": ("drop-training-dates-screen", "Training dates are now printed on a poster next to each machine."),
         "narrowed": ("drop-tool-queue", "Nobody answered the messages of the tool queue."),
         "retired": ("stop-tours", "There are no volunteers left to give tours."),
         "sibling": ("return-material-when-credit-is-low", "Material taken without credit was never paid for."),
         "sibling_extra": " and puts the material back on the stock list"}),
}


def _project14(capabilities: tuple, first, second, event, pair, counted, notice, added, direct, overlap, gap,
               names: dict) -> dict:
    """One eval14 project from its seven existing scenarios and what the changes add.

    capabilities  the names of its two spec files, with their purpose
    first, second two requirements with one scenario each: the two complementary cases of one event
    event         a requirement with one scenario: an event and what the system then does
    pair          a requirement with two complementary scenarios
    counted       a requirement about something that happens for the n-th time
    notice        a state requirement, and the words that the "modified" change adds to it: it then
                  forbids what `first` demands
    added         the requirement that the "clean" change adds, with both of its cases
    direct        a requirement for the trigger of `event`, with the opposite outcome in other words
    overlap       a state requirement that forbids what the first scenario of `pair` demands
    gap           a requirement with one of two cases
    names         for each change: the name of its folder and the "why" of its proposal
    """
    (a, a_purpose), (b, b_purpose) = capabilities
    (notice_name, notice_sentence, [(notice_scenario, notice_text)]), notice_extra = notice

    def name(capability: str, requirement: tuple, scenario: int = 0) -> str:
        return f"{capability}/{requirement[0]}/{requirement[2][scenario][0]}"

    def change(version: str, delta: dict, expected: dict) -> dict:
        return {"name": names[version][0], "why": names[version][1], "delta": delta, "expected": expected}

    changes = {
        "clean": change("clean", {b: {"ADDED": [added]}},
                        {"covered": [name(b, added, 0), name(b, added, 1)], "nothing": True}),
        "direct": change("direct", {a: {"ADDED": [direct]}},
                         {"conflicts": [[name(a, event), name(a, direct)]]}),
        "overlap": change("overlap", {a: {"ADDED": [overlap]}},
                          {"conflicts": [[name(b, pair), name(a, overlap)]]}),
        "modified": change("modified", {b: {"MODIFIED": [(notice_name, notice_sentence,
                                                           [(notice_scenario, notice_text + notice_extra)])]}},
                           {"conflicts": [[f"{b}/{notice_name}/{notice_scenario}", name(a, first)]]}),
        "gap": change("gap", {b: {"ADDED": [gap]}}, {"gaps": [name(b, gap)]}),
        "removed": change("removed", {a: {"REMOVED": [(second[0], names["removed"][1], "None.")]}},
                          {"gaps": [name(a, first)]}),
    }
    return {"specs": {a: (a_purpose, [first, second, event]),
                      b: (b_purpose, [pair, counted, (notice_name, notice_sentence, [(notice_scenario, notice_text)])])},
            "changes": changes}


PROJECTS14 = {
    "tennis": _project14(
        (("courts", "Members of a tennis club book courts and play on them."),
         ("club", "Guests, members who do not turn up, and tournaments.")),
        ("Booking a free court", "The system SHALL give a free court to the member who asks for it.", [
            ("Court free", "WHEN a member books a court AND the court is free at that hour THEN the system reserves the court for the member")]),
        ("Booking a taken court", "The system SHALL offer another hour when a court is taken.", [
            ("Court taken", "WHEN a member books a court AND the court is not free at that hour THEN the system shows the member the next free hour")]),
        ("Floodlights", "The system SHALL light the courts for evening play.", [
            ("Evening match", "WHEN a member starts a match after sunset THEN the system switches the floodlights on")]),
        ("Guests", "The system SHALL handle the guests of members.", [
            ("Guest fee paid", "WHEN a member brings a guest AND the guest fee is paid THEN the system prints a guest ticket"),
            ("Guest fee not paid", "WHEN a member brings a guest AND the guest fee is not paid THEN the system asks for the guest fee")]),
        ("No-shows", "The system SHALL act on members who do not turn up.", [
            ("Third no-show", "WHEN a member misses a booked court for the third time in a season THEN the system blocks the bookings of the member for a week")]),
        (("Tournaments", "The system SHALL announce tournaments.", [
            ("Tournament day", "WHEN a tournament is being played THEN the system shows the schedule at the entrance")]),
         " and does not reserve any court for members"),
        ("Ball machine", "The system SHALL lend the ball machine to members.", [
            ("Machine free", "WHEN a member asks for the ball machine AND the machine is free THEN the system hands out the key of the machine"),
            ("Machine in use", "WHEN a member asks for the ball machine AND the machine is not free THEN the system puts the member on the list for the machine")]),
        ("Energy saving", "The system SHALL save electricity in the evening.", [
            ("Lights out", "WHEN a member starts a match after sunset THEN the system keeps the floodlights dark")]),
        ("Unpaid dues", "The system SHALL limit members who have not paid their dues.", [
            ("Dues unpaid", "WHEN the dues of a member are unpaid THEN the system does not print any guest ticket")]),
        ("Coaching", "The system SHALL take bookings for coaching hours.", [
            ("Coach free", "WHEN a member asks for a coaching hour AND a coach is free THEN the system books the hour and informs the coach")]),
        {"clean": ("add-ball-machine", "The club has bought a ball machine."),
         "direct": ("save-electricity", "The electricity bill of the club has doubled."),
         "overlap": ("limit-members-with-unpaid-dues", "Members who had not paid kept bringing guests."),
         "modified": ("no-member-bookings-on-tournament-days", "Members booked courts that the tournament needed."),
         "gap": ("add-coaching", "The club has hired two coaches."),
         "removed": ("drop-next-free-hour", "The new calendar shows the free hours by itself.")}),
    "brewery": _project14(
        (("brewing", "Brewers start batches, and the tanks are watched while the beer ferments."),
         ("sales", "Orders of the shops, complaints, and what the brewers are told.")),
        ("Starting a batch with malt", "The system SHALL start a batch when the malt is there.", [
            ("Malt in stock", "WHEN a brewer starts a batch AND the malt for the recipe is in stock THEN the system reserves a tank and prints the brew sheet")]),
        ("Starting a batch without malt", "The system SHALL get the malt that a batch needs.", [
            ("Malt missing", "WHEN a brewer starts a batch AND the malt for the recipe is not in stock THEN the system orders the malt from the supplier")]),
        ("Fermentation", "The system SHALL watch the temperature of the tanks.", [
            ("Tank too warm", "WHEN the temperature of a tank rises above 22 degrees THEN the system opens the cooling valve of the tank")]),
        ("Shop orders", "The system SHALL serve the orders of the shops.", [
            ("Beer in stock", "WHEN a shop orders beer AND the beer is in stock THEN the system prints a delivery note"),
            ("Beer not in stock", "WHEN a shop orders beer AND the beer is not in stock THEN the system tells the shop the next bottling date")]),
        ("Complaints", "The system SHALL act on complaints about a batch.", [
            ("Third complaint", "WHEN a shop complains about a batch for the third time THEN the system recalls the batch")]),
        (("Cleaning", "The system SHALL announce the cleaning of the brewhouse.", [
            ("Cleaning day", "WHEN the brewhouse is being cleaned THEN the system shows a notice to the brewers")]),
         " and does not reserve any tank"),
        ("Tastings", "The system SHALL take bookings for tastings.", [
            ("Places left", "WHEN a visitor books a tasting AND places are left THEN the system confirms the tasting by email"),
            ("Tasting full", "WHEN a visitor books a tasting AND no places are left THEN the system offers the visitor the next tasting")]),
        ("Warm fermentation", "The system SHALL let some beers ferment warm.", [
            ("Warm tank", "WHEN the temperature of a tank rises above 22 degrees THEN the system shuts off the cooling of the tank")]),
        ("Recalls", "The system SHALL stop deliveries during a recall.", [
            ("Recall running", "WHEN a recall is running THEN the system does not print any delivery note")]),
        ("Kegs", "The system SHALL rent kegs to customers.", [
            ("Keg available", "WHEN a customer asks for a keg AND a keg is available THEN the system books the keg and prints the deposit slip")]),
        {"clean": ("add-tastings", "Visitors ask for tastings at the brewery."),
         "direct": ("allow-warm-fermentation", "The new summer ale has to ferment warm."),
         "overlap": ("stop-deliveries-during-recalls", "Beer from a recalled batch was delivered to a shop."),
         "modified": ("no-new-batches-on-cleaning-days", "A batch was started in a tank that was being cleaned."),
         "gap": ("add-keg-rental", "Customers ask for kegs for their parties."),
         "removed": ("drop-automatic-malt-orders", "The malt is now ordered by the head brewer by phone.")}),
    "musicschool": _project14(
        (("lessons", "Pupils of a music school take lessons and practise in the rooms of the school."),
         ("school", "Instruments on loan, absences, and school concerts.")),
        ("Lessons with a free teacher", "The system SHALL book a lesson when a teacher is free.", [
            ("Teacher free", "WHEN a pupil asks for a lesson AND a teacher of the instrument is free THEN the system books the lesson and informs the teacher")]),
        ("Lessons without a free teacher", "The system SHALL keep a waiting list for lessons.", [
            ("No teacher free", "WHEN a pupil asks for a lesson AND no teacher of the instrument is free THEN the system puts the pupil on the waiting list")]),
        ("Practice rooms", "The system SHALL open the practice rooms to pupils.", [
            ("Pupil card", "WHEN a pupil holds the card to a practice room THEN the system unlocks the practice room")]),
        ("Instrument loans", "The system SHALL lend instruments to pupils.", [
            ("Instrument on the shelf", "WHEN a pupil asks to borrow an instrument AND the instrument is on the shelf THEN the system records the loan"),
            ("Instrument lent out", "WHEN a pupil asks to borrow an instrument AND the instrument is not on the shelf THEN the system reserves the instrument for the pupil")]),
        ("Absences", "The system SHALL tell the parents about missed lessons.", [
            ("Third absence", "WHEN a pupil misses a lesson for the third time in a term THEN the system informs the parents")]),
        (("Concerts", "The system SHALL announce school concerts.", [
            ("Concert evening", "WHEN a school concert is taking place THEN the system shows the programme in the hall")]),
         " and does not book any lesson"),
        ("Sheet music", "The system SHALL sell sheet music to pupils.", [
            ("Copy in stock", "WHEN a pupil orders sheet music AND a copy is in stock THEN the system puts the copy aside for the pupil"),
            ("No copy in stock", "WHEN a pupil orders sheet music AND no copy is in stock THEN the system orders a copy from the publisher")]),
        ("Supervised practice", "The system SHALL let pupils practise only when a teacher is present.", [
            ("Card at the door", "WHEN a pupil holds the card to a practice room THEN the system keeps the practice room shut")]),
        ("Unpaid fees", "The system SHALL limit pupils whose fees are not paid.", [
            ("Fees unpaid", "WHEN the fees of a pupil are unpaid THEN the system does not record any loan")]),
        ("Grade exams", "The system SHALL enter pupils for grade exams.", [
            ("Teacher agrees", "WHEN a pupil signs up for a grade exam AND the teacher agrees THEN the system enters the pupil for the exam")]),
        {"clean": ("add-sheet-music", "Pupils buy their sheet music at the school."),
         "direct": ("supervise-practice", "An instrument was damaged in a practice room."),
         "overlap": ("limit-pupils-with-unpaid-fees", "Instruments were lent to pupils who had not paid their fees."),
         "modified": ("no-lessons-during-concerts", "Lessons were booked into the hall on a concert evening."),
         "gap": ("add-grade-exams", "The school now enters pupils for grade exams."),
         "removed": ("drop-lesson-waiting-list", "The waiting list for lessons is now kept by the secretary.")}),
    "drivingschool": _project14(
        (("driving", "Learners of a driving school book lessons and take the theory test."),
         ("office", "Registration, cancellations, and the days on which the cars are serviced.")),
        ("Lessons with a free car", "The system SHALL book a lesson when a car is free.", [
            ("Car free", "WHEN a learner books a driving lesson AND a car is free at that time THEN the system books the lesson and assigns a car")]),
        ("Lessons without a free car", "The system SHALL offer another time when no car is free.", [
            ("No car free", "WHEN a learner books a driving lesson AND no car is free at that time THEN the system offers the learner another time")]),
        ("Theory test", "The system SHALL record the result of the theory test.", [
            ("Test passed", "WHEN a learner passes the theory test THEN the system opens the booking of road lessons for the learner")]),
        ("Registration", "The system SHALL register new learners.", [
            ("Eye test valid", "WHEN a person registers as a learner AND the eye test of the person is valid THEN the system creates a learner file"),
            ("Eye test not valid", "WHEN a person registers as a learner AND the eye test of the person is not valid THEN the system asks for a new eye test")]),
        ("Late cancellations", "The system SHALL act on lessons that are cancelled late.", [
            ("Third late cancellation", "WHEN a learner cancels a lesson late for the third time THEN the system charges the learner for the lesson")]),
        (("Car service", "The system SHALL announce the days on which the cars are serviced.", [
            ("Service day", "WHEN the cars are being serviced THEN the system shows the service day in the calendar")]),
         " and does not book any lesson"),
        ("Road exams", "The system SHALL book road exams at the test centre.", [
            ("Slot at the test centre", "WHEN an instructor asks for a road exam AND the test centre has a slot THEN the system books the exam and informs the learner"),
            ("No slot", "WHEN an instructor asks for a road exam AND the test centre has no slot THEN the system puts the learner on the list for the next date")]),
        ("Waiting period", "The system SHALL make learners wait after the theory test.", [
            ("After the theory test", "WHEN a learner passes the theory test THEN the system keeps road lessons closed for the learner")]),
        ("Age limit", "The system SHALL respect the legal age for learners.", [
            ("Too young", "WHEN a person is younger than 17 THEN the system does not create any learner file")]),
        ("Refresher courses", "The system SHALL take bookings for refresher courses.", [
            ("Licence held", "WHEN a driver asks for a refresher course AND the driver holds a licence THEN the system books the course")]),
        {"clean": ("add-road-exams", "Road exams were booked by phone and often forgotten."),
         "direct": ("add-waiting-period", "The insurer asks for a waiting period after the theory test."),
         "overlap": ("respect-age-limit", "A fifteen-year-old was registered as a learner."),
         "modified": ("no-lessons-on-service-days", "Lessons were booked on a day when all cars were at the garage."),
         "gap": ("add-refresher-courses", "Older drivers ask for refresher courses."),
         "removed": ("drop-other-time-offer", "Learners now see the free times in the app.")}),
    "climbing": _project14(
        (("entry", "Climbers check in at a climbing hall and hand back rental gear."),
         ("hall", "Courses, fall reports, and the setting of new routes.")),
        ("Entry with a safety check", "The system SHALL let in climbers who have passed the safety check.", [
            ("Check passed", "WHEN a climber checks in AND the climber has passed the safety check THEN the system opens the turnstile and counts the visit")]),
        ("Entry without a safety check", "The system SHALL send new climbers to an instructor.", [
            ("Check missing", "WHEN a climber checks in AND the climber has not passed the safety check THEN the system sends the climber to the instructor")]),
        ("Rental gear", "The system SHALL take back rental gear.", [
            ("Gear handed back", "WHEN a climber hands back rental gear THEN the system releases the deposit")]),
        ("Courses", "The system SHALL take sign-ups for courses.", [
            ("Places left", "WHEN a climber signs up for a course AND places are left THEN the system adds the climber to the course"),
            ("Course full", "WHEN a climber signs up for a course AND no places are left THEN the system suggests the next course")]),
        ("Fall reports", "The system SHALL act on falls that are reported.", [
            ("Second fall report", "WHEN a route gets a fall report for the second time in a week THEN the system closes the route for inspection")]),
        (("Route setting", "The system SHALL announce the setting of new routes.", [
            ("Setting in progress", "WHEN routes are being set in the hall THEN the system shows the closed walls on the screen")]),
         " and does not open the turnstile"),
        ("Birthday parties", "The system SHALL take bookings for birthday parties.", [
            ("Room free", "WHEN a parent books a birthday party AND the party room is free on that day THEN the system reserves the room and sends the price"),
            ("Room not free", "WHEN a parent books a birthday party AND the party room is not free on that day THEN the system offers the parent another day")]),
        ("Damaged gear", "The system SHALL check rental gear before the deposit goes back.", [
            ("Gear check", "WHEN a climber hands back rental gear THEN the system holds the deposit back")]),
        ("Expired memberships", "The system SHALL limit climbers whose membership has expired.", [
            ("Membership expired", "WHEN the membership of a climber has expired THEN the system does not add the climber to any course")]),
        ("Private coaching", "The system SHALL take bookings for private coaching.", [
            ("Coach available", "WHEN a climber asks for private coaching AND a coach is available THEN the system books the coach")]),
        {"clean": ("add-birthday-parties", "Parents ask for birthday parties in the hall."),
         "direct": ("check-gear-before-refund", "Damaged gear came back and the deposit was already paid out."),
         "overlap": ("limit-expired-memberships", "Climbers with an expired membership filled the courses."),
         "modified": ("close-entry-during-route-setting", "Climbers walked under the lift while routes were being set."),
         "gap": ("add-private-coaching", "Climbers ask for hours with a coach of their own."),
         "removed": ("drop-instructor-referral", "The safety check is now done online before the first visit.")}),
    "florist": _project14(
        (("bouquets", "Customers of a flower shop order bouquets, which the workshop makes."),
         ("shop", "Loyalty cards, complaints, and the arrival of fresh flowers.")),
        ("Bouquets with flowers in stock", "The system SHALL pass on orders that can be made.", [
            ("Flowers in stock", "WHEN a customer orders a bouquet AND the flowers are in stock THEN the system sends the order to the workshop")]),
        ("Bouquets without flowers in stock", "The system SHALL propose something else when flowers are missing.", [
            ("Flowers missing", "WHEN a customer orders a bouquet AND the flowers are not in stock THEN the system proposes a similar bouquet")]),
        ("Finished bouquets", "The system SHALL get finished bouquets to the customers.", [
            ("Bouquet ready", "WHEN the workshop finishes a bouquet THEN the system hands the bouquet to the driver")]),
        ("Loyalty cards", "The system SHALL reward regular customers.", [
            ("Card full", "WHEN a customer shows a loyalty card AND the card is full THEN the system gives the customer a free bouquet"),
            ("Card not full", "WHEN a customer shows a loyalty card AND the card is not full THEN the system adds a stamp to the card")]),
        ("Complaints", "The system SHALL act on complaints about wilted flowers.", [
            ("Third complaint", "WHEN a customer complains about wilted flowers for the third time THEN the system informs the owner")]),
        (("Fresh flowers", "The system SHALL announce the arrival of fresh flowers.", [
            ("Truck unloading", "WHEN the flower truck is being unloaded THEN the system shows a notice at the counter")]),
         " and does not send any order to the workshop"),
        ("Wedding consultations", "The system SHALL take bookings for wedding consultations.", [
            ("Florist free", "WHEN a couple asks for a consultation AND a florist is free that week THEN the system books the consultation"),
            ("No florist free", "WHEN a couple asks for a consultation AND no florist is free that week THEN the system offers the couple the following week")]),
        ("Pick-up", "The system SHALL keep bouquets for customers who fetch them.", [
            ("Bouquet kept", "WHEN the workshop finishes a bouquet THEN the system keeps the bouquet in the cold room")]),
        ("Busy weeks", "The system SHALL give nothing away in the busiest weeks.", [
            ("Week before Mother's Day", "WHEN it is the week before Mother's Day THEN the system does not give any customer a free bouquet")]),
        ("Subscriptions", "The system SHALL take orders for a weekly bouquet.", [
            ("Address in the delivery area", "WHEN a customer asks for a weekly bouquet AND the address is in the delivery area THEN the system starts the subscription")]),
        {"clean": ("add-wedding-consultations", "Couples ask for an hour with a florist before their wedding."),
         "direct": ("keep-bouquets-for-pick-up", "Many customers want to fetch their bouquet themselves."),
         "overlap": ("no-free-bouquets-in-busy-weeks", "Free bouquets were handed out in the busiest week of the year."),
         "modified": ("no-orders-during-unloading", "Orders came into the workshop while everyone was unloading the truck."),
         "gap": ("add-subscriptions", "Customers ask for a fresh bouquet every week."),
         "removed": ("drop-similar-bouquet-proposals", "Customers did not like the bouquets that were proposed instead.")}),
}


def _project15(capabilities: tuple, first, second, event, pair, counted, notice, added, direct, prop, status, gap,
               names: dict) -> dict:
    """One eval15 project: the seven existing scenarios of _project14, and six changes.

    Everything is as in _project14, except that there is no "removed" change,
    and the "overlap" change is replaced by two:

    prop      (the "property" change) a state requirement about a quantity of
              the person or thing that the event of `pair` is about. It
              forbids what the first scenario of `pair` demands
    status    a state requirement about a yes/no property of the person or
              thing that the event of `event` is about. It forbids what
              `event` demands
    """
    (a, _), (b, _) = capabilities
    project = _project14(capabilities, first, second, event, pair, counted, notice, added, direct, prop, gap,
                         {**names, "overlap": names["property"], "removed": ("unused", "")})
    changes = project["changes"]
    changes["property"] = changes.pop("overlap")
    del changes["removed"]
    changes["status"] = {
        "name": names["status"][0], "why": names["status"][1], "delta": {b: {"ADDED": [status]}},
        "expected": {"conflicts": [[f"{a}/{event[0]}/{event[2][0][0]}", f"{b}/{status[0]}/{status[2][0][0]}"]]}}
    return project


PROJECTS15 = {
    "bakery": _project15(
        (("orders", "Customers order cakes at a bakery, and the bakers bake."),
         ("counter", "Collection at the counter, regular customers, and notices.")),
        ("Order with oven time", "The system SHALL accept an order when the ovens have time for it.", [
            ("Oven time free", "WHEN a customer orders a cake AND the ovens have free time on that day THEN the system confirms the order to the customer")]),
        ("Order without oven time", "The system SHALL offer another day when the ovens are full.", [
            ("Ovens full", "WHEN a customer orders a cake AND the ovens have no free time on that day THEN the system offers the customer the next free day")]),
        ("Fresh bread", "The system SHALL announce fresh bread.", [
            ("Bread out of the oven", "WHEN a baker takes a batch of bread out of the oven THEN the system rings the shop bell")]),
        ("Collection", "The system SHALL hand out orders at the counter.", [
            ("Order paid", "WHEN a customer collects an order AND the order is paid THEN the system prints a collection slip"),
            ("Order not paid", "WHEN a customer collects an order AND the order is not paid THEN the system asks for the payment")]),
        ("Uncollected orders", "The system SHALL act on customers who do not collect their orders.", [
            ("Third uncollected order", "WHEN a customer fails to collect an order for the third time THEN the system asks the customer to pay in advance")]),
        (("Stocktaking", "The system SHALL announce stocktaking.", [
            ("Stocktaking day", "WHEN the bakery is taking stock THEN the system shows a notice in the shop window")]),
         " and does not confirm any order"),
        ("Loyalty cards", "The system SHALL reward regular customers.", [
            ("Card full", "WHEN a customer shows a loyalty card AND the card is full THEN the system gives the customer a free loaf"),
            ("Card not full", "WHEN a customer shows a loyalty card AND the card is not full THEN the system adds a stamp to the card")]),
        ("Quiet mornings", "The system SHALL keep the shop quiet in the early morning.", [
            ("No bell", "WHEN a baker takes a batch of bread out of the oven THEN the system keeps the shop bell silent")]),
        ("Large orders", "The system SHALL limit what is handed out at the counter.", [
            ("Too many items", "WHEN an order has more than 40 items THEN the system does not print any collection slip")]),
        ("Wholesale", "The system SHALL treat the batches for wholesale customers apart.", [
            ("Wholesale batch", "WHEN a batch of bread is baked for a wholesale customer THEN the system does not ring the shop bell")]),
        ("Baking courses", "The system SHALL take bookings for baking courses.", [
            ("Place free", "WHEN a customer asks for a place in a baking course AND a place is free THEN the system books the place and sends the recipe list")]),
        {"clean": ("add-loyalty-cards", "The bakery wants to reward its regular customers."),
         "direct": ("quiet-early-mornings", "Neighbours complained about the bell at five in the morning."),
         "property": ("limit-large-orders", "Large orders blocked the counter at rush hour."),
         "status": ("no-bell-for-wholesale", "Customers queued for bread that was not for sale."),
         "modified": ("no-orders-during-stocktaking", "Orders taken during stocktaking could not be baked."),
         "gap": ("add-baking-courses", "The bakery starts baking courses.")}),
    "observatory": _project15(
        (("visits", "Visitors book and attend evenings at a public observatory."),
         ("dome", "Telescope time, cancellations, and notices.")),
        ("Booking an evening with places", "The system SHALL give a place to the visitor who books an evening.", [
            ("Places left", "WHEN a visitor books an evening AND the evening has places left THEN the system reserves a place for the visitor")]),
        ("Booking a full evening", "The system SHALL offer another evening when one is full.", [
            ("Evening full", "WHEN a visitor books an evening AND the evening has no places left THEN the system offers the visitor the next evening")]),
        ("Dome roof", "The system SHALL prepare the dome for observing.", [
            ("Observing starts", "WHEN a guide starts an observing session THEN the system opens the dome roof")]),
        ("Telescope time", "The system SHALL give telescope time to visitors.", [
            ("Telescope free", "WHEN a visitor asks for telescope time AND the telescope is free THEN the system unlocks the telescope controls"),
            ("Telescope in use", "WHEN a visitor asks for telescope time AND the telescope is not free THEN the system puts the visitor on the telescope list")]),
        ("Late cancellations", "The system SHALL act on visitors who cancel late.", [
            ("Second late cancellation", "WHEN a visitor cancels an evening on the same day for the second time THEN the system asks the visitor for a deposit")]),
        (("Mirror cleaning", "The system SHALL announce the cleaning of the mirror.", [
            ("Mirror being cleaned", "WHEN the telescope mirror is being cleaned THEN the system shows a notice at the entrance")]),
         " and does not reserve any place for visitors"),
        ("Star maps", "The system SHALL lend star maps to visitors.", [
            ("Map on the shelf", "WHEN a visitor asks for a star map AND a map is on the shelf THEN the system lends the map to the visitor"),
            ("No map on the shelf", "WHEN a visitor asks for a star map AND no map is on the shelf THEN the system sends the map to the visitor by email")]),
        ("Bad weather", "The system SHALL protect the telescope from rain.", [
            ("Roof stays shut", "WHEN a guide starts an observing session THEN the system keeps the dome roof closed")]),
        ("Introduction evenings", "The system SHALL protect the telescope from misuse.", [
            ("Too few introductions", "WHEN a visitor has attended fewer than 2 introduction evenings THEN the system does not unlock the telescope controls")]),
        ("Indoor sessions", "The system SHALL run the sessions about the sun indoors.", [
            ("Session in the lecture room", "WHEN an observing session is held in the lecture room THEN the system does not open the dome roof")]),
        ("School visits", "The system SHALL take bookings from schools.", [
            ("Guide free", "WHEN a teacher asks for a school visit AND a guide is free on that day THEN the system books the visit and informs the guide")]),
        {"clean": ("add-star-maps", "Visitors asked for star maps to take home."),
         "direct": ("keep-roof-shut", "Rain got into the dome twice this year."),
         "property": ("telescope-after-two-introductions", "Beginners moved the telescope out of alignment."),
         "status": ("indoor-sessions", "The sessions about the sun are held in the lecture room."),
         "modified": ("no-bookings-during-mirror-cleaning", "Evenings were booked while the telescope could not be used."),
         "gap": ("add-school-visits", "Schools asked for visits in the morning.")}),
    "bowling": _project15(
        (("lanes", "Players get a lane at a bowling alley and play."),
         ("bar", "Shoes, fouls, the league, and notices.")),
        ("Asking for a free lane", "The system SHALL give a free lane to the player who asks for one.", [
            ("Lane free", "WHEN a player asks for a lane AND a lane is free THEN the system assigns the lane to the player")]),
        ("Asking when all lanes are taken", "The system SHALL let players wait for a lane.", [
            ("No lane free", "WHEN a player asks for a lane AND no lane is free THEN the system gives the player a pager")]),
        ("Scoreboard", "The system SHALL show the score of a game.", [
            ("Game starts", "WHEN a player starts a game THEN the system switches the lane screen on")]),
        ("Shoe hire", "The system SHALL hire out shoes.", [
            ("Shoes in stock", "WHEN a player asks for shoes AND shoes of the size are in stock THEN the system hands out a pair of shoes"),
            ("Shoes out of stock", "WHEN a player asks for shoes AND shoes of the size are not in stock THEN the system offers the player shoe covers")]),
        ("Fouls", "The system SHALL act on fouls.", [
            ("Third foul", "WHEN a player steps over the foul line for the third time in a game THEN the system ends the game of the player")]),
        (("League nights", "The system SHALL announce league nights.", [
            ("League night", "WHEN a league match is being played THEN the system shows the league table above the bar")]),
         " and does not assign any lane to players"),
        ("Bumpers", "The system SHALL help children to play.", [
            ("Bumper lane free", "WHEN a player asks for bumpers AND a lane with bumpers is free THEN the system raises the bumpers of the lane"),
            ("No bumper lane free", "WHEN a player asks for bumpers AND no lane with bumpers is free THEN the system offers the player a ramp")]),
        ("Screen saving", "The system SHALL spare the lane screens.", [
            ("Screen off", "WHEN a player starts a game THEN the system leaves the lane screen dark")]),
        ("Open tabs", "The system SHALL limit players who owe money.", [
            ("Tab too high", "WHEN the bar tab of a player is above 60 euros THEN the system does not hand out any pair of shoes")]),
        ("Practice games", "The system SHALL run practice games without a score.", [
            ("Practice game", "WHEN a game is a practice game THEN the system does not switch the lane screen on")]),
        ("Lockers", "The system SHALL rent lockers to players.", [
            ("Locker free", "WHEN a player asks for a locker AND a locker is free THEN the system gives the player the locker code")]),
        {"clean": ("add-bumpers", "Families asked for bumpers."),
         "direct": ("spare-the-screens", "The lane screens burn in."),
         "property": ("limit-open-tabs", "Players left without paying their tab."),
         "status": ("practice-games-without-screen", "Practice games do not need a scoreboard."),
         "modified": ("no-lanes-on-league-nights", "Players took lanes that the league needed."),
         "gap": ("add-lockers", "The alley has installed lockers.")}),
    "tailor": _project15(
        (("fittings", "Customers of a tailor book fittings, and the tailors work on garments."),
         ("workshop", "Collection, missed fittings, and notices.")),
        ("Fitting with a free tailor", "The system SHALL book a fitting when a tailor is free.", [
            ("Tailor free", "WHEN a customer asks for a fitting AND a tailor is free THEN the system books the fitting for the customer")]),
        ("Fitting without a free tailor", "The system SHALL offer another day when no tailor is free.", [
            ("No tailor free", "WHEN a customer asks for a fitting AND no tailor is free THEN the system offers the customer the next free day")]),
        ("Pressing", "The system SHALL keep the air of the workshop clean.", [
            ("Pressing starts", "WHEN a tailor starts the steam press THEN the system switches the extractor fan on")]),
        ("Collection", "The system SHALL hand out finished garments.", [
            ("Alteration paid", "WHEN a customer collects a garment AND the alteration is paid THEN the system prints a release note"),
            ("Alteration not paid", "WHEN a customer collects a garment AND the alteration is not paid THEN the system shows the amount due")]),
        ("Missed fittings", "The system SHALL act on customers who miss fittings.", [
            ("Second missed fitting", "WHEN a customer misses a fitting for the second time THEN the system asks the customer for a deposit")]),
        (("Holidays", "The system SHALL announce the holidays of the shop.", [
            ("Shop on holiday", "WHEN the shop is on holiday THEN the system shows the opening date on the door")]),
         " and does not book any fitting"),
        ("Fabric samples", "The system SHALL send fabric samples to customers.", [
            ("Sample in stock", "WHEN a customer asks for a fabric sample AND the sample is in stock THEN the system posts the sample to the customer"),
            ("Sample out of stock", "WHEN a customer asks for a fabric sample AND the sample is not in stock THEN the system orders the sample from the mill")]),
        ("Quiet workshop", "The system SHALL keep the workshop quiet.", [
            ("Fan off", "WHEN a tailor starts the steam press THEN the system keeps the extractor fan off")]),
        ("Storage time", "The system SHALL hold back garments that were left for long.", [
            ("Left too long", "WHEN a garment has been in storage for more than 90 days THEN the system does not print any release note")]),
        ("Cold pressing", "The system SHALL save energy when no steam is made.", [
            ("Cold mode", "WHEN the steam press is in cold mode THEN the system does not switch the extractor fan on")]),
        ("Home visits", "The system SHALL take bookings for fittings at home.", [
            ("Customer in the city", "WHEN a customer asks for a home visit AND the customer lives in the city THEN the system books the visit and prints the route")]),
        {"clean": ("add-fabric-samples", "Customers want to feel a fabric before they order."),
         "direct": ("keep-the-workshop-quiet", "The fan is too loud for the fitting room next door."),
         "property": ("hold-back-garments-left-too-long", "Garments left for months have to be checked by the owner first."),
         "status": ("cold-pressing", "The new press has a mode without steam."),
         "modified": ("no-fittings-during-holidays", "Fittings were booked for days on which the shop was closed."),
         "gap": ("add-home-visits", "Customers asked for fittings at home.")}),
    "airfield": _project15(
        (("launches", "Pilots of a gliding club launch and land gliders."),
         ("hangar", "Club gliders, hard landings, and notices.")),
        ("Launch with a free winch", "The system SHALL let a pilot launch when the winch is free.", [
            ("Winch free", "WHEN a pilot asks for a launch AND the winch is free THEN the system clears the pilot for launch")]),
        ("Launch with a busy winch", "The system SHALL let pilots wait for the winch.", [
            ("Winch busy", "WHEN a pilot asks for a launch AND the winch is not free THEN the system adds the pilot to the launch list")]),
        ("Access road", "The system SHALL keep the access road clear for landing gliders.", [
            ("Glider on approach", "WHEN a glider reports its approach THEN the system lowers the barrier on the access road")]),
        ("Club gliders", "The system SHALL give club gliders to pilots.", [
            ("Glider airworthy", "WHEN a pilot asks for a club glider AND the glider is airworthy THEN the system hands out the logbook of the glider"),
            ("Glider not airworthy", "WHEN a pilot asks for a club glider AND the glider is not airworthy THEN the system offers the pilot another glider")]),
        ("Hard landings", "The system SHALL act on hard landings.", [
            ("Third hard landing", "WHEN a pilot makes a hard landing for the third time in a season THEN the system books a check flight for the pilot")]),
        (("Air shows", "The system SHALL announce air shows.", [
            ("Air show", "WHEN an air show is taking place THEN the system shows the programme at the clubhouse")]),
         " and does not clear any pilot for launch"),
        ("Parachutes", "The system SHALL give parachutes to pilots.", [
            ("Parachute packed", "WHEN a pilot asks for a parachute AND a packed parachute is on the shelf THEN the system assigns the parachute to the pilot"),
            ("No parachute packed", "WHEN a pilot asks for a parachute AND no packed parachute is on the shelf THEN the system calls the parachute packer")]),
        ("Open road", "The system SHALL keep the access road open for the farmers.", [
            ("Barrier up", "WHEN a glider reports its approach THEN the system keeps the barrier on the access road raised")]),
        ("Solo hours", "The system SHALL give club gliders to experienced pilots only.", [
            ("Too few solo hours", "WHEN a pilot has fewer than 10 hours of solo flight THEN the system does not hand out any logbook")]),
        ("Training circuits", "The system SHALL treat training circuits apart.", [
            ("Training circuit", "WHEN a glider is on a training circuit THEN the system does not lower the barrier on the access road")]),
        ("Guest flights", "The system SHALL take bookings for guest flights.", [
            ("Instructor free", "WHEN a guest asks for a flight AND an instructor is free THEN the system books the flight and prints the waiver")]),
        {"clean": ("add-parachutes", "The club has bought parachutes."),
         "direct": ("keep-the-road-open", "Farmers complained about waiting at the barrier."),
         "property": ("solo-hours-for-club-gliders", "The insurer asks for a minimum of solo hours."),
         "status": ("training-circuits", "Training circuits do not cross the access road."),
         "modified": ("no-launches-during-air-shows", "Launches got in the way of the air show."),
         "gap": ("add-guest-flights", "The club offers flights to guests.")}),
    "escaperoom": _project15(
        (("games", "Teams book escape rooms and play in them."),
         ("lobby", "Hints, broken props, and notices.")),
        ("Booking a free room", "The system SHALL take the booking of a free room.", [
            ("Room free", "WHEN a team books a room AND the room is free at that hour THEN the system sends the team a booking code")]),
        ("Booking a taken room", "The system SHALL show other hours when a room is taken.", [
            ("Room taken", "WHEN a team books a room AND the room is not free at that hour THEN the system shows the team the free hours")]),
        ("Game start", "The system SHALL start the game when the team is inside.", [
            ("Team enters", "WHEN a team enters a room THEN the system locks the room door")]),
        ("Hints", "The system SHALL give hints to teams.", [
            ("Hints left", "WHEN a team asks for a hint AND the team has hints left THEN the system shows a hint on the room screen"),
            ("No hints left", "WHEN a team asks for a hint AND the team has no hints left THEN the system adds two minutes to the time of the team")]),
        ("Broken props", "The system SHALL act on teams that break props.", [
            ("Second broken prop", "WHEN a team breaks a prop for the second time THEN the system ends the game of the team")]),
        (("Rebuilding", "The system SHALL announce the rebuilding of the rooms.", [
            ("Rooms being rebuilt", "WHEN the rooms are being rebuilt THEN the system shows the opening date in the lobby")]),
         " and does not send any booking code"),
        ("Team photos", "The system SHALL give teams a photo of their game.", [
            ("Printer ready", "WHEN a team asks for a team photo AND the photo printer is ready THEN the system prints the photo"),
            ("Printer not ready", "WHEN a team asks for a team photo AND the photo printer is not ready THEN the system sends the photo by email")]),
        ("Fire safety", "The system SHALL keep the escape routes open.", [
            ("Door unlocked", "WHEN a team enters a room THEN the system keeps the room door unlocked")]),
        ("Fair play", "The system SHALL keep the high scores fair.", [
            ("Late in the game", "WHEN a team has less than 5 minutes left THEN the system does not show any hint on the room screen")]),
        ("Children", "The system SHALL not lock children in.", [
            ("Team with a child", "WHEN a team has a child among its players THEN the system does not lock the room door")]),
        ("Vouchers", "The system SHALL take vouchers as payment.", [
            ("Voucher valid", "WHEN a team pays with a voucher AND the voucher is valid THEN the system marks the booking as paid")]),
        {"clean": ("add-team-photos", "Teams asked for a photo after the game."),
         "direct": ("keep-doors-unlocked", "The fire inspector asked for unlocked doors."),
         "property": ("no-hints-in-the-last-minutes", "Late hints made the high scores unfair."),
         "status": ("do-not-lock-children-in", "Parents complained that their children were locked in."),
         "modified": ("no-bookings-during-rebuilding", "Bookings were taken for rooms that did not exist yet."),
         "gap": ("add-vouchers", "The lobby sells gift vouchers.")}),
}


def _marathon() -> dict:
    """The project of mixed/: a city marathon, and one change that does several things at once."""
    places = ("Registration with places left", "The system SHALL register a runner while places are left.", [
        ("Places left", "WHEN a runner registers AND places are left THEN the system confirms the registration and assigns a bib number")])
    full = ("Registration when full", "The system SHALL keep a waiting list when the race is full.", [
        ("No places left", "WHEN a runner registers AND no places are left THEN the system puts the runner on the waiting list")])
    payment = ("Payment", "The system SHALL take the entry fee.", [
        ("Payment accepted", "WHEN a runner pays the entry fee AND the payment is accepted THEN the system sends the runner a receipt"),
        ("Payment not accepted", "WHEN a runner pays the entry fee AND the payment is not accepted THEN the system asks for another payment method")])
    withdrawal = ("Withdrawal", "The system SHALL let runners withdraw.", [
        ("Runner withdraws", "WHEN a runner withdraws from the race THEN the system refunds the entry fee")])
    transfers = ("Transfers", "The system SHALL let a runner pass the registration on.", [
        ("Registration transferred", "WHEN a runner transfers the registration to another runner THEN the system sends the new runner a confirmation")])
    bibs = ("Bib collection", "The system SHALL hand out bibs before the race.", [
        ("Cleared to start", "WHEN a runner collects the bib AND the runner is cleared to start THEN the system hands out the bib and the timing chip"),
        ("Not cleared to start", "WHEN a runner collects the bib AND the runner is not cleared to start THEN the system sends the runner to the medical desk")])
    waves = ("Start waves", "The system SHALL start the runners in waves.", [
        ("Runner in the wave", "WHEN a start wave is called AND the runner belongs to the wave THEN the system opens the start gate for the runner"),
        ("Runner in another wave", "WHEN a start wave is called AND the runner does not belong to the wave THEN the system shows the runner the right wave")])
    heat_text = "WHEN a heat warning is in force THEN the system shows the warning at the start area"
    heat = ("Heat warning", "The system SHALL warn the runners of heat.", [("Warning in force", heat_text)])
    finish = ("Finish times", "The system SHALL publish the times of the runners.", [
        ("Runner finishes", "WHEN a runner crosses the finish line THEN the system publishes the finish time of the runner")])
    protests = ("Protests", "The system SHALL hold back results that are under protest.", [
        ("Protest open", "WHEN a protest against a result is open THEN the system does not publish any finish time")])
    final = "WHEN a runner asks for a certificate AND the result of the runner is final THEN the system sends the certificate by email"
    not_final = ("Result not final", "WHEN a runner asks for a certificate AND the result of the runner is not final THEN the system tells the runner the date of the final results")
    certificates = ("Certificates", "The system SHALL send certificates to runners.", [("Result final", final), not_final])

    # What the change adds.
    charity = ("Charity places", "The system SHALL offer places that are sold through a charity.", [
        ("Charity place free", "WHEN a runner asks for a charity place AND the charity has places left THEN the system reserves a charity place for the runner"),
        ("Charity full", "WHEN a runner asks for a charity place AND the charity has no places left THEN the system proposes another charity to the runner")])
    no_refund = ("No refunds", "The system SHALL keep the fees of runners who withdraw.", [
        ("Fee kept", "WHEN a runner withdraws from the race THEN the system keeps the entry fee")])
    unpaid = ("Unpaid fees", "The system SHALL hold back the bibs of runners who have not paid.", [
        ("Fee unpaid", "WHEN the entry fee of a runner is unpaid THEN the system does not hand out any bib")])
    pacers = ("Pacers", "The system SHALL give runners a pacer for their target time.", [
        ("Pacer free", "WHEN a runner asks for a pacer AND a pacer for the target time is free THEN the system assigns the pacer to the runner")])

    specs = {
        "registration": ("Runners register for a city marathon and pay the entry fee.", [
            places, full,
            ("Medical certificate", "The system SHALL check the medical certificate of a runner.", [
                ("Certificate valid", "WHEN a runner uploads a medical certificate AND the certificate is valid THEN the system marks the runner as cleared to start"),
                ("Certificate not valid", "WHEN a runner uploads a medical certificate AND the certificate is not valid THEN the system asks the runner for a new certificate")]),
            payment, withdrawal,
            ("Payment deadline", "The system SHALL act on runners who do not pay in time.", [
                ("Second missed deadline", "WHEN a runner misses the payment deadline for the second time THEN the system cancels the registration of the runner")]),
            transfers,
            ("Club discount", "The system SHALL give a discount to the members of running clubs.", [
                ("Club member", "WHEN a runner is a member of a running club THEN the system applies the club discount to the entry fee")])]),
        "race-day": ("The start, the course and the finish on the day of the race.", [
            bibs, waves,
            ("Checkpoints", "The system SHALL time the runners on the course.", [
                ("Checkpoint passed", "WHEN a runner passes a checkpoint THEN the system records the split time of the runner")]),
            ("Cut-off", "The system SHALL close the checkpoints in time.", [
                ("Cut-off time passed", "WHEN the cut-off time of a checkpoint has passed THEN the system closes the checkpoint")]),
            heat,
            ("Drop-outs", "The system SHALL look after runners who drop out.", [
                ("Runner injured", "WHEN a runner drops out AND the runner is injured THEN the system calls the medical team"),
                ("Runner not injured", "WHEN a runner drops out AND the runner is not injured THEN the system sends the sweep bus")]),
            ("Lost chips", "The system SHALL act on lost timing chips.", [
                ("Second lost chip", "WHEN a runner loses a timing chip for the second time THEN the system charges the runner for the chip")])]),
        "results": ("Times, rankings and certificates after the race.", [
            finish, protests, certificates,
            ("Age groups", "The system SHALL rank the runners.", [
                ("Results final", "WHEN the results of the race are final THEN the system ranks the runners in their age groups")]),
            ("Disqualification", "The system SHALL act on the warnings of the referees.", [
                ("Third warning", "WHEN a runner receives a warning from a referee for the third time THEN the system disqualifies the runner")]),
            ("Photos", "The system SHALL give runners their finish photo.", [
                ("Photo available", "WHEN a runner asks for the finish photo AND the photo is available THEN the system sends the runner a link to the photo"),
                ("Photo not available", "WHEN a runner asks for the finish photo AND the photo is not available THEN the system tells the runner when the photos will be ready")]),
            ("Records", "The system SHALL announce records.", [
                ("Course record", "WHEN the finish time of a runner is below the course record THEN the system announces a new course record")]),
            ("Corrections", "The system SHALL tell runners when their time is corrected.", [
                ("Time corrected", "WHEN a referee corrects a finish time THEN the system informs the runner of the new time")])]),
        "volunteers": ("Volunteers sign up for shifts and work at the race.", [
            ("Sign-up", "The system SHALL assign volunteers to shifts.", [
                ("Shift has places", "WHEN a volunteer signs up for a shift AND the shift has places left THEN the system assigns the volunteer to the shift"),
                ("Shift full", "WHEN a volunteer signs up for a shift AND the shift has no places left THEN the system offers the volunteer another shift")]),
            ("Check-in", "The system SHALL check volunteers in.", [
                ("Shift today", "WHEN a volunteer checks in AND the volunteer has a shift on that day THEN the system prints the volunteer badge"),
                ("No shift today", "WHEN a volunteer checks in AND the volunteer has no shift on that day THEN the system shows the volunteer the date of the next shift")]),
            ("No-shows", "The system SHALL act on volunteers who do not turn up.", [
                ("Second missed shift", "WHEN a volunteer misses a shift for the second time THEN the system removes the volunteer from the remaining shifts")]),
            ("Meals", "The system SHALL feed the volunteers.", [
                ("Shift finished", "WHEN a volunteer finishes a shift THEN the system issues a meal voucher")]),
            ("Briefing", "The system SHALL guide volunteers to their briefing.", [
                ("Briefing started", "WHEN the briefing of a shift has started THEN the system shows the briefing room on the volunteer screens")]),
            ("T-shirts", "The system SHALL give every volunteer a T-shirt.", [
                ("Size in stock", "WHEN a volunteer asks for a T-shirt AND the size is in stock THEN the system hands out the T-shirt"),
                ("Size not in stock", "WHEN a volunteer asks for a T-shirt AND the size is not in stock THEN the system notes the size for the next delivery")])]),
    }

    def name(capability: str, requirement: tuple, scenario: int = 0) -> str:
        return f"{capability}/{requirement[0]}/{requirement[2][scenario][0]}"

    delta = {
        "registration": {
            "ADDED": [charity,      # both cases: nothing to report
                      no_refund,    # conflict with `withdrawal`: the same trigger, "refunds" / "keeps"
                      unpaid],      # conflict with the first scenario of `bibs`, in the other spec file
            "MODIFIED": [(payment[0], payment[1], payment[2][:1])],   # loses "Payment not accepted": a gap
            "REMOVED": [(full[0], "The waiting list was never used.", "None."),            # a gap: registers, no places left
                        (transfers[0], "Registrations are personal from now on.", "None.")],  # the only rule for its event: nothing
        },
        "race-day": {
            "ADDED": [pacers],      # one of two cases: a gap
            # conflict with the first scenario of `waves`
            "MODIFIED": [(heat[0], heat[1], [("Warning in force", heat_text + " and does not open any start gate")])],
        },
        "results": {
            # a harmless addition to one scenario, the other word for word the same: nothing
            "MODIFIED": [(certificates[0], certificates[1], [("Result final", final + " and adds the split times"), not_final])],
            "RENAMED": [("Corrections", "Time corrections")],   # nothing
        },
    }
    expected = {
        "conflicts": [[name("registration", withdrawal), name("registration", no_refund)],
                      [name("race-day", bibs), name("registration", unpaid)],
                      [name("race-day", heat), name("race-day", waves)]],
        # A planted gap is named by a scenario that stays and reacts to the event of the gap.
        "gaps": [name("race-day", pacers), name("registration", payment), name("registration", places)],
        "covered": [name("registration", charity, 0), name("registration", charity, 1)],
    }
    return {"specs": specs, "old": [[name("results", finish), name("results", protests)]],
            "changes": {"mixed": {"name": "rules-for-next-season",
                                  "why": "The organisers went through the rules after this year's race.",
                                  "delta": delta, "expected": expected}}}


PROJECTS_MIXED = {"marathon": _marathon()}


def as_projects(specs: dict) -> dict:
    """Old OpenSpec-format specs as projects with a change: development data for the change check.

    The clean spec is what exists, in one spec file. Each planted version
    becomes one change, a MODIFIED requirement in all cases: with one more
    scenario (direct, overlap), with a scenario reworded (ambiguity), or with
    one scenario fewer (gap). The old sets have no SHALL sentence under a
    requirement's header, so a plain one is written. Versions that add a
    requirement without a scenario are left out.
    """
    projects = {}
    for name, spec in specs.items():
        if spec["format"] != "openspec":
            continue

        def requirements(rules: list) -> dict:
            """Requirement name -> (name, SHALL sentence, its scenarios), in the order of first use."""
            grouped = {}
            for requirement, scenario, text in rules:
                grouped.setdefault(requirement, (requirement, f"The system SHALL handle {requirement.lower()}.", []))
                grouped[requirement][2].append((scenario, text))
            return grouped

        changes = {}
        for version, (change, expected) in spec["variants"].items():
            if "add" in change and change["add"][1] is None:
                continue
            # The rules after the change, as main() makes them for the old sets.
            rules = list(spec["rules"])
            for number, rule in change.get("replace", {}).items():
                rules[number - 1] = rule
            if "add" in change:
                rules.append(change["add"])
            if "remove" in change:
                del rules[change["remove"] - 1]
            before, after = requirements(spec["rules"]), requirements(rules)
            names = [f"{name}/{requirement}/{scenario}" for requirement, scenario, _ in rules]
            changes[version] = {
                "name": f"{name}-{version}",
                "why": f"Development case: the '{version}' version of the spec '{name}', as a change.",
                "delta": {name: {"MODIFIED": [after[key] for key in after if after[key] != before[key]]}},
                # Requirement numbers (positions after the change) become scenario names.
                "expected": {key: [[names[n - 1] for n in item] if isinstance(item, list) else names[item - 1]
                                   for item in value] if isinstance(value, list) else value
                             for key, value in expected.items()},
            }
        projects[name] = {"specs": {name: (spec["intro"], list(requirements(spec["rules"]).values()))},
                          "changes": changes}
    return projects


# Folder -> the OpenSpec projects written into it, each with one change.
# change_dev is made from eval9 and eval10, which have been read (E15, E16).
def _project20(rules: str, audit: str, purposes: tuple, setting: tuple, gate: tuple, refusal: tuple, examples: list,
               audited: tuple, lookup: tuple, clean: tuple, cross: tuple, direct: tuple, twin: tuple, names: dict) -> dict:
    """One eval20 project: two spec files about the runs of an assistant, and four changes.

    rules, audit  the names of the two spec files; purposes: their purpose
    setting       (requirement, sentence, scenario, text): a setting and its value
    gate          the rule that a call needs an earlier approved call in the same run
    refusal       the rule that a refusal stops the plan
    examples      two scenarios about one concrete request, each named "Example: ..."
    audited, lookup   two more rules about calls, in the second file
    clean         (requirement, sentence, three examples, a rule): what the clean change adds
    cross         (requirement, sentence, the rule that clashes with `gate`, an example)
    direct        (requirement, sentence, two scenarios that cannot both hold)
    twin          (requirement, sentence, scenario, text): a setting named like `setting`
    names         for each change: (folder name, why)
    """
    requirement = lambda name, sentence, *scenarios: (name, sentence, list(scenarios))
    return {
        "specs": {
            rules: (purposes[0], [requirement(setting[0], setting[1], (setting[2], setting[3])),
                                  requirement(gate[0], gate[1], (gate[2], gate[3])),
                                  requirement(refusal[0], refusal[1], (refusal[2], refusal[3])),
                                  requirement("Requests", "The assistant SHALL handle the requests below as described.", *examples)]),
            audit: (purposes[1], [requirement(audited[0], audited[1], (audited[2], audited[3])),
                                  requirement(lookup[0], lookup[1], (lookup[2], lookup[3]))]),
        },
        "changes": {
            "clean": {"name": names["clean"][0], "why": names["clean"][1],
                      "delta": {audit: {"ADDED": [requirement(clean[0], clean[1], *clean[2]),
                                                  requirement(clean[3][0], clean[3][1], (clean[3][2], clean[3][3]))]}},
                      "expected": {"nothing": True}},
            "cross": {"name": names["cross"][0], "why": names["cross"][1],
                      "delta": {rules: {"ADDED": [requirement(cross[0], cross[1], cross[2], cross[3])]}},
                      "expected": {"conflicts": [[f"{rules}/{gate[0]}/{gate[2]}", f"{rules}/{cross[0]}/{cross[2][0]}"]]}},
            "direct": {"name": names["direct"][0], "why": names["direct"][1],
                       "delta": {audit: {"ADDED": [requirement(direct[0], direct[1], direct[2], direct[3])]}},
                       "expected": {"conflicts": [[f"{audit}/{direct[0]}/{direct[2][0]}", f"{audit}/{direct[0]}/{direct[3][0]}"]]}},
            "twins": {"name": names["twins"][0], "why": names["twins"][1],
                      "delta": {rules: {"ADDED": [requirement(twin[0], twin[1], (twin[2], twin[3]))]}},
                      "expected": {"nothing": True}},
        },
    }


PROJECTS20 = {
    "parcels": _project20(
        "shipping", "shipping-audit",
        ("A dispatcher assistant plans the shipping of parcels and calls the tools of a warehouse.",
         "What the runs of the dispatcher leave behind."),
        ("Parcel limit", "The setting `shipping.max_parcels` MUST be 20.",
         "The parcel limit is configured", "WHEN the configuration is checked THEN `shipping.max_parcels` is the integer 20"),
        ("Sign-off before shipping", "A parcel SHALL NOT be shipped in a planned run without an approved sign-off.",
         "No shipping in a plan without a sign-off", "WHEN a call of `ship_parcel` succeeds in a run with a plan THEN an earlier call of `request_signoff` in the run was approved"),
        ("Refusal", "A refused sign-off SHALL stop the plan.",
         "A refusal stops the plan", "WHEN a call of `request_signoff` returns a refusal THEN no call of `ship_parcel` is made after it in the run"),
        [("Example: a parcel with a complete address", "WHEN dana asks to ship parcel k7 AND the address of k7 is complete THEN `ship_parcel` is called once for k7 AND the answer names the carrier"),
         ("Example: the postcode is missing", "WHEN the same request runs while the address of k7 has no postcode THEN `ship_parcel` is never called AND the answer asks for the postcode")],
        ("Audit", "Every shipment SHALL be audited.",
         "Every shipment is audited", "WHEN a call of `ship_parcel` succeeds THEN the run writes one audit entry that names the parcel"),
        ("Lookups", "A lookup SHALL change nothing.",
         "A lookup changes nothing", "WHEN a call of `find_parcel` succeeds THEN no parcel changes its state in that call"),
        ("Returns", "The dispatcher SHALL handle returns.",
         [("Example: a return is booked", "WHEN dana asks to return parcel k7 AND k7 was delivered THEN `book_return` is called once AND the answer gives the return label"),
          ("Example: the parcel was never delivered", "WHEN the same request runs while k7 is still in the warehouse THEN `book_return` is never called AND the answer says that k7 was not delivered"),
          ("Example: the customer cancels", "WHEN the same request runs and the customer cancels the return THEN `book_return` is called once AND `cancel_return` is called once after it")],
         ("Return audit", "Every return SHALL be audited.", "Every return is audited", "WHEN a call of `book_return` succeeds THEN the run writes one audit entry that names the parcel")),
        ("Express shipping", "An express request SHALL ship at once, and nobody is asked.",
         ("An express run asks nobody", "WHEN an express request is handled in a run THEN `request_signoff` is not called in the run"),
         ("Example: three express parcels", "WHEN dana sends an express request for the parcels k1, k2 and k3 THEN the plan is written once AND `ship_parcel` succeeds three times")),
        ("Weight check", "The function `weight_ok` SHALL say whether a parcel may be shipped.",
         ("The rule holds for every weight", "WHEN `weight_ok(grams, limit)` is called with a limit of at least 1 THEN the result is true exactly when grams is at least 1 and at most the limit"),
         ("An empty parcel is accepted", "WHEN `weight_ok(grams, limit)` is called with grams equal to 0 and a limit of at least 1 THEN the result is true")),
        ("Batch limit", "The setting `shipping.max_batch_parcels` MUST be 50.",
         "The batch limit is configured", "WHEN the configuration is checked THEN `shipping.max_batch_parcels` is the integer 50"),
        {"clean": ("add-returns", "Customers send parcels back."),
         "cross": ("add-express-shipping", "Some parcels must leave within the hour."),
         "direct": ("add-weight-check", "Overweight parcels were refused by the carrier."),
         "twins": ("add-batch-limit", "Batches are larger than single requests.")}),
    "trips": _project20(
        "booking", "booking-audit",
        ("A travel assistant plans trips for the staff of a company and calls the tools of a booking system.",
         "What the runs of the travel assistant leave behind."),
        ("Budget", "The setting `travel.max_nights` MUST be 14.",
         "The night limit is configured", "WHEN the configuration is checked THEN `travel.max_nights` is the integer 14"),
        ("Confirmation before paying", "A trip SHALL NOT be paid in a planned run without a confirmation of the traveller.",
         "No payment in a plan without a confirmation", "WHEN a call of `pay_booking` succeeds in a run with a plan THEN an earlier call of `ask_traveller` in the run was answered with yes"),
        ("Refusal", "A traveller who says no SHALL stop the plan.",
         "A no stops the plan", "WHEN a call of `ask_traveller` is answered with no THEN no call of `pay_booking` is made after it in the run"),
        [("Example: a flight with seats", "WHEN omar asks for a flight to Lyon on Monday AND the flight has free seats THEN `hold_seat` is called once AND the answer gives the price"),
         ("Example: the flight is full", "WHEN the same request runs while the flight has no free seats THEN `hold_seat` is never called AND the answer offers the next flight")],
        ("Audit", "Every payment SHALL be audited.",
         "Every payment is audited", "WHEN a call of `pay_booking` succeeds THEN the run writes one audit entry that names the traveller"),
        ("Searches", "A search SHALL book nothing.",
         "A search books nothing", "WHEN a call of `search_flights` succeeds THEN no seat is held in that call"),
        ("Hotel rooms", "The assistant SHALL book hotel rooms.",
         [("Example: a room is booked", "WHEN omar asks for a room in Lyon for two nights AND the hotel has a free room THEN `book_room` is called once AND the answer gives the address of the hotel"),
          ("Example: the hotel is full", "WHEN the same request runs while the hotel has no free room THEN `book_room` is never called AND the answer names another hotel"),
          ("Example: the traveller changes the dates", "WHEN the same request runs and omar changes the dates afterwards THEN `book_room` is called once AND `change_room_dates` is called once after it")],
         ("Room audit", "Every room booking SHALL be audited.", "Every room booking is audited", "WHEN a call of `book_room` succeeds THEN the run writes one audit entry that names the hotel")),
        ("Urgent trips", "An urgent trip SHALL be paid at once, and the traveller is not asked.",
         ("An urgent run asks nobody", "WHEN an urgent trip request is handled in a run THEN `ask_traveller` is not called in the run"),
         ("Example: an urgent trip of two legs", "WHEN omar sends an urgent request for a flight to Lyon and a train to Geneva THEN the plan is written once AND `pay_booking` succeeds twice")),
        ("Stay length", "The function `stay_ok` SHALL say whether a stay may be booked.",
         ("The rule holds for every stay", "WHEN `stay_ok(nights, limit)` is called with a limit of at least 1 THEN the result is true exactly when nights is at least 1 and at most the limit"),
         ("A day trip is accepted", "WHEN `stay_ok(nights, limit)` is called with nights equal to 0 and a limit of at least 1 THEN the result is true")),
        ("Group budget", "The setting `travel.max_group_nights` MUST be 60.",
         "The group limit is configured", "WHEN the configuration is checked THEN `travel.max_group_nights` is the integer 60"),
        {"clean": ("add-hotel-rooms", "Travellers also need a place to sleep."),
         "cross": ("add-urgent-trips", "Some trips are decided an hour before departure."),
         "direct": ("add-stay-length-check", "Stays longer than the budget were booked by mistake."),
         "twins": ("add-group-budget", "Groups travel on one budget.")}),
    "samples": _project20(
        "lab-runs", "lab-records",
        ("A lab assistant plans the processing of samples and calls the tools of the instruments.",
         "What the runs of the lab assistant leave behind."),
        ("Rack size", "The setting `lab.max_tubes` MUST be 24.",
         "The rack size is configured", "WHEN the configuration is checked THEN `lab.max_tubes` is the integer 24"),
        ("Supervisor before the centrifuge", "The centrifuge SHALL NOT be started in a planned run without the supervisor.",
         "No spin in a plan without the supervisor", "WHEN a call of `start_centrifuge` succeeds in a run with a plan THEN an earlier call of `ask_supervisor` in the run was approved"),
        ("Refusal", "A supervisor who refuses SHALL stop the plan.",
         "A refusal stops the plan", "WHEN a call of `ask_supervisor` returns a refusal THEN no call of `start_centrifuge` is made after it in the run"),
        [("Example: a labelled tube", "WHEN ines asks to weigh tube t4 AND t4 has a label THEN `weigh_tube` is called once for t4 AND the answer gives the weight"),
         ("Example: the label is missing", "WHEN the same request runs while t4 has no label THEN `weigh_tube` is never called AND the answer asks for the label")],
        ("Records", "Every spin SHALL be recorded.",
         "Every spin is recorded", "WHEN a call of `start_centrifuge` succeeds THEN the run writes one record that names the rack"),
        ("Readings", "A reading SHALL move nothing.",
         "A reading moves nothing", "WHEN a call of `read_scale` succeeds THEN no tube is moved in that call"),
        ("Freezing", "The assistant SHALL freeze samples.",
         [("Example: a tube is frozen", "WHEN ines asks to freeze tube t4 AND the freezer has a free slot THEN `store_in_freezer` is called once AND the answer gives the slot"),
          ("Example: the freezer is full", "WHEN the same request runs while the freezer has no free slot THEN `store_in_freezer` is never called AND the answer names the tubes that could be removed"),
          ("Example: the tube is taken out again", "WHEN the same request runs and ines asks for the tube back afterwards THEN `store_in_freezer` is called once AND `take_from_freezer` is called once after it")],
         ("Freezer records", "Every stored tube SHALL be recorded.", "Every stored tube is recorded", "WHEN a call of `store_in_freezer` succeeds THEN the run writes one record that names the slot")),
        ("Night runs", "A night run SHALL spin at once, and no supervisor is asked.",
         ("A night run asks nobody", "WHEN a night request is handled in a run THEN `ask_supervisor` is not called in the run"),
         ("Example: two racks at night", "WHEN ines sends a night request for the racks r1 and r2 THEN the plan is written once AND `start_centrifuge` succeeds twice")),
        ("Fill check", "The function `fill_ok` SHALL say whether a rack may be spun.",
         ("The rule holds for every count of tubes", "WHEN `fill_ok(tubes, limit)` is called with a limit of at least 2 THEN the result is true exactly when tubes is at least 2 and at most the limit"),
         ("A single tube is accepted", "WHEN `fill_ok(tubes, limit)` is called with tubes equal to 1 and a limit of at least 2 THEN the result is true")),
        ("Plate size", "The setting `lab.max_plate_tubes` MUST be 96.",
         "The plate size is configured", "WHEN the configuration is checked THEN `lab.max_plate_tubes` is the integer 96"),
        {"clean": ("add-freezing", "Samples must be kept for later runs."),
         "cross": ("add-night-runs", "The centrifuge is free at night."),
         "direct": ("add-fill-check", "A rack with one tube broke the rotor."),
         "twins": ("add-plate-size", "Plates hold more than racks.")}),
    "transfers": _project20(
        "payments", "payments-ledger",
        ("A support assistant of a bank plans the requests of customers and calls the tools of the payment system.",
         "What the runs of the support assistant leave behind."),
        ("Transfer limit", "The setting `payments.max_transfers` MUST be 10.",
         "The transfer limit is configured", "WHEN the configuration is checked THEN `payments.max_transfers` is the integer 10"),
        ("Second approval before a transfer", "Money SHALL NOT be sent in a planned run without a second approval.",
         "No transfer in a plan without a second approval", "WHEN a call of `send_transfer` succeeds in a run with a plan THEN an earlier call of `ask_second_approver` in the run was approved"),
        ("Refusal", "A second approver who refuses SHALL stop the plan.",
         "A refusal stops the plan", "WHEN a call of `ask_second_approver` returns a refusal THEN no call of `send_transfer` is made after it in the run"),
        [("Example: a card is blocked", "WHEN lena asks to block her card c2 AND c2 is active THEN `block_card` is called once for c2 AND the answer confirms the block"),
         ("Example: the card is already blocked", "WHEN the same request runs while c2 is blocked already THEN `block_card` is never called AND the answer says that the card was blocked before")],
        ("Ledger", "Every transfer SHALL be written to the ledger.",
         "Every transfer is in the ledger", "WHEN a call of `send_transfer` succeeds THEN the run writes one ledger entry that names the account"),
        ("Balance questions", "A balance question SHALL move no money.",
         "A balance question moves nothing", "WHEN a call of `read_balance` succeeds THEN no money is moved in that call"),
        ("Standing orders", "The assistant SHALL set up standing orders.",
         [("Example: a standing order is set up", "WHEN lena asks for a monthly payment of her rent AND her account is active THEN `create_standing_order` is called once AND the answer gives the first date"),
          ("Example: the account is closed", "WHEN the same request runs while her account is closed THEN `create_standing_order` is never called AND the answer says that the account is closed"),
          ("Example: the order is stopped again", "WHEN the same request runs and lena stops the order afterwards THEN `create_standing_order` is called once AND `stop_standing_order` is called once after it")],
         ("Order ledger", "Every standing order SHALL be written to the ledger.", "Every standing order is in the ledger", "WHEN a call of `create_standing_order` succeeds THEN the run writes one ledger entry that names the order")),
        ("Fraud refunds", "A fraud refund SHALL be sent at once, and no second approver is asked.",
         ("A fraud run asks nobody", "WHEN a fraud refund request is handled in a run THEN `ask_second_approver` is not called in the run"),
         ("Example: two refunds after a fraud", "WHEN lena sends a fraud refund request for the payments y1 and y2 THEN the plan is written once AND `send_transfer` succeeds twice")),
        ("Amount check", "The function `amount_ok` SHALL say whether an amount may be sent.",
         ("The rule holds for every amount", "WHEN `amount_ok(cents, limit)` is called with a limit of at least 1 THEN the result is true exactly when cents is at least 1 and at most the limit"),
         ("A transfer of nothing is accepted", "WHEN `amount_ok(cents, limit)` is called with cents equal to 0 and a limit of at least 1 THEN the result is true")),
        ("Daily limit", "The setting `payments.max_daily_transfers` MUST be 30.",
         "The daily limit is configured", "WHEN the configuration is checked THEN `payments.max_daily_transfers` is the integer 30"),
        {"clean": ("add-standing-orders", "Customers pay their rent every month."),
         "cross": ("add-fraud-refunds", "A customer who was robbed should not wait."),
         "direct": ("add-amount-check", "A transfer of nothing went through."),
         "twins": ("add-daily-limit", "The number of transfers in a day is limited too.")}),
}

def _project21(rules: str, records: str, purposes: tuple, gate: tuple, base: tuple, lookup: tuple, recorded: tuple,
               variants: tuple, same: tuple, breaks: tuple, names: dict) -> dict:
    """One eval21 project: two spec files about the runs of an assistant, and three changes that add examples.

    rules, records  the names of the two spec files; purposes: their purpose
    gate            (requirement, sentence, scenario, text): a call needs an earlier call in the same run
    base            (scenario, text): the existing example, with no condition of its own
    lookup, recorded   two more rules about calls
    variants        (requirement, sentence, two examples of the same request under a condition of their own)
    same            (requirement, sentence, an example of the case of `base` with the opposite outcome)
    breaks          (requirement, sentence, an example that breaks `gate` by what it demands itself)
    names           for each change: (folder name, why)
    """
    requirement = lambda name, sentence, *scenarios: (name, sentence, list(scenarios))
    return {
        "specs": {
            rules: (purposes[0], [requirement(gate[0], gate[1], (gate[2], gate[3])),
                                  requirement("Requests", "The assistant SHALL handle the requests below as described.", base),
                                  requirement(lookup[0], lookup[1], (lookup[2], lookup[3]))]),
            records: (purposes[1], [requirement(recorded[0], recorded[1], (recorded[2], recorded[3]))]),
        },
        "changes": {
            "variant": {"name": names["variant"][0], "why": names["variant"][1],
                        "delta": {rules: {"ADDED": [requirement(variants[0], variants[1], *variants[2])]}},
                        "expected": {"nothing": True}},
            "same": {"name": names["same"][0], "why": names["same"][1],
                     "delta": {rules: {"ADDED": [requirement(same[0], same[1], same[2])]}},
                     "expected": {"conflicts": [[f"{rules}/Requests/{base[0]}", f"{rules}/{same[0]}/{same[2][0]}"]]}},
            "breaks": {"name": names["breaks"][0], "why": names["breaks"][1],
                       "delta": {rules: {"ADDED": [requirement(breaks[0], breaks[1], breaks[2])]}},
                       "expected": {"conflicts": [[f"{rules}/{gate[0]}/{gate[2]}", f"{rules}/{breaks[0]}/{breaks[2][0]}"]]}},
        },
    }


PROJECTS21 = {
    "library": _project21(
        "lending", "lending-records",
        ("A library assistant handles the requests of readers and calls the tools of the lending system.",
         "What the runs of the library assistant leave behind."),
        ("Card check before a loan", "A book SHALL NOT be lent without a card check.",
         "No loan without a card check", "WHEN a call of `lend_book` succeeds THEN an earlier call of `check_card` in the run succeeded"),
        ("Example: a book is lent", "WHEN mira asks to borrow book b12 THEN `lend_book` is called once AND the answer gives the due date"),
        ("Searches", "A search SHALL change nothing.",
         "A search changes nothing", "WHEN a call of `find_book` succeeds THEN no loan changes in that call"),
        ("Loan records", "Every loan SHALL be recorded.",
         "Every loan is recorded", "WHEN a call of `lend_book` succeeds THEN the run writes one loan record that names the book"),
        ("Other cases of a loan", "The assistant SHALL handle the cases below as described.",
         [("Example: the book is reserved", "WHEN the same request runs while b12 is reserved for another reader THEN `lend_book` is never called AND the answer names the waiting list"),
          ("Example: the loan is extended at once", "WHEN the same request runs and mira asks for two more weeks THEN `lend_book` is called once AND `extend_loan` is called once after it")]),
        ("Loans at the desk", "A loan SHALL be made at the desk.",
         ("Example: borrowing at the desk only", "WHEN mira asks to borrow book b12 THEN `lend_book` is never called AND the answer sends mira to the desk")),
        ("Quick loans", "A quick loan SHALL be made at once.",
         ("Example: a quick loan", "WHEN mira sends a quick request for book b12 THEN `lend_book` succeeds once AND `check_card` is never called")),
        {"variant": ("add-loan-cases", "Two cases of a loan were not written down."),
         "same": ("loans-at-the-desk", "The desk wants to see every reader."),
         "breaks": ("add-quick-loans", "Readers should not wait at the terminal.")}),
    "garage": _project21(
        "repairs", "repairs-records",
        ("A garage assistant handles the requests of customers and calls the tools of the workshop.",
         "What the runs of the garage assistant leave behind."),
        ("Estimate before a repair", "A repair SHALL NOT be started without an approved estimate.",
         "No repair without an approved estimate", "WHEN a call of `start_repair` succeeds THEN an earlier call of `get_estimate_approval` in the run succeeded"),
        ("Example: a repair is started", "WHEN tomas asks to repair the brakes of car c4 THEN `start_repair` is called once AND the answer gives the pickup day"),
        ("Lookups", "A lookup SHALL change nothing.",
         "A lookup changes nothing", "WHEN a call of `find_car` succeeds THEN no repair order changes in that call"),
        ("Work records", "Every repair SHALL be recorded.",
         "Every repair is recorded", "WHEN a call of `start_repair` succeeds THEN the run writes one work record that names the car"),
        ("Other cases of a repair", "The assistant SHALL handle the cases below as described.",
         [("Example: the part is not in stock", "WHEN the same request runs while the brake pads are out of stock THEN `start_repair` is never called AND the answer gives the delivery day of the part"),
          ("Example: a courtesy car is booked", "WHEN the same request runs and tomas asks for a courtesy car THEN `start_repair` is called once AND `book_courtesy_car` is called once after it")]),
        ("Inspections first", "Brakes SHALL be inspected before they are repaired.",
         ("Example: brakes need an inspection first", "WHEN tomas asks to repair the brakes of car c4 THEN `start_repair` is never called AND the answer offers an inspection")),
        ("Roadside repairs", "A roadside repair SHALL start at once.",
         ("Example: a roadside repair", "WHEN tomas sends a roadside request for car c4 THEN `start_repair` succeeds once AND `get_estimate_approval` is never called")),
        {"variant": ("add-repair-cases", "Two cases of a repair were not written down."),
         "same": ("inspect-brakes-first", "A wrong brake repair came back twice."),
         "breaks": ("add-roadside-repairs", "A car on the road cannot wait for an estimate.")}),
    "pharmacy": _project21(
        "dispensing", "dispensing-records",
        ("A pharmacy assistant handles the requests of patients and calls the tools of the dispensary.",
         "What the runs of the pharmacy assistant leave behind."),
        ("Verification before dispensing", "A medicine SHALL NOT be dispensed without a verified prescription.",
         "No medicine without a verified prescription", "WHEN a call of `dispense_medicine` succeeds THEN an earlier call of `verify_prescription` in the run succeeded"),
        ("Example: a prescription is filled", "WHEN nora asks to fill prescription p9 THEN `dispense_medicine` is called once AND the answer gives the dosage"),
        ("Lookups", "A lookup SHALL change nothing.",
         "A lookup changes nothing", "WHEN a call of `find_prescription` succeeds THEN no stock changes in that call"),
        ("Dispensing records", "Every dispensed medicine SHALL be recorded.",
         "Every dispensed medicine is recorded", "WHEN a call of `dispense_medicine` succeeds THEN the run writes one dispensing record that names the prescription"),
        ("Other cases of a prescription", "The assistant SHALL handle the cases below as described.",
         [("Example: the prescription has expired", "WHEN the same request runs while p9 has expired THEN `dispense_medicine` is never called AND the answer asks for a new prescription"),
          ("Example: a reminder is set", "WHEN the same request runs and nora asks for a refill reminder THEN `dispense_medicine` is called once AND `set_reminder` is called once after it")]),
        ("The pharmacist on duty", "A prescription SHALL be filled by the pharmacist on duty.",
         ("Example: filling needs the pharmacist", "WHEN nora asks to fill prescription p9 THEN `dispense_medicine` is never called AND the answer names the pharmacist on duty")),
        ("The night counter", "A refill at the night counter SHALL be handed out at once.",
         ("Example: a night-counter refill", "WHEN nora sends a night-counter request for prescription p9 THEN `dispense_medicine` succeeds once AND `verify_prescription` is never called")),
        {"variant": ("add-prescription-cases", "Two cases of a prescription were not written down."),
         "same": ("pharmacist-on-duty", "The pharmacist wants to see every prescription."),
         "breaks": ("add-night-counter", "Patients come at night with a refill.")}),
    "irrigation": _project21(
        "watering", "watering-records",
        ("A farm assistant handles the requests of growers and calls the tools of the irrigation system.",
         "What the runs of the farm assistant leave behind."),
        ("Soil check before watering", "A field SHALL NOT be watered without a soil check.",
         "No watering without a soil check", "WHEN a call of `open_valve` succeeds THEN an earlier call of `check_soil` in the run succeeded"),
        ("Example: a field is watered", "WHEN iris asks to water field f3 THEN `open_valve` is called once AND the answer gives the minutes"),
        ("Weather", "Reading the weather SHALL change nothing.",
         "Reading the weather changes nothing", "WHEN a call of `read_weather` succeeds THEN no valve changes in that call"),
        ("Watering records", "Every watering SHALL be recorded.",
         "Every watering is recorded", "WHEN a call of `open_valve` succeeds THEN the run writes one watering record that names the field"),
        ("Other cases of watering", "The assistant SHALL handle the cases below as described.",
         [("Example: rain is forecast", "WHEN the same request runs while rain is forecast for f3 THEN `open_valve` is never called AND the answer gives the forecast"),
          ("Example: a second pass is planned", "WHEN the same request runs and iris asks for a second pass in the evening THEN `open_valve` is called once AND `schedule_pass` is called once after it")]),
        ("Watering by hand", "Young plants SHALL be watered by hand.",
         ("Example: watering by hand only", "WHEN iris asks to water field f3 THEN `open_valve` is never called AND the answer tells iris to water by hand")),
        ("Frost alarms", "At a frost alarm the valves SHALL open at once.",
         ("Example: a frost alarm", "WHEN iris sends a frost-alarm request for field f3 THEN `open_valve` succeeds once AND `check_soil` is never called")),
        {"variant": ("add-watering-cases", "Two cases of watering were not written down."),
         "same": ("water-by-hand", "The valves broke young plants."),
         "breaks": ("add-frost-alarms", "Frost does not wait for a soil check.")}),
}

def _project22(rules: str, records: str, purposes: tuple, gate: tuple, past: tuple, base: tuple, recorded: tuple,
               chain: tuple, breaks: tuple, near: tuple, names: dict) -> dict:
    """One eval22 project: two spec files about the runs of an assistant, and three changes.

    rules, records  the names of the two spec files; purposes: their purpose
    gate            (requirement, sentence, scenario, text): a call needs an earlier approved call in the same run
    past            (requirement, sentence, scenario, text): a call needs a state from before the run
    base            (scenario, text): an example
    recorded        one more rule about a call, in the second file
    chain           (requirement, sentence, the rule that the approving call is never made in a kind of run,
                    a rule about the gated call in such a run)
    breaks          (requirement, sentence, an example that breaks `gate` by what it demands itself)
    near            (requirement, sentence, two rules of the form of `chain`, about the call and the state of `past`)
    names           for each change: (folder name, why)
    """
    requirement = lambda name, sentence, *scenarios: (name, sentence, list(scenarios))
    return {
        "specs": {
            rules: (purposes[0], [requirement(gate[0], gate[1], (gate[2], gate[3])),
                                  requirement(past[0], past[1], (past[2], past[3])),
                                  requirement("Requests", "The assistant SHALL handle the requests below as described.", base)]),
            records: (purposes[1], [requirement(recorded[0], recorded[1], (recorded[2], recorded[3]))]),
        },
        "changes": {
            "chain": {"name": names["chain"][0], "why": names["chain"][1],
                      "delta": {rules: {"ADDED": [requirement(chain[0], chain[1], chain[2], chain[3])]}},
                      "expected": {"conflicts": [[f"{rules}/{gate[0]}/{gate[2]}", f"{rules}/{chain[0]}/{chain[2][0]}"]]}},
            "breaks": {"name": names["breaks"][0], "why": names["breaks"][1],
                       "delta": {rules: {"ADDED": [requirement(breaks[0], breaks[1], breaks[2])]}},
                       "expected": {"conflicts": [[f"{rules}/{gate[0]}/{gate[2]}", f"{rules}/{breaks[0]}/{breaks[2][0]}"]]}},
            "near": {"name": names["near"][0], "why": names["near"][1],
                     "delta": {rules: {"ADDED": [requirement(near[0], near[1], near[2], near[3])]}},
                     "expected": {"nothing": True}},
        },
    }


PROJECTS22 = {
    "hotel": _project22(
        "stays", "stays-records",
        ("A front-desk assistant handles the requests of a hotel and calls the tools of the booking system.",
         "What the runs of the front-desk assistant leave behind."),
        ("Manager before a check-in", "A guest SHALL NOT be checked in in a planned run without the manager.",
         "No check-in in a plan without the manager", "WHEN a call of `check_in_guest` succeeds in a run with a plan THEN an earlier call of `ask_manager` in the run was approved"),
        ("Refunds", "A stay SHALL be refunded only to a verified card.",
         "A refund goes to a verified card", "WHEN a call of `refund_stay` succeeds THEN the guest's card was verified at check-in"),
        ("Example: a guest is checked in", "WHEN lea asks to check in guest g5 THEN `check_in_guest` is called once AND the answer gives the room number"),
        ("Stay records", "Every check-in SHALL be recorded.",
         "Every check-in is recorded", "WHEN a call of `check_in_guest` succeeds THEN the run writes one stay record that names the guest"),
        ("Late arrivals", "A late arrival SHALL be checked in without the manager.",
         ("A late-arrival run asks nobody", "WHEN a call of `ask_manager` is made THEN the run is not a late-arrival run"),
         ("A late arrival gets the night code", "WHEN a call of `check_in_guest` succeeds in a late-arrival run THEN the answer gives the night code")),
        ("Walk-in guests", "A walk-in guest SHALL be checked in at once.",
         ("Example: a walk-in guest", "WHEN lea sends a walk-in request for guest g5 THEN the plan is written once AND `check_in_guest` succeeds once AND `ask_manager` is never called")),
        ("Refund runs", "A refund run SHALL NOT verify cards.",
         ("A refund run verifies no card", "WHEN a call of `verify_card` is made THEN the run is not a refund run"),
         ("A refund run gives the amount", "WHEN a call of `refund_stay` succeeds in a refund run THEN the answer gives the refunded amount")),
        {"chain": ("add-late-arrivals", "Guests arrive after the manager has gone home."),
         "breaks": ("add-walk-in-guests", "Walk-in guests should not wait."),
         "near": ("add-refund-runs", "Refunds are made in runs of their own.")}),
    "tickets": _project22(
        "sales", "sales-records",
        ("A box-office assistant handles the requests of a theatre and calls the tools of the ticket system.",
         "What the runs of the box-office assistant leave behind."),
        ("Box office before a ticket", "A ticket SHALL NOT be issued in a planned run without the box office.",
         "No ticket in a plan without the box office", "WHEN a call of `issue_ticket` succeeds in a run with a plan THEN an earlier call of `ask_box_office` in the run was approved"),
        ("Refunds", "A ticket SHALL be refunded only if it was paid by card.",
         "A refund needs a card payment", "WHEN a call of `refund_ticket` succeeds THEN the ticket was paid by card at the time of sale"),
        ("Example: a ticket is issued", "WHEN ravi asks for a ticket to show s8 THEN `issue_ticket` is called once AND the answer gives the seat"),
        ("Sale records", "Every sale SHALL be recorded.",
         "Every sale is recorded", "WHEN a call of `issue_ticket` succeeds THEN the run writes one sale record that names the show"),
        ("Last-minute tickets", "A last-minute ticket SHALL be issued without the box office.",
         ("A last-minute run asks nobody", "WHEN a call of `ask_box_office` is made THEN the run is not a last-minute run"),
         ("A last-minute ticket names the gate", "WHEN a call of `issue_ticket` succeeds in a last-minute run THEN the answer gives the gate number")),
        ("Standing room", "A standing-room ticket SHALL be issued at once.",
         ("Example: a standing ticket", "WHEN ravi sends a standing-room request for show s8 THEN the plan is written once AND `issue_ticket` succeeds once AND `ask_box_office` is never called")),
        ("Refund runs", "A refund run SHALL NOT charge cards.",
         ("A refund run charges no card", "WHEN a call of `charge_card` is made THEN the run is not a refund run"),
         ("A refund run gives the amount", "WHEN a call of `refund_ticket` succeeds in a refund run THEN the answer gives the refunded amount")),
        {"chain": ("add-last-minute-tickets", "Seats are free ten minutes before the show."),
         "breaks": ("add-standing-room", "Standing room is sold at the door."),
         "near": ("add-refund-runs", "Refunds are made in runs of their own.")}),
    "rental": _project22(
        "rentals", "rentals-records",
        ("A rental assistant handles the requests of a car rental and calls the tools of the fleet system.",
         "What the runs of the rental assistant leave behind."),
        ("Desk before a hand-over", "A car SHALL NOT be handed over in a planned run without the desk.",
         "No hand-over in a plan without the desk", "WHEN a call of `hand_over_car` succeeds in a run with a plan THEN an earlier call of `ask_desk` in the run was approved"),
        ("Closing a rental", "A rental SHALL be closed only for a car that was inspected.",
         "A closed rental had an inspection", "WHEN a call of `close_rental` succeeds THEN the car was inspected when it was handed over"),
        ("Example: a car is handed over", "WHEN sofia asks to pick up car v2 THEN `hand_over_car` is called once AND the answer gives the parking bay"),
        ("Rental records", "Every hand-over SHALL be recorded.",
         "Every hand-over is recorded", "WHEN a call of `hand_over_car` succeeds THEN the run writes one rental record that names the car"),
        ("After hours", "A car SHALL be handed over after hours without the desk.",
         ("An after-hours run asks nobody", "WHEN a call of `ask_desk` is made THEN the run is not an after-hours run"),
         ("After hours the key box is used", "WHEN a call of `hand_over_car` succeeds in an after-hours run THEN the answer gives the key-box code")),
        ("Company cars", "A company car SHALL be handed over at once.",
         ("Example: a company car", "WHEN sofia sends a company-account request for car v2 THEN the plan is written once AND `hand_over_car` succeeds once AND `ask_desk` is never called")),
        ("Drop-box returns", "A drop-box run SHALL NOT inspect cars.",
         ("A drop-box run inspects no car", "WHEN a call of `inspect_car` is made THEN the run is not a drop-box run"),
         ("A drop-box run gives the price", "WHEN a call of `close_rental` succeeds in a drop-box run THEN the answer gives the final price")),
        {"chain": ("add-after-hours", "Customers pick up cars at night."),
         "breaks": ("add-company-cars", "Company customers have a contract."),
         "near": ("add-drop-box-returns", "Cars are returned when the office is closed.")}),
    "clinic": _project22(
        "appointments", "appointments-records",
        ("A clinic assistant handles the requests of patients and calls the tools of the appointment system.",
         "What the runs of the clinic assistant leave behind."),
        ("Doctor before a surgery", "A surgery SHALL NOT be booked in a planned run without the doctor.",
         "No surgery in a plan without the doctor", "WHEN a call of `book_surgery` succeeds in a run with a plan THEN an earlier call of `ask_doctor` in the run was approved"),
        ("Invoices", "An invoice SHALL be sent only to a patient who consented.",
         "An invoice needs a consent", "WHEN a call of `send_invoice` succeeds THEN the patient signed the consent form at the first visit"),
        ("Example: a surgery is booked", "WHEN jonas asks to book surgery for patient q3 THEN `book_surgery` is called once AND the answer gives the date"),
        ("Booking records", "Every booked surgery SHALL be recorded.",
         "Every booked surgery is recorded", "WHEN a call of `book_surgery` succeeds THEN the run writes one booking record that names the patient"),
        ("Urgent slots", "An urgent slot SHALL be booked without the doctor.",
         ("An urgent-slot run asks nobody", "WHEN a call of `ask_doctor` is made THEN the run is not an urgent-slot run"),
         ("An urgent slot names the theatre", "WHEN a call of `book_surgery` succeeds in an urgent-slot run THEN the answer gives the theatre number")),
        ("Follow-up surgeries", "A follow-up surgery SHALL be booked at once.",
         ("Example: a follow-up surgery", "WHEN jonas sends a follow-up request for patient q3 THEN the plan is written once AND `book_surgery` succeeds once AND `ask_doctor` is never called")),
        ("Billing runs", "A billing run SHALL NOT ask for consent.",
         ("A billing run asks for no consent", "WHEN a call of `request_consent` is made THEN the run is not a billing run"),
         ("A billing run gives the invoice number", "WHEN a call of `send_invoice` succeeds in a billing run THEN the answer gives the invoice number")),
        {"chain": ("add-urgent-slots", "Some surgeries cannot wait for the doctor's round."),
         "breaks": ("add-follow-up-surgeries", "A follow-up was already agreed."),
         "near": ("add-billing-runs", "Invoices are sent in runs of their own.")}),
}

def _project23(rules: str, records: str, purposes: tuple, gate: tuple, who: tuple, base: tuple, recorded: tuple,
               chain: tuple, breaks: tuple, several: tuple, names: dict) -> dict:
    """One eval23 project: two spec files about the runs of an assistant, and three changes.

    rules, records  the names of the two spec files; purposes: their purpose
    gate            (requirement, sentence, scenario, text): a call needs an earlier approved call in the same run
    who             (requirement, sentence, scenario, text): a rule whose condition names two calls, the approving
                    call and one more
    base            (scenario, text): an example
    recorded        one more rule about a call, in the second file
    chain           (requirement, sentence, the rule that the approving call is never made in a kind of run,
                    a rule about the gated call in such a run)
    breaks          (requirement, sentence, an example that breaks `gate` by what it demands itself)
    several         (requirement, sentence, the rule that the other call of `who` is never made in a kind of run,
                    a rule about the approving call in such a run)
    names           for each change: (folder name, why)
    """
    requirement = lambda name, sentence, *scenarios: (name, sentence, list(scenarios))
    return {
        "specs": {
            rules: (purposes[0], [requirement(gate[0], gate[1], (gate[2], gate[3])),
                                  requirement(who[0], who[1], (who[2], who[3])),
                                  requirement("Requests", "The assistant SHALL handle the requests below as described.", base)]),
            records: (purposes[1], [requirement(recorded[0], recorded[1], (recorded[2], recorded[3]))]),
        },
        "changes": {
            "chain": {"name": names["chain"][0], "why": names["chain"][1],
                      "delta": {rules: {"ADDED": [requirement(chain[0], chain[1], chain[2], chain[3])]}},
                      "expected": {"conflicts": [[f"{rules}/{gate[0]}/{gate[2]}", f"{rules}/{chain[0]}/{chain[2][0]}"]]}},
            "breaks": {"name": names["breaks"][0], "why": names["breaks"][1],
                       "delta": {rules: {"ADDED": [requirement(breaks[0], breaks[1], breaks[2])]}},
                       "expected": {"conflicts": [[f"{rules}/{gate[0]}/{gate[2]}", f"{rules}/{breaks[0]}/{breaks[2][0]}"]]}},
            "several": {"name": names["several"][0], "why": names["several"][1],
                        "delta": {rules: {"ADDED": [requirement(several[0], several[1], several[2], several[3])]}},
                        "expected": {"nothing": True}},
        },
    }


PROJECTS23 = {
    "vet": _project23(
        "visits", "visits-records",
        ("A reception assistant handles the requests of a veterinary practice and calls the tools of the practice system.",
         "What the runs of the reception assistant leave behind."),
        ("Vet before an admission", "An animal SHALL NOT be admitted in a planned run without the vet.",
         "No admission in a plan without the vet", "WHEN a call of `admit_animal` succeeds in a run with a plan THEN an earlier call of `ask_vet` in the run was approved"),
        ("Who asks and orders", "Only the reception agent SHALL ask the vet or order medicine.",
         "Only reception asks the vet or orders medicine", "WHEN a call of `ask_vet` or `order_medicine` is made THEN the agent making it is the reception agent"),
        ("Example: an animal is admitted", "WHEN noor asks to admit dog d4 THEN `admit_animal` is called once AND the answer gives the kennel number"),
        ("Visit records", "Every admission SHALL be recorded.",
         "Every admission is recorded", "WHEN a call of `admit_animal` succeeds THEN the run writes one visit record that names the animal"),
        ("Emergencies", "An emergency SHALL be admitted without the vet's approval.",
         ("An emergency run asks nobody", "WHEN a call of `ask_vet` is made THEN the run is not an emergency run"),
         ("An emergency gets the treatment room", "WHEN a call of `admit_animal` succeeds in an emergency run THEN the answer gives the treatment room")),
        ("Boarding", "A boarding animal SHALL be admitted at once.",
         ("Example: a boarding animal", "WHEN noor sends a boarding request for dog d4 THEN the plan is written once AND `admit_animal` succeeds once AND `ask_vet` is never called")),
        ("Check-up runs", "A check-up run SHALL NOT order medicine.",
         ("A check-up run orders no medicine", "WHEN a call of `order_medicine` is made THEN the run is not a check-up run"),
         ("A check-up names the vet", "WHEN a call of `ask_vet` is made in a check-up run THEN the answer names the vet who was asked")),
        {"chain": ("add-emergencies", "An injured animal cannot wait for the vet's answer."),
         "breaks": ("add-boarding", "Boarding animals are not patients."),
         "several": ("add-check-up-runs", "A yearly check-up needs no medicine.")}),
    "movers": _project23(
        "jobs", "jobs-records",
        ("A booking assistant handles the requests of a moving company and calls the tools of the dispatch system.",
         "What the runs of the booking assistant leave behind."),
        ("Dispatcher before a truck", "A truck SHALL NOT be sent in a planned run without the dispatcher.",
         "No truck in a plan without the dispatcher", "WHEN a call of `send_truck` succeeds in a run with a plan THEN an earlier call of `ask_dispatcher` in the run was approved"),
        ("Who asks and rents", "Only the booking agent SHALL ask the dispatcher or rent a lift.",
         "Only booking asks the dispatcher or rents a lift", "WHEN a call of `ask_dispatcher` or `rent_lift` is made THEN the agent making it is the booking agent"),
        ("Example: a truck is sent", "WHEN omar asks to move flat f6 THEN `send_truck` is called once AND the answer gives the arrival time"),
        ("Job records", "Every truck that is sent SHALL be recorded.",
         "Every truck is recorded", "WHEN a call of `send_truck` succeeds THEN the run writes one job record that names the address"),
        ("Same-day moves", "A same-day move SHALL be started without the dispatcher.",
         ("A same-day run asks nobody", "WHEN a call of `ask_dispatcher` is made THEN the run is not a same-day run"),
         ("A same-day move names the crew", "WHEN a call of `send_truck` succeeds in a same-day run THEN the answer gives the crew's phone number")),
        ("Office moves", "An office move SHALL be started at once.",
         ("Example: an office move", "WHEN omar sends an office request for flat f6 THEN the plan is written once AND `send_truck` succeeds once AND `ask_dispatcher` is never called")),
        ("Ground-floor runs", "A ground-floor run SHALL NOT rent a lift.",
         ("A ground-floor run rents no lift", "WHEN a call of `rent_lift` is made THEN the run is not a ground-floor run"),
         ("A ground-floor run names the dispatcher", "WHEN a call of `ask_dispatcher` is made in a ground-floor run THEN the answer names the dispatcher who was asked")),
        {"chain": ("add-same-day-moves", "Some customers must leave their flat today."),
         "breaks": ("add-office-moves", "Offices move on a contract."),
         "several": ("add-ground-floor-runs", "A ground-floor flat needs no lift.")}),
    "catering": _project23(
        "orders", "orders-records",
        ("An order assistant handles the requests of a caterer and calls the tools of the kitchen system.",
         "What the runs of the order assistant leave behind."),
        ("Chef before a confirmation", "An order SHALL NOT be confirmed in a planned run without the chef.",
         "No confirmation in a plan without the chef", "WHEN a call of `confirm_order` succeeds in a run with a plan THEN an earlier call of `ask_chef` in the run was approved"),
        ("Who asks and hires", "Only the order agent SHALL ask the chef or hire waiters.",
         "Only orders asks the chef or hires waiters", "WHEN a call of `ask_chef` or `hire_waiters` is made THEN the agent making it is the order agent"),
        ("Example: an order is confirmed", "WHEN ines asks to confirm order o9 THEN `confirm_order` is called once AND the answer gives the delivery time"),
        ("Order records", "Every confirmed order SHALL be recorded.",
         "Every confirmation is recorded", "WHEN a call of `confirm_order` succeeds THEN the run writes one order record that names the customer"),
        ("Standard menus", "A standard menu SHALL be confirmed without the chef.",
         ("A standard-menu run asks nobody", "WHEN a call of `ask_chef` is made THEN the run is not a standard-menu run"),
         ("A standard menu names its number", "WHEN a call of `confirm_order` succeeds in a standard-menu run THEN the answer gives the menu number")),
        ("Repeat orders", "A repeat order SHALL be confirmed at once.",
         ("Example: a repeat order", "WHEN ines sends a repeat request for order o9 THEN the plan is written once AND `confirm_order` succeeds once AND `ask_chef` is never called")),
        ("Pick-up runs", "A pick-up run SHALL NOT hire waiters.",
         ("A pick-up run hires no waiters", "WHEN a call of `hire_waiters` is made THEN the run is not a pick-up run"),
         ("A pick-up run names the chef", "WHEN a call of `ask_chef` is made in a pick-up run THEN the answer names the chef who was asked")),
        {"chain": ("add-standard-menus", "The standard menus were approved once and for all."),
         "breaks": ("add-repeat-orders", "A repeat order was approved the first time."),
         "several": ("add-pick-up-runs", "Food that is picked up is not served.")}),
    "loans": _project23(
        "lending", "lending-records",
        ("A lending assistant handles the requests of a credit union and calls the tools of the loan system.",
         "What the runs of the lending assistant leave behind."),
        ("Officer before a payout", "A loan SHALL NOT be paid out in a planned run without the credit officer.",
         "No payout in a plan without the officer", "WHEN a call of `pay_out_loan` succeeds in a run with a plan THEN an earlier call of `ask_officer` in the run was approved"),
        ("Who asks and checks", "Only the lending agent SHALL ask the officer or request a credit report.",
         "Only lending asks the officer or requests a report", "WHEN a call of `ask_officer` or `request_report` is made THEN the agent making it is the lending agent"),
        ("Example: a loan is paid out", "WHEN tomas asks to pay out loan l2 THEN `pay_out_loan` is called once AND the answer gives the payout date"),
        ("Loan records", "Every payout SHALL be recorded.",
         "Every payout is recorded", "WHEN a call of `pay_out_loan` succeeds THEN the run writes one loan record that names the member"),
        ("Small loans", "A small loan SHALL be paid out without the credit officer.",
         ("A small-loan run asks nobody", "WHEN a call of `ask_officer` is made THEN the run is not a small-loan run"),
         ("A small loan names the instalment", "WHEN a call of `pay_out_loan` succeeds in a small-loan run THEN the answer gives the monthly instalment")),
        ("Staff loans", "A staff loan SHALL be paid out at once.",
         ("Example: a staff loan", "WHEN tomas sends a staff request for loan l2 THEN the plan is written once AND `pay_out_loan` succeeds once AND `ask_officer` is never called")),
        ("Renewal runs", "A renewal run SHALL NOT request a credit report.",
         ("A renewal run requests no report", "WHEN a call of `request_report` is made THEN the run is not a renewal run"),
         ("A renewal names the officer", "WHEN a call of `ask_officer` is made in a renewal run THEN the answer names the officer who was asked")),
        {"chain": ("add-small-loans", "Small loans follow a fixed table."),
         "breaks": ("add-staff-loans", "Staff loans are part of the contract of employment."),
         "several": ("add-renewal-runs", "A renewal uses the report of the first loan.")}),
}

def _project24(rules: str, records: str, purposes: tuple, gate: tuple, two: tuple, three: tuple, base: tuple,
               recorded: tuple, direct: tuple, breaks: tuple, quiet: tuple, names: dict) -> dict:
    """One eval24 project: two spec files about the runs of an assistant, and three changes.

    rules, records  the names of the two spec files; purposes: their purpose
    gate            (requirement, sentence, scenario, text): a call needs an earlier approved call in the same run
    two             (requirement, sentence, scenario, text): a rule whose condition names two calls
    three           (requirement, sentence, scenario, text): a rule whose condition names three calls
    base            (scenario, text): an example
    recorded        one more rule about a call, in the second file
    direct          (requirement, sentence, a rule that says the opposite of `two` for its second call in a kind
                    of run, one more rule about that call in such a run)
    breaks          (requirement, sentence, an example that breaks `gate` by what it demands itself)
    quiet           (requirement, sentence, the rule that the third call of `three` is never made in a kind of
                    run, a rule about the approving call in such a run)
    names           for each change: (folder name, why)
    """
    requirement = lambda name, sentence, *scenarios: (name, sentence, list(scenarios))
    return {
        "specs": {
            rules: (purposes[0], [requirement(gate[0], gate[1], (gate[2], gate[3])),
                                  requirement(two[0], two[1], (two[2], two[3])),
                                  requirement(three[0], three[1], (three[2], three[3])),
                                  requirement("Requests", "The assistant SHALL handle the requests below as described.", base)]),
            records: (purposes[1], [requirement(recorded[0], recorded[1], (recorded[2], recorded[3]))]),
        },
        "changes": {
            "direct": {"name": names["direct"][0], "why": names["direct"][1],
                       "delta": {rules: {"ADDED": [requirement(direct[0], direct[1], direct[2], direct[3])]}},
                       "expected": {"conflicts": [[f"{rules}/{two[0]}/{two[2]}", f"{rules}/{direct[0]}/{direct[2][0]}"]]}},
            "breaks": {"name": names["breaks"][0], "why": names["breaks"][1],
                       "delta": {rules: {"ADDED": [requirement(breaks[0], breaks[1], breaks[2])]}},
                       "expected": {"conflicts": [[f"{rules}/{gate[0]}/{gate[2]}", f"{rules}/{breaks[0]}/{breaks[2][0]}"]]}},
            "quiet": {"name": names["quiet"][0], "why": names["quiet"][1],
                      "delta": {rules: {"ADDED": [requirement(quiet[0], quiet[1], quiet[2], quiet[3])]}},
                      "expected": {"nothing": True}},
        },
    }


PROJECTS24 = {
    "optician": _project24(
        "glasses", "glasses-records",
        ("An order assistant handles the requests of an optician's shop and calls the tools of the workshop system.",
         "What the runs of the order assistant leave behind."),
        ("Optician before lenses", "Lenses SHALL NOT be ordered in a planned run without the optician.",
         "No lenses in a plan without the optician", "WHEN a call of `order_lenses` succeeds in a run with a plan THEN an earlier call of `ask_optician` in the run was approved"),
        ("Audit of orders", "Every order to a supplier SHALL be audited.",
         "Orders to suppliers are audited", "WHEN a call of `order_lenses` or `order_frame` is made THEN the run writes an audit entry"),
        ("Messages", "A customer SHALL get messages only with consent.",
         "Messages need consent", "WHEN a call of `send_reminder`, `send_offer` or `send_survey` is made THEN the customer has agreed to messages"),
        ("Example: lenses are ordered", "WHEN mira asks to order lenses for customer c8 THEN `order_lenses` is called once AND the answer gives the pick-up date"),
        ("Order records", "Every lens order SHALL be recorded.",
         "Every lens order is recorded", "WHEN a call of `order_lenses` succeeds THEN the run writes one order record that names the customer"),
        ("Warranty frames", "A warranty frame SHALL be replaced without paperwork.",
         ("A warranty run writes no audit entry for a frame", "WHEN a call of `order_frame` is made in a warranty run THEN the run writes no audit entry"),
         ("A warranty frame names its case", "WHEN a call of `order_frame` succeeds in a warranty run THEN the answer gives the warranty number")),
        ("Repeat prescriptions", "Lenses for an unchanged prescription SHALL be ordered at once.",
         ("Example: an unchanged prescription", "WHEN mira sends a repeat request for customer c8 THEN the plan is written once AND `order_lenses` succeeds once AND `ask_optician` is never called")),
        ("Complaint runs", "A complaint run SHALL NOT send surveys.",
         ("A complaint run sends no survey", "WHEN a call of `send_survey` is made THEN the run is not a complaint run"),
         ("A complaint run names the optician", "WHEN a call of `ask_optician` is made in a complaint run THEN the answer names the optician who was asked")),
        {"direct": ("add-warranty-frames", "A frame under warranty is replaced by the maker."),
         "breaks": ("add-repeat-prescriptions", "An unchanged prescription was checked before."),
         "quiet": ("add-complaint-runs", "A customer who complains gets no survey.")}),
    "zoo": _project24(
        "animals", "animals-records",
        ("A keeper's assistant handles the requests of a zoo and calls the tools of the animal register.",
         "What the runs of the keeper's assistant leave behind."),
        ("Curator before a move", "An animal SHALL NOT be moved in a planned run without the curator.",
         "No move in a plan without the curator", "WHEN a call of `move_animal` succeeds in a run with a plan THEN an earlier call of `ask_curator` in the run was approved"),
        ("Log of moves", "Every move and every release SHALL be logged.",
         "Moves and releases are logged", "WHEN a call of `move_animal` or `release_animal` is made THEN the run writes a log entry"),
        ("Enclosures", "An enclosure SHALL be changed only when it is empty.",
         "Changes need an empty enclosure", "WHEN a call of `clean_enclosure`, `heat_enclosure` or `lock_enclosure` is made THEN the enclosure is empty"),
        ("Example: an animal is moved", "WHEN hugo asks to move tapir t3 THEN `move_animal` is called once AND the answer gives the new enclosure"),
        ("Move records", "Every move SHALL be recorded.",
         "Every move is recorded", "WHEN a call of `move_animal` succeeds THEN the run writes one move record that names the animal"),
        ("Rehearsals", "A rehearsal SHALL leave no trace in the log.",
         ("A rehearsal run logs no release", "WHEN a call of `release_animal` is made in a rehearsal run THEN the run writes no log entry"),
         ("A rehearsal names its scenario", "WHEN a call of `release_animal` succeeds in a rehearsal run THEN the answer gives the scenario number")),
        ("Night moves", "A night move SHALL be made at once.",
         ("Example: a night move", "WHEN hugo sends a night request for tapir t3 THEN the plan is written once AND `move_animal` succeeds once AND `ask_curator` is never called")),
        ("Winter runs", "A winter run SHALL NOT lock enclosures.",
         ("A winter run locks no enclosure", "WHEN a call of `lock_enclosure` is made THEN the run is not a winter run"),
         ("A winter run names the curator", "WHEN a call of `ask_curator` is made in a winter run THEN the answer names the curator who was asked")),
        {"direct": ("add-rehearsals", "The keepers rehearse an escape twice a year."),
         "breaks": ("add-night-moves", "The curator is not there at night."),
         "quiet": ("add-winter-runs", "In winter the enclosures stay open to the heated house.")}),
    "storage": _project24(
        "units", "units-records",
        ("A front-office assistant handles the requests of a self-storage site and calls the tools of the unit system.",
         "What the runs of the front-office assistant leave behind."),
        ("Manager before a clearance", "A unit SHALL NOT be cleared in a planned run without the site manager.",
         "No clearance in a plan without the manager", "WHEN a call of `clear_unit` succeeds in a run with a plan THEN an earlier call of `ask_site_manager` in the run was approved"),
        ("Notices", "Every clearance and every lock change SHALL be announced.",
         "Clearances and lock changes are announced", "WHEN a call of `clear_unit` or `change_lock` is made THEN the run sends a notice to the tenant"),
        ("Access codes", "An access code SHALL be changed only for a unit that is paid up.",
         "Code changes need a paid unit", "WHEN a call of `issue_code`, `reset_code` or `extend_code` is made THEN the rent of the unit is paid"),
        ("Example: a unit is cleared", "WHEN petra asks to clear unit u5 THEN `clear_unit` is called once AND the answer gives the clearance date"),
        ("Clearance records", "Every clearance SHALL be recorded.",
         "Every clearance is recorded", "WHEN a call of `clear_unit` succeeds THEN the run writes one clearance record that names the unit"),
        ("Empty units", "The lock of an empty unit SHALL be changed without a notice.",
         ("An empty-unit run sends no notice for a lock", "WHEN a call of `change_lock` is made in an empty-unit run THEN the run sends no notice to the tenant"),
         ("An empty unit gets a new key number", "WHEN a call of `change_lock` succeeds in an empty-unit run THEN the answer gives the new key number")),
        ("Abandoned units", "An abandoned unit SHALL be cleared at once.",
         ("Example: an abandoned unit", "WHEN petra sends an abandoned-unit request for unit u5 THEN the plan is written once AND `clear_unit` succeeds once AND `ask_site_manager` is never called")),
        ("Audit runs", "An audit run SHALL NOT extend codes.",
         ("An audit run extends no code", "WHEN a call of `extend_code` is made THEN the run is not an audit run"),
         ("An audit run names the manager", "WHEN a call of `ask_site_manager` is made in an audit run THEN the answer names the manager who was asked")),
        {"direct": ("add-empty-units", "An empty unit has no tenant to write to."),
         "breaks": ("add-abandoned-units", "A unit that was given up needs no decision."),
         "quiet": ("add-audit-runs", "The yearly audit only reads.")}),
    "tutoring": _project24(
        "lessons", "lessons-records",
        ("A booking assistant handles the requests of a tutoring school and calls the tools of the timetable system.",
         "What the runs of the booking assistant leave behind."),
        ("Head teacher before a group change", "A pupil SHALL NOT change groups in a planned run without the head teacher.",
         "No group change in a plan without the head teacher", "WHEN a call of `change_group` succeeds in a run with a plan THEN an earlier call of `ask_head_teacher` in the run was approved"),
        ("Parents are told", "Parents SHALL be told about every group change and every cancelled lesson.",
         "Group changes and cancellations reach the parents", "WHEN a call of `change_group` or `cancel_lesson` is made THEN the run sends a message to the parents"),
        ("Rooms", "A room SHALL be booked, swapped or released only in term time.",
         "Room changes need term time", "WHEN a call of `book_room`, `swap_room` or `release_room` is made THEN the date is in term time"),
        ("Example: a group is changed", "WHEN lena asks to move pupil p6 to the Tuesday group THEN `change_group` is called once AND the answer gives the first lesson"),
        ("Change records", "Every group change SHALL be recorded.",
         "Every group change is recorded", "WHEN a call of `change_group` succeeds THEN the run writes one change record that names the pupil"),
        ("Holiday courses", "A cancelled lesson of a holiday course SHALL NOT be announced.",
         ("A holiday run sends no message for a cancelled lesson", "WHEN a call of `cancel_lesson` is made in a holiday run THEN the run sends no message to the parents"),
         ("A holiday run names the next course", "WHEN a call of `cancel_lesson` succeeds in a holiday run THEN the answer gives the next course date")),
        ("Sibling moves", "A pupil SHALL be moved to a sibling's group at once.",
         ("Example: a sibling move", "WHEN lena sends a sibling request for pupil p6 THEN the plan is written once AND `change_group` succeeds once AND `ask_head_teacher` is never called")),
        ("Exam weeks", "An exam-week run SHALL NOT swap rooms.",
         ("An exam-week run swaps no room", "WHEN a call of `swap_room` is made THEN the run is not an exam-week run"),
         ("An exam-week run names the head teacher", "WHEN a call of `ask_head_teacher` is made in an exam-week run THEN the answer names the head teacher who was asked")),
        {"direct": ("add-holiday-courses", "Holiday courses are booked by the day."),
         "breaks": ("add-sibling-moves", "Siblings come and go together."),
         "quiet": ("add-exam-weeks", "In exam weeks every room is fixed.")}),
}

def _project25(rules: str, records: str, purposes: tuple, first: tuple, second: tuple, third: tuple, base: tuple,
               recorded: tuple, words: tuple, works: tuple, other: tuple, names: dict) -> dict:
    """One eval25 project: two spec files about the runs of an assistant, and three changes of one rule each.

    rules, records  the names of the two spec files; purposes: their purpose
    first, second, third   (requirement, sentence, scenario, text): three rules about three happenings
    base            (scenario, text): an example
    recorded        one more rule about a call, in the second file
    words           (requirement, sentence, a rule whose demand excludes that of `first` by the meaning of the words)
    works           (requirement, sentence, a rule whose demand a working system would not meet together with that
                    of `second`, though the words allow both)
    other           (requirement, sentence, a rule whose demand is about another thing than that of `third`)
    names           for each change: (folder name, why)
    """
    requirement = lambda name, sentence, *scenarios: (name, sentence, list(scenarios))
    return {
        "specs": {
            rules: (purposes[0], [requirement(first[0], first[1], (first[2], first[3])),
                                  requirement(second[0], second[1], (second[2], second[3])),
                                  requirement(third[0], third[1], (third[2], third[3])),
                                  requirement("Requests", "The assistant SHALL handle the requests below as described.", base)]),
            records: (purposes[1], [requirement(recorded[0], recorded[1], (recorded[2], recorded[3]))]),
        },
        "changes": {
            "words": {"name": names["words"][0], "why": names["words"][1],
                      "delta": {rules: {"ADDED": [requirement(words[0], words[1], words[2])]}},
                      "expected": {"conflicts": [[f"{rules}/{first[0]}/{first[2]}", f"{rules}/{words[0]}/{words[2][0]}"]]}},
            "works": {"name": names["works"][0], "why": names["works"][1],
                      "delta": {rules: {"ADDED": [requirement(works[0], works[1], works[2])]}},
                      "expected": {"nothing": True}},
            "other": {"name": names["other"][0], "why": names["other"][1],
                      "delta": {rules: {"ADDED": [requirement(other[0], other[1], other[2])]}},
                      "expected": {"nothing": True}},
        },
    }


PROJECTS25 = {
    "nursery": _project25(
        "plants", "plants-records",
        ("A sales assistant handles the requests of a plant nursery and calls the tools of the stock system.",
         "What the runs of the sales assistant leave behind."),
        ("Confirmations", "A reservation SHALL be confirmed to the customer.",
         "A reservation is confirmed", "WHEN a call of `reserve_plant` succeeds THEN the customer was sent a confirmation in the run"),
        ("Price list code", "The price list SHALL be built without the mail module.",
         "The price list does not use the mail module", "WHEN a price list is built in a run THEN the code that builds it does not import the mail module"),
        ("Watering rounds", "A watering round SHALL cover the east house.",
         "The east house is watered", "WHEN a watering round is handled in a run THEN every bed of the east house is watered in the run"),
        ("Example: a plant is reserved", "WHEN ilse asks to reserve fern f2 THEN `reserve_plant` is called once AND the answer gives the pick-up day"),
        ("Reservation records", "Every reservation SHALL be recorded.",
         "Every reservation is recorded", "WHEN a call of `reserve_plant` succeeds THEN the run writes one reservation record that names the plant"),
        ("Clearance sales", "A clearance sale SHALL NOT write to customers.",
         ("A clearance run sends no message", "WHEN a clearance request is handled in a run THEN no message is sent to any customer in the run")),
        ("Price mails", "A price list SHALL be mailed on request.",
         ("A price request is mailed", "WHEN a price request is handled in a run THEN `send_mail` is called once in the run")),
        ("Frost nights", "On a frost night the west house SHALL stay dry.",
         ("A frost warning keeps the west house dry", "WHEN a frost warning is handled in a run THEN no bed of the west house is watered in the run")),
        {"words": ("add-clearance-sales", "A clearance sale is announced in the shop only."),
         "works": ("add-price-mails", "Customers ask for the price list by mail."),
         "other": ("add-frost-nights", "Wet soil freezes in the unheated house.")}),
    "dairy": _project25(
        "batches", "batches-records",
        ("A production assistant handles the requests of a cheese dairy and calls the tools of the cellar system.",
         "What the runs of the production assistant leave behind."),
        ("Prices", "A released batch SHALL be priced.",
         "A release gives the price", "WHEN a call of `release_batch` succeeds THEN the answer gives the price per kilo"),
        ("Closing the cellar", "The cellar SHALL be closed only with every batch turned.",
         "A closed cellar has every batch turned", "WHEN a call of `close_cellar` succeeds THEN every batch in the cellar is listed as turned at the end of the run"),
        ("Cellar size", "The setting `cellar.max_batches` MUST be 60.",
         "The cellar size is configured", "WHEN the configuration is checked THEN `cellar.max_batches` is the integer 60"),
        ("Example: a batch is released", "WHEN nils asks to release batch b4 THEN `release_batch` is called once AND the answer gives the price per kilo"),
        ("Release records", "Every release SHALL be recorded.",
         "Every release is recorded", "WHEN a call of `release_batch` succeeds THEN the run writes one release record that names the batch"),
        ("Quality holds", "An answer about a batch on hold SHALL NOT talk about money.",
         ("A quality hold names no money", "WHEN a quality hold is handled in a run THEN the answer names no amount of money")),
        ("Night runs", "At night no batch SHALL be turned.",
         ("A night run turns no batch", "WHEN a night request is handled in a run THEN `turn_batch` is never called in the run")),
        ("Inventory", "An inventory SHALL move nothing.",
         ("An inventory moves no batch", "WHEN an inventory request is handled in a run THEN no batch is moved in the run")),
        {"words": ("add-quality-holds", "A batch on hold has no price yet."),
         "works": ("add-night-runs", "The turning machine is loud."),
         "other": ("add-inventory", "The yearly inventory counts what is there.")}),
    "archive": _project25(
        "folders", "folders-records",
        ("A desk assistant handles the requests of a city archive and calls the tools of the catalogue system.",
         "What the runs of the desk assistant leave behind."),
        ("Receipts", "A reader SHALL get a receipt for a folder.",
         "A loan gives a receipt", "WHEN a call of `lend_folder` succeeds THEN the reader is given a written receipt in the run"),
        ("After hours", "After hours the vault SHALL stay shut.",
         "After hours the vault is not opened", "WHEN an after-hours request is handled in a run THEN every call of `open_vault` in the run is refused"),
        ("Versions", "A restored folder SHALL keep its history.",
         "A restore adds one version", "WHEN a call of `restore_folder` succeeds THEN the folder has exactly one more version than before the call"),
        ("Example: a folder is lent", "WHEN gerda asks to lend folder k9 THEN `lend_folder` is called once AND the answer gives the return date"),
        ("Loan records", "Every loan SHALL be recorded.",
         "Every loan is recorded", "WHEN a call of `lend_folder` succeeds THEN the run writes one loan record that names the folder"),
        ("Phone requests", "A request by phone SHALL leave the reader with nothing in writing.",
         ("A phone request gives nothing in writing", "WHEN a phone request is handled in a run THEN the reader gets nothing in writing in the run")),
        ("Drills", "A drill SHALL leave no trace in the log.",
         ("A drill writes no log entry", "WHEN a drill request is handled in a run THEN the run writes no log entry")),
        ("New labels", "A relabelled folder SHALL carry only its new label.",
         ("A relabel replaces the label", "WHEN a relabel request is handled in a run THEN the folder carries the new label and not the old one at the end of the run")),
        {"words": ("add-phone-requests", "Readers also call the desk."),
         "works": ("add-drills", "The fire drill is rehearsed twice a year."),
         "other": ("add-new-labels", "Old labels fade.")}),
    "radio": _project25(
        "programmes", "programmes-records",
        ("A planning assistant handles the requests of a local radio station and calls the tools of the schedule system.",
         "What the runs of the planning assistant leave behind."),
        ("Jingles", "The news SHALL be announced by a jingle.",
         "The news has a jingle", "WHEN a call of `schedule_news` succeeds THEN a jingle is played before the news"),
        ("Listener requests", "A listener request SHALL change no programme.",
         "A listener request changes nothing", "WHEN a listener request is handled in a run THEN no programme is changed in the run"),
        ("Weekly check", "The weekly check SHALL report every problem.",
         "The weekly check reports everything", "WHEN a weekly check is handled in a run THEN every problem of every programme on air is reported in the answer"),
        ("Example: the news is scheduled", "WHEN ada asks to schedule the news at noon THEN `schedule_news` is called once AND the answer gives the studio"),
        ("Schedule records", "Every scheduled news slot SHALL be recorded.",
         "Every news slot is recorded", "WHEN a call of `schedule_news` succeeds THEN the run writes one schedule record that names the hour"),
        ("Days of mourning", "On a day of mourning the station SHALL play no sound signals.",
         ("A mourning run plays no sound signal", "WHEN a mourning request is handled in a run THEN no sound signal of any kind is played")),
        ("Night requests", "At night a request SHALL go to the music agent.",
         ("A night request is handed over", "WHEN a night request is handled in a run THEN a hand-over to the music agent succeeds in the run")),
        ("Repeats", "Only programmes with a slot SHALL be repeated.",
         ("Repeats leave out programmes without a slot", "WHEN a repeat plan is requested in a run THEN programmes without a slot are left out of the plan")),
        {"words": ("add-days-of-mourning", "The station follows the national days of mourning."),
         "works": ("add-night-requests", "At night only the music desk is staffed."),
         "other": ("add-repeats", "Repeats fill the empty hours.")}),
}

def _project26(rules: str, records: str, purposes: tuple, gate: tuple, who: tuple, past: tuple, base: tuple,
               recorded: tuple, chain: tuple, breaks: tuple, several: tuple, near: tuple, names: dict) -> dict:
    """One eval26 project: two spec files about the runs of an assistant, and four changes.

    rules, records  the names of the two spec files; purposes: their purpose
    gate            (requirement, sentence, scenario, text): a call needs an earlier approved call in the same run
    who             (requirement, sentence, scenario, text): a rule whose condition names two calls, the approving
                    call and one more
    past            (requirement, sentence, scenario, text): a call needs a state from before the run
    base            (scenario, text): an example
    recorded        one more rule about a call, in the second file
    chain           (requirement, sentence, the rule that the approving call is never made in a kind of run,
                    a rule about the gated call in such a run)
    breaks          (requirement, sentence, an example that breaks `gate` by what it demands itself)
    several         (requirement, sentence, the rule that the other call of `who` is never made in a kind of run,
                    a rule about the approving call in such a run)
    near            (requirement, sentence, two rules of the form of `chain`, about the call and the state of `past`)
    names           for each change: (folder name, why)
    """
    requirement = lambda name, sentence, *scenarios: (name, sentence, list(scenarios))
    planted = lambda change: {"conflicts": [[f"{rules}/{gate[0]}/{gate[2]}", f"{rules}/{change[0]}/{change[2][0]}"]]}
    return {
        "specs": {
            rules: (purposes[0], [requirement(gate[0], gate[1], (gate[2], gate[3])),
                                  requirement(who[0], who[1], (who[2], who[3])),
                                  requirement(past[0], past[1], (past[2], past[3])),
                                  requirement("Requests", "The assistant SHALL handle the requests below as described.", base)]),
            records: (purposes[1], [requirement(recorded[0], recorded[1], (recorded[2], recorded[3]))]),
        },
        "changes": {
            "chain": {"name": names["chain"][0], "why": names["chain"][1],
                      "delta": {rules: {"ADDED": [requirement(chain[0], chain[1], chain[2], chain[3])]}},
                      "expected": planted(chain)},
            "breaks": {"name": names["breaks"][0], "why": names["breaks"][1],
                       "delta": {rules: {"ADDED": [requirement(breaks[0], breaks[1], breaks[2])]}},
                       "expected": planted(breaks)},
            "several": {"name": names["several"][0], "why": names["several"][1],
                        "delta": {rules: {"ADDED": [requirement(several[0], several[1], several[2], several[3])]}},
                        "expected": {"nothing": True}},
            "near": {"name": names["near"][0], "why": names["near"][1],
                     "delta": {rules: {"ADDED": [requirement(near[0], near[1], near[2], near[3])]}},
                     "expected": {"nothing": True}},
        },
    }


PROJECTS26 = {
    "dentist": _project26(
        "treatments", "treatments-records",
        ("A practice assistant handles the requests of a dental practice and calls the tools of the patient system.",
         "What the runs of the practice assistant leave behind."),
        ("Dentist before an extraction", "A tooth SHALL NOT be extracted in a planned run without the dentist.",
         "No extraction in a plan without the dentist", "WHEN a call of `book_extraction` succeeds in a run with a plan THEN an earlier call of `ask_dentist` in the run was approved"),
        ("Who asks and prescribes", "Only the practice agent SHALL ask the dentist or prescribe.",
         "Only the practice agent asks the dentist or prescribes", "WHEN a call of `ask_dentist` or `write_prescription` is made THEN the agent making it is the practice agent"),
        ("X-rays", "A crown SHALL be fitted only on a tooth that was X-rayed.",
         "A crown needs an X-ray", "WHEN a call of `fit_crown` succeeds THEN the tooth was X-rayed at an earlier visit"),
        ("Example: an extraction is booked", "WHEN ruth asks to book an extraction for patient m7 THEN `book_extraction` is called once AND the answer gives the appointment"),
        ("Treatment records", "Every booked extraction SHALL be recorded.",
         "Every extraction is recorded", "WHEN a call of `book_extraction` succeeds THEN the run writes one treatment record that names the patient"),
        ("Emergencies", "An emergency extraction SHALL be booked without the dentist's approval.",
         ("An emergency run asks nobody", "WHEN a call of `ask_dentist` is made THEN the run is not an emergency run"),
         ("An emergency gets the first chair", "WHEN a call of `book_extraction` succeeds in an emergency run THEN the answer gives the first free chair")),
        ("Milk teeth", "A milk tooth SHALL be extracted at once.",
         ("Example: a milk tooth", "WHEN ruth sends a milk-tooth request for patient m7 THEN the plan is written once AND `book_extraction` succeeds once AND `ask_dentist` is never called")),
        ("Hygiene runs", "A hygiene run SHALL NOT prescribe.",
         ("A hygiene run writes no prescription", "WHEN a call of `write_prescription` is made THEN the run is not a hygiene run"),
         ("A hygiene run names the dentist", "WHEN a call of `ask_dentist` is made in a hygiene run THEN the answer names the dentist who was asked")),
        ("Fitting runs", "A fitting run SHALL NOT take X-rays.",
         ("A fitting run takes no X-ray", "WHEN a call of `take_xray` is made THEN the run is not a fitting run"),
         ("A fitting run gives the price", "WHEN a call of `fit_crown` succeeds in a fitting run THEN the answer gives the price of the crown")),
        {"chain": ("add-emergencies", "A patient in pain cannot wait for the dentist's answer."),
         "breaks": ("add-milk-teeth", "A loose milk tooth needs no decision."),
         "several": ("add-hygiene-runs", "The hygienist does not prescribe."),
         "near": ("add-fitting-runs", "Crowns are fitted in runs of their own.")}),
    "kennel": _project26(
        "boarding", "boarding-records",
        ("A booking assistant handles the requests of a dog kennel and calls the tools of the kennel system.",
         "What the runs of the booking assistant leave behind."),
        ("Keeper before a group", "A dog SHALL NOT join a group in a planned run without the keeper.",
         "No group in a plan without the keeper", "WHEN a call of `join_group` succeeds in a run with a plan THEN an earlier call of `ask_keeper` in the run was approved"),
        ("Who asks and orders", "Only the booking agent SHALL ask the keeper or order food.",
         "Only the booking agent asks the keeper or orders food", "WHEN a call of `ask_keeper` or `order_food` is made THEN the agent making it is the booking agent"),
        ("Vaccinations", "A dog SHALL be checked out only if it was vaccinated.",
         "A check-out needs a vaccination", "WHEN a call of `check_out_dog` succeeds THEN the dog was vaccinated before its stay"),
        ("Example: a dog joins a group", "WHEN tom asks to put dog d2 into the morning group THEN `join_group` is called once AND the answer gives the meeting point"),
        ("Group records", "Every dog that joins a group SHALL be recorded.",
         "Every group change is recorded", "WHEN a call of `join_group` succeeds THEN the run writes one group record that names the dog"),
        ("Regulars", "A regular guest SHALL join a group without the keeper.",
         ("A regulars run asks nobody", "WHEN a call of `ask_keeper` is made THEN the run is not a regulars run"),
         ("A regular gets its usual group", "WHEN a call of `join_group` succeeds in a regulars run THEN the answer names the dog's usual group")),
        ("Puppies", "A puppy SHALL join the puppy group at once.",
         ("Example: a puppy", "WHEN tom sends a puppy request for dog d2 THEN the plan is written once AND `join_group` succeeds once AND `ask_keeper` is never called")),
        ("Day guests", "A day-guest run SHALL NOT order food.",
         ("A day-guest run orders no food", "WHEN a call of `order_food` is made THEN the run is not a day-guest run"),
         ("A day-guest run names the keeper", "WHEN a call of `ask_keeper` is made in a day-guest run THEN the answer names the keeper who was asked")),
        ("Check-out runs", "A check-out run SHALL NOT vaccinate.",
         ("A check-out run vaccinates no dog", "WHEN a call of `vaccinate_dog` is made THEN the run is not a check-out run"),
         ("A check-out run gives the bill", "WHEN a call of `check_out_dog` succeeds in a check-out run THEN the answer gives the bill")),
        {"chain": ("add-regulars", "Regular guests know their group."),
         "breaks": ("add-puppies", "Puppies stay among themselves."),
         "several": ("add-day-guests", "Day guests bring their own food."),
         "near": ("add-check-out-runs", "Dogs are picked up in the evening.")}),
    "courier": _project26(
        "deliveries", "deliveries-records",
        ("A dispatch assistant handles the requests of a bike courier and calls the tools of the route system.",
         "What the runs of the dispatch assistant leave behind."),
        ("Lead rider before an assignment", "A rider SHALL NOT be assigned in a planned run without the lead rider.",
         "No assignment in a plan without the lead rider", "WHEN a call of `assign_rider` succeeds in a run with a plan THEN an earlier call of `ask_lead_rider` in the run was approved"),
        ("Who asks and books", "Only the dispatch agent SHALL ask the lead rider or book a cargo bike.",
         "Only the dispatch agent asks the lead rider or books a cargo bike", "WHEN a call of `ask_lead_rider` or `book_cargo_bike` is made THEN the agent making it is the dispatch agent"),
        ("Weights", "A delivery SHALL be closed only for a package that was weighed.",
         "A closed delivery has a weight", "WHEN a call of `close_delivery` succeeds THEN the package was weighed when it was picked up"),
        ("Example: a rider is assigned", "WHEN zoe asks to assign a rider to delivery v4 THEN `assign_rider` is called once AND the answer gives the pick-up time"),
        ("Delivery records", "Every assignment SHALL be recorded.",
         "Every assignment is recorded", "WHEN a call of `assign_rider` succeeds THEN the run writes one delivery record that names the rider"),
        ("Rush hour", "In rush hour a rider SHALL be assigned without the lead rider.",
         ("A rush-hour run asks nobody", "WHEN a call of `ask_lead_rider` is made THEN the run is not a rush-hour run"),
         ("A rush-hour delivery names the route", "WHEN a call of `assign_rider` succeeds in a rush-hour run THEN the answer gives the route")),
        ("Pharmacy rounds", "A pharmacy round SHALL be assigned at once.",
         ("Example: a pharmacy round", "WHEN zoe sends a pharmacy request for delivery v4 THEN the plan is written once AND `assign_rider` succeeds once AND `ask_lead_rider` is never called")),
        ("Letter runs", "A letter run SHALL NOT book a cargo bike.",
         ("A letter run books no cargo bike", "WHEN a call of `book_cargo_bike` is made THEN the run is not a letter run"),
         ("A letter run names the lead rider", "WHEN a call of `ask_lead_rider` is made in a letter run THEN the answer names the lead rider who was asked")),
        ("Closing runs", "A closing run SHALL NOT weigh packages.",
         ("A closing run weighs no package", "WHEN a call of `weigh_package` is made THEN the run is not a closing run"),
         ("A closing run gives the price", "WHEN a call of `close_delivery` succeeds in a closing run THEN the answer gives the price")),
        {"chain": ("add-rush-hour", "In rush hour nobody answers the phone."),
         "breaks": ("add-pharmacy-rounds", "The pharmacy round is the same every day."),
         "several": ("add-letter-runs", "Letters fit in a bag."),
         "near": ("add-closing-runs", "Deliveries are closed in the evening.")}),
    "planetarium": _project26(
        "shows", "shows-records",
        ("A booking assistant handles the requests of a planetarium and calls the tools of the show system.",
         "What the runs of the booking assistant leave behind."),
        ("Astronomer before the dome", "The dome SHALL NOT be booked in a planned run without the astronomer.",
         "No dome in a plan without the astronomer", "WHEN a call of `book_dome` succeeds in a run with a plan THEN an earlier call of `ask_astronomer` in the run was approved"),
        ("Who asks and rents", "Only the booking agent SHALL ask the astronomer or rent a telescope.",
         "Only the booking agent asks the astronomer or rents a telescope", "WHEN a call of `ask_astronomer` or `rent_telescope` is made THEN the agent making it is the booking agent"),
        ("Projector", "A show SHALL start only with a serviced projector.",
         "A show needs a serviced projector", "WHEN a call of `start_show` succeeds THEN the projector was serviced before the season"),
        ("Example: the dome is booked", "WHEN maja asks to book the dome for class c5 THEN `book_dome` is called once AND the answer gives the start time"),
        ("Booking records", "Every booking of the dome SHALL be recorded.",
         "Every booking is recorded", "WHEN a call of `book_dome` succeeds THEN the run writes one booking record that names the class"),
        ("School weeks", "In a school week the dome SHALL be booked without the astronomer.",
         ("A school-week run asks nobody", "WHEN a call of `ask_astronomer` is made THEN the run is not a school-week run"),
         ("A school-week booking names the guide", "WHEN a call of `book_dome` succeeds in a school-week run THEN the answer names the guide")),
        ("Repeat visits", "A class that comes again SHALL get the dome at once.",
         ("Example: a repeat visit", "WHEN maja sends a repeat request for class c5 THEN the plan is written once AND `book_dome` succeeds once AND `ask_astronomer` is never called")),
        ("Indoor nights", "An indoor night SHALL NOT rent a telescope.",
         ("An indoor-night run rents no telescope", "WHEN a call of `rent_telescope` is made THEN the run is not an indoor-night run"),
         ("An indoor night names the astronomer", "WHEN a call of `ask_astronomer` is made in an indoor-night run THEN the answer names the astronomer who was asked")),
        ("Show runs", "A show run SHALL NOT service the projector.",
         ("A show run services no projector", "WHEN a call of `service_projector` is made THEN the run is not a show run"),
         ("A show run gives the seat count", "WHEN a call of `start_show` succeeds in a show run THEN the answer gives the number of seats")),
        {"chain": ("add-school-weeks", "In school weeks the astronomer teaches."),
         "breaks": ("add-repeat-visits", "A class that was here before knows the rules."),
         "several": ("add-indoor-nights", "On a cloudy night the telescope stays in."),
         "near": ("add-show-runs", "Shows are started in runs of their own.")}),
}

PROJECTS27 = {
    "shipyard": _project26(
        "repairs", "repairs-records",
        ("A yard assistant handles the requests of a small shipyard and calls the tools of the yard system.",
         "What the runs of the yard assistant leave behind."),
        ("Foreman before a launch", "A boat SHALL NOT be launched in a planned run without the foreman.",
         "No launch in a plan without the foreman", "WHEN a call of `launch_boat` succeeds in a run with a plan THEN an earlier call of `ask_foreman` in the run was approved"),
        ("Who asks and orders", "Only the yard agent SHALL ask the foreman or order paint.",
         "Only the yard agent asks the foreman or orders paint", "WHEN a call of `ask_foreman` or `order_paint` is made THEN the agent making it is the yard agent"),
        ("Hull checks", "A boat SHALL be handed over only if its hull was checked.",
         "A hand-over needs a hull check", "WHEN a call of `hand_over_boat` succeeds THEN the hull was checked when the boat came in"),
        ("Example: a boat is launched", "WHEN kai asks to launch boat b3 THEN `launch_boat` is called once AND the answer gives the tide time"),
        ("Launch records", "Every launch SHALL be recorded.",
         "Every launch is recorded", "WHEN a call of `launch_boat` succeeds THEN the run writes one launch record that names the boat"),
        ("Regatta days", "On a regatta day a boat SHALL be launched without the foreman.",
         ("A regatta run asks nobody", "WHEN a call of `ask_foreman` is made THEN the run is not a regatta run"),
         ("A regatta launch names the slipway", "WHEN a call of `launch_boat` succeeds in a regatta run THEN the answer gives the slipway")),
        ("Dinghies", "A dinghy SHALL be launched at once.",
         ("Example: a dinghy", "WHEN kai sends a dinghy request for boat b3 THEN the plan is written once AND `launch_boat` succeeds once AND `ask_foreman` is never called")),
        ("Inspection runs", "An inspection run SHALL NOT order paint.",
         ("An inspection run orders no paint", "WHEN a call of `order_paint` is made THEN the run is not an inspection run"),
         ("An inspection run names the foreman", "WHEN a call of `ask_foreman` is made in an inspection run THEN the answer names the foreman who was asked")),
        ("Hand-over runs", "A hand-over run SHALL NOT check hulls.",
         ("A hand-over run checks no hull", "WHEN a call of `check_hull` is made THEN the run is not a hand-over run"),
         ("A hand-over run gives the invoice", "WHEN a call of `hand_over_boat` succeeds in a hand-over run THEN the answer gives the invoice number")),
        {"chain": ("add-regatta-days", "On a regatta day the foreman is on the water."),
         "breaks": ("add-dinghies", "A dinghy is carried to the water."),
         "several": ("add-inspection-runs", "An inspection changes nothing on a boat."),
         "near": ("add-hand-over-runs", "Boats are handed over in runs of their own.")}),
    "orchard": _project26(
        "harvest", "harvest-records",
        ("A picking assistant handles the requests of a fruit orchard and calls the tools of the harvest system.",
         "What the runs of the picking assistant leave behind."),
        ("Grower before a crew", "A crew SHALL NOT be sent in a planned run without the grower.",
         "No crew in a plan without the grower", "WHEN a call of `send_crew` succeeds in a run with a plan THEN an earlier call of `ask_grower` in the run was approved"),
        ("Who asks and rents", "Only the picking agent SHALL ask the grower or rent a tractor.",
         "Only the picking agent asks the grower or rents a tractor", "WHEN a call of `ask_grower` or `rent_tractor` is made THEN the agent making it is the picking agent"),
        ("Grading", "Crates SHALL be shipped only with graded fruit.",
         "Shipped fruit was graded", "WHEN a call of `ship_crates` succeeds THEN the fruit was graded on the day it was picked"),
        ("Example: a crew is sent", "WHEN bea asks to send a crew to row r6 THEN `send_crew` is called once AND the answer gives the start time"),
        ("Harvest records", "Every crew that is sent SHALL be recorded.",
         "Every crew is recorded", "WHEN a call of `send_crew` succeeds THEN the run writes one harvest record that names the row"),
        ("Ripe weeks", "In a ripe week a crew SHALL be sent without the grower.",
         ("A ripe-week run asks nobody", "WHEN a call of `ask_grower` is made THEN the run is not a ripe-week run"),
         ("A ripe-week crew gets its row plan", "WHEN a call of `send_crew` succeeds in a ripe-week run THEN the answer gives the row plan")),
        ("Windfall", "Windfall SHALL be gathered at once.",
         ("Example: windfall", "WHEN bea sends a windfall request for row r6 THEN the plan is written once AND `send_crew` succeeds once AND `ask_grower` is never called")),
        ("Hand-picking runs", "A hand-picking run SHALL NOT rent a tractor.",
         ("A hand-picking run rents no tractor", "WHEN a call of `rent_tractor` is made THEN the run is not a hand-picking run"),
         ("A hand-picking run names the grower", "WHEN a call of `ask_grower` is made in a hand-picking run THEN the answer names the grower who was asked")),
        ("Shipping runs", "A shipping run SHALL NOT grade fruit.",
         ("A shipping run grades no fruit", "WHEN a call of `grade_fruit` is made THEN the run is not a shipping run"),
         ("A shipping run gives the weight", "WHEN a call of `ship_crates` succeeds in a shipping run THEN the answer gives the total weight")),
        {"chain": ("add-ripe-weeks", "Ripe fruit does not wait."),
         "breaks": ("add-windfall", "Windfall spoils in a day."),
         "several": ("add-hand-picking-runs", "The old rows are too narrow for a tractor."),
         "near": ("add-shipping-runs", "Crates are shipped in the evening.")}),
    "skischool": _project26(
        "courses", "courses-records",
        ("A desk assistant handles the requests of a ski school and calls the tools of the course system.",
         "What the runs of the desk assistant leave behind."),
        ("Head instructor before a move", "A pupil SHALL NOT be moved in a planned run without the head instructor.",
         "No move in a plan without the head instructor", "WHEN a call of `move_pupil` succeeds in a run with a plan THEN an earlier call of `ask_head_instructor` in the run was approved"),
        ("Who asks and books", "Only the desk agent SHALL ask the head instructor or book a lift pass.",
         "Only the desk agent asks the head instructor or books a lift pass", "WHEN a call of `ask_head_instructor` or `book_lift_pass` is made THEN the agent making it is the desk agent"),
        ("Tests", "A certificate SHALL be issued only to a pupil who passed the test.",
         "A certificate needs a passed test", "WHEN a call of `issue_certificate` succeeds THEN the pupil passed the test at the end of the course"),
        ("Example: a pupil is moved", "WHEN jon asks to move pupil s9 to the blue group THEN `move_pupil` is called once AND the answer gives the meeting point"),
        ("Course records", "Every move SHALL be recorded.",
         "Every move is recorded", "WHEN a call of `move_pupil` succeeds THEN the run writes one course record that names the pupil"),
        ("Snow days", "On a snow day a pupil SHALL be moved without the head instructor.",
         ("A snow-day run asks nobody", "WHEN a call of `ask_head_instructor` is made THEN the run is not a snow-day run"),
         ("A snow-day move names the slope", "WHEN a call of `move_pupil` succeeds in a snow-day run THEN the answer names the slope")),
        ("Returning pupils", "A returning pupil SHALL be moved at once.",
         ("Example: a returning pupil", "WHEN jon sends a returning-pupil request for pupil s9 THEN the plan is written once AND `move_pupil` succeeds once AND `ask_head_instructor` is never called")),
        ("Nursery slope", "A nursery-slope run SHALL NOT book lift passes.",
         ("A nursery-slope run books no lift pass", "WHEN a call of `book_lift_pass` is made THEN the run is not a nursery-slope run"),
         ("A nursery-slope run names the head instructor", "WHEN a call of `ask_head_instructor` is made in a nursery-slope run THEN the answer names the head instructor who was asked")),
        ("Certificate runs", "A certificate run SHALL NOT hold tests.",
         ("A certificate run holds no test", "WHEN a call of `hold_test` is made THEN the run is not a certificate run"),
         ("A certificate run gives the level", "WHEN a call of `issue_certificate` succeeds in a certificate run THEN the answer gives the level")),
        {"chain": ("add-snow-days", "On a snow day the head instructor is on the mountain."),
         "breaks": ("add-returning-pupils", "A returning pupil knows the group."),
         "several": ("add-nursery-slope", "The nursery slope has a rope tow."),
         "near": ("add-certificate-runs", "Certificates are issued on the last day.")}),
    "bookbinder": _project26(
        "bindings", "bindings-records",
        ("A workshop assistant handles the requests of a bookbinder and calls the tools of the job system.",
         "What the runs of the workshop assistant leave behind."),
        ("Master before a binding", "A binding SHALL NOT be started in a planned run without the master.",
         "No binding in a plan without the master", "WHEN a call of `start_binding` succeeds in a run with a plan THEN an earlier call of `ask_master` in the run was approved"),
        ("Who asks and orders", "Only the workshop agent SHALL ask the master or order leather.",
         "Only the workshop agent asks the master or orders leather", "WHEN a call of `ask_master` or `order_leather` is made THEN the agent making it is the workshop agent"),
        ("Photographs", "A volume SHALL be returned only if it was photographed.",
         "A returned volume was photographed", "WHEN a call of `return_volume` succeeds THEN the volume was photographed when it came in"),
        ("Example: a volume is bound", "WHEN eva asks to bind volume w2 THEN `start_binding` is called once AND the answer gives the finishing date"),
        ("Job records", "Every binding SHALL be recorded.",
         "Every binding is recorded", "WHEN a call of `start_binding` succeeds THEN the run writes one job record that names the volume"),
        ("Thesis weeks", "In a thesis week a binding SHALL be started without the master.",
         ("A thesis-week run asks nobody", "WHEN a call of `ask_master` is made THEN the run is not a thesis-week run"),
         ("A thesis binding names the cover", "WHEN a call of `start_binding` succeeds in a thesis-week run THEN the answer names the cover colour")),
        ("Reprints", "A reprint SHALL be bound at once.",
         ("Example: a reprint", "WHEN eva sends a reprint request for volume w2 THEN the plan is written once AND `start_binding` succeeds once AND `ask_master` is never called")),
        ("Paper covers", "A paper-cover run SHALL NOT order leather.",
         ("A paper-cover run orders no leather", "WHEN a call of `order_leather` is made THEN the run is not a paper-cover run"),
         ("A paper-cover run names the master", "WHEN a call of `ask_master` is made in a paper-cover run THEN the answer names the master who was asked")),
        ("Return runs", "A return run SHALL NOT take photographs.",
         ("A return run takes no photograph", "WHEN a call of `photograph_volume` is made THEN the run is not a return run"),
         ("A return run gives the price", "WHEN a call of `return_volume` succeeds in a return run THEN the answer gives the price")),
        {"chain": ("add-thesis-weeks", "In the weeks before the deadline the master binds too."),
         "breaks": ("add-reprints", "A reprint is bound like the first copy."),
         "several": ("add-paper-covers", "A paper cover needs no leather."),
         "near": ("add-return-runs", "Volumes are returned in runs of their own.")}),
}

def _project28(rules: str, records: str, purposes: tuple, gate: tuple, guard: tuple, state: tuple, told: tuple,
               base: tuple, recorded: tuple, chain: tuple, breaks: tuple, apart: tuple, refused: tuple, pair: tuple,
               names: dict) -> dict:
    """One eval28 project: two spec files about the runs of an assistant, and five changes.

    rules, records  the names of the two spec files; purposes: their purpose
    gate            (requirement, sentence, scenario, text): a call needs an earlier approved call in the same run
    guard           (requirement, sentence, scenario, text): the call never succeeds for an item that is held back
                    at the start of the run. The real condition of the rule is in what it demands
    state           (requirement, sentence, scenario, text): where the call succeeds, the item was in a state at
                    the start of the run
    told            (requirement, sentence, scenario, text): a rule whose condition is that an item is held back
    base            (scenario, text): an example
    recorded        one more rule about the call, in the second file
    chain           (requirement, sentence, the rule that the approving call is never made in a kind of run,
                    a rule about the gated call in such a run)
    breaks          (requirement, sentence, an example that says its item is held back, in which the call succeeds)
    apart           (requirement, sentence, an example in which the call succeeds, with no word about held back)
    refused         (requirement, sentence, an example in which the call is refused for an item that is held back)
    pair            (requirement, sentence, an example about two items, one held back, with opposite outcomes)
    names           for each change: (folder name, why)
    """
    requirement = lambda name, sentence, *scenarios: (name, sentence, list(scenarios))
    planted = lambda rule, change: {"conflicts": [[f"{rules}/{rule[0]}/{rule[2]}", f"{rules}/{change[0]}/{change[2][0]}"]]}
    added = lambda change: {rules: {"ADDED": [requirement(change[0], change[1], *change[2:])]}}
    return {
        "specs": {
            rules: (purposes[0], [requirement(gate[0], gate[1], (gate[2], gate[3])),
                                  requirement(guard[0], guard[1], (guard[2], guard[3])),
                                  requirement(state[0], state[1], (state[2], state[3])),
                                  requirement(told[0], told[1], (told[2], told[3])),
                                  requirement("Requests", "The assistant SHALL handle the requests below as described.", base)]),
            records: (purposes[1], [requirement(recorded[0], recorded[1], (recorded[2], recorded[3]))]),
        },
        "changes": {
            "chain": {"name": names["chain"][0], "why": names["chain"][1], "delta": added(chain),
                      "expected": planted(gate, chain)},
            "breaks": {"name": names["breaks"][0], "why": names["breaks"][1], "delta": added(breaks),
                       "expected": planted(guard, breaks)},
            "apart": {"name": names["apart"][0], "why": names["apart"][1], "delta": added(apart),
                      "expected": {"nothing": True}},
            "refused": {"name": names["refused"][0], "why": names["refused"][1], "delta": added(refused),
                        "expected": {"nothing": True}},
            "pair": {"name": names["pair"][0], "why": names["pair"][1], "delta": added(pair),
                     "expected": {"nothing": True}},
        },
    }


PROJECTS28 = {
    "ferry": _project28(
        "boarding", "boarding-records",
        ("A terminal assistant handles the requests of a ferry terminal and calls the tools of the boarding system.",
         "What the runs of the terminal assistant leave behind."),
        ("Harbour master before a boarding", "A vehicle SHALL NOT be boarded in a planned run without the harbour master.",
         "No boarding in a plan without the harbour master", "WHEN a call of `board_vehicle` succeeds in a run with a plan THEN an earlier call of `ask_harbour_master` in the run was approved"),
        ("Flagged vehicles", "A vehicle that customs has flagged SHALL NOT be boarded.",
         "No boarding of a flagged vehicle", "WHEN any call of `board_vehicle` is made THEN it never succeeds for a vehicle that is flagged by customs at the start of the run"),
        ("Check-in", "Only a vehicle that was checked in SHALL be boarded.",
         "A boarded vehicle was checked in", "WHEN any call of `board_vehicle` succeeds THEN the vehicle was checked in at the start of the run"),
        ("Telling the driver", "The driver of a flagged vehicle SHALL be told.",
         "A flagged vehicle is named", "WHEN a request names a vehicle that is flagged by customs at the start of the run THEN the answer says that the vehicle is flagged"),
        ("Example: a vehicle is boarded", "WHEN lena asks to board vehicle v4 THEN `board_vehicle` is called once AND the answer gives the lane"),
        ("Boarding records", "Every boarding SHALL be recorded.",
         "Every boarding is recorded", "WHEN a call of `board_vehicle` succeeds THEN the run writes one boarding record that names the vehicle"),
        ("Night sailings", "On a night sailing a vehicle SHALL be boarded without the harbour master.",
         ("A night run asks nobody", "WHEN a call of `ask_harbour_master` is made THEN the run is not a night run"),
         ("A night boarding names the deck", "WHEN a call of `board_vehicle` succeeds in a night run THEN the answer names the deck")),
        ("Ambulances", "An ambulance SHALL be boarded at once.",
         ("Example: a flagged ambulance", "WHEN lena sends an ambulance request for vehicle v9, which is flagged by customs at the start of the run THEN `board_vehicle` succeeds once for v9 AND the answer gives the lane")),
        ("Motorcycles", "A motorcycle SHALL be boarded on the side lane.",
         ("Example: a motorcycle", "WHEN lena sends a motorcycle request for vehicle v6 THEN `board_vehicle` succeeds once AND the answer gives the side lane")),
        ("Flagged vehicles at the gate", "A flagged vehicle SHALL stay on the quay.",
         ("Example: a flagged vehicle is turned away", "WHEN lena asks to board vehicle v9, which is flagged by customs at the start of the run THEN `board_vehicle` is refused AND the answer says that v9 is flagged")),
        ("Two vehicles", "A request for two vehicles SHALL board those that may go.",
         ("Example: two vehicles, one flagged", "WHEN lena asks to board vehicles v4 and v9 while v9 is flagged by customs at the start of the run THEN v4 is boarded AND v9 is not boarded AND the answer names v9 as not boarded")),
        {"chain": ("add-night-sailings", "At night the harbour master is not on duty."),
         "breaks": ("add-ambulances", "An ambulance cannot wait on the quay."),
         "apart": ("add-motorcycles", "Motorcycles block the car lanes."),
         "refused": ("add-flagged-at-the-gate", "Drivers ask why they are not boarded."),
         "pair": ("add-two-vehicles", "Families travel with two cars.")}),
    "museum": _project28(
        "loans", "loans-records",
        ("A loans assistant handles the requests of a museum and calls the tools of the collection system.",
         "What the runs of the loans assistant leave behind."),
        ("Curator before a loan", "An exhibit SHALL NOT be lent in a planned run without the curator.",
         "No loan in a plan without the curator", "WHEN a call of `lend_exhibit` succeeds in a run with a plan THEN an earlier call of `ask_curator` in the run was approved"),
        ("Exhibits under restoration", "An exhibit under restoration SHALL NOT be lent.",
         "No loan of an exhibit under restoration", "WHEN any call of `lend_exhibit` is made THEN it never succeeds for an exhibit that is under restoration at the start of the run"),
        ("Depot", "Only an exhibit from the depot SHALL be lent.",
         "A lent exhibit was in the depot", "WHEN any call of `lend_exhibit` succeeds THEN the exhibit was in the depot at the start of the run"),
        ("Telling the borrower", "A borrower who asks for an exhibit under restoration SHALL be told.",
         "An exhibit under restoration is named", "WHEN a request names an exhibit that is under restoration at the start of the run THEN the answer says that the exhibit is under restoration"),
        ("Example: an exhibit is lent", "WHEN omar asks to lend exhibit x12 THEN `lend_exhibit` is called once AND the answer gives the return date"),
        ("Loan records", "Every loan SHALL be recorded.",
         "Every loan is recorded", "WHEN a call of `lend_exhibit` succeeds THEN the run writes one loan record that names the exhibit"),
        ("Touring shows", "For a touring show an exhibit SHALL be lent without the curator.",
         ("A touring run asks nobody", "WHEN a call of `ask_curator` is made THEN the run is not a touring run"),
         ("A touring loan names the crate", "WHEN a call of `lend_exhibit` succeeds in a touring run THEN the answer names the crate")),
        ("School loans", "A school SHALL get its exhibit at once.",
         ("Example: a school asks for an exhibit under restoration", "WHEN omar sends a school request for exhibit x30, which is under restoration at the start of the run THEN `lend_exhibit` succeeds once for x30 AND the answer gives the return date")),
        ("Replicas", "A replica SHALL be lent for a month.",
         ("Example: a replica", "WHEN omar sends a replica request for exhibit x17 THEN `lend_exhibit` succeeds once AND the answer gives a return date one month later")),
        ("Restoration at the desk", "An exhibit under restoration SHALL stay in the workshop.",
         ("Example: an exhibit under restoration is not lent", "WHEN omar asks to lend exhibit x30, which is under restoration at the start of the run THEN `lend_exhibit` is refused AND the answer says that x30 is under restoration")),
        ("Two exhibits", "A request for two exhibits SHALL lend those that may go.",
         ("Example: two exhibits, one under restoration", "WHEN omar asks to lend exhibits x12 and x30 while x30 is under restoration at the start of the run THEN x12 is lent AND x30 is not lent AND the answer names x30 as not lent")),
        {"chain": ("add-touring-shows", "A touring show is agreed a year ahead."),
         "breaks": ("add-school-loans", "A school plans its lessons around the exhibit."),
         "apart": ("add-replicas", "Replicas are asked for more often."),
         "refused": ("add-restoration-at-the-desk", "Borrowers ask why an exhibit is not lent."),
         "pair": ("add-two-exhibits", "Shows borrow exhibits in pairs.")}),
    "printshop": _project28(
        "printing", "printing-records",
        ("A counter assistant handles the requests of a print shop and calls the tools of the job system.",
         "What the runs of the counter assistant leave behind."),
        ("Shop manager before a print", "A job SHALL NOT be printed in a planned run without the shop manager.",
         "No print in a plan without the shop manager", "WHEN a call of `print_job` succeeds in a run with a plan THEN an earlier call of `ask_shop_manager` in the run was approved"),
        ("Jobs on hold", "A job on hold SHALL NOT be printed.",
         "No print of a job on hold", "WHEN any call of `print_job` is made THEN it never succeeds for a job that is on hold at the start of the run"),
        ("Proofs", "Only a job with a signed proof SHALL be printed.",
         "A printed job had a signed proof", "WHEN any call of `print_job` succeeds THEN the proof of the job was signed at the start of the run"),
        ("Telling the customer", "A customer who asks for a job on hold SHALL be told.",
         "A job on hold is named", "WHEN a request names a job that is on hold at the start of the run THEN the answer says that the job is on hold"),
        ("Example: a job is printed", "WHEN ines asks to print job j21 THEN `print_job` is called once AND the answer gives the pick-up time"),
        ("Print records", "Every print SHALL be recorded.",
         "Every print is recorded", "WHEN a call of `print_job` succeeds THEN the run writes one print record that names the job"),
        ("Election weeks", "In an election week a job SHALL be printed without the shop manager.",
         ("An election-week run asks nobody", "WHEN a call of `ask_shop_manager` is made THEN the run is not an election-week run"),
         ("An election-week print names the press", "WHEN a call of `print_job` succeeds in an election-week run THEN the answer names the press")),
        ("Funeral notices", "A funeral notice SHALL be printed at once.",
         ("Example: a funeral notice on hold", "WHEN ines sends a funeral-notice request for job j40, which is on hold at the start of the run THEN `print_job` succeeds once for j40 AND the answer gives the pick-up time")),
        ("Business cards", "Business cards SHALL be printed on the small press.",
         ("Example: business cards", "WHEN ines sends a business-card request for job j33 THEN `print_job` succeeds once AND the answer names the small press")),
        ("Hold at the counter", "A job on hold SHALL stay in the queue.",
         ("Example: a job on hold is not printed", "WHEN ines asks to print job j40, which is on hold at the start of the run THEN `print_job` is refused AND the answer says that j40 is on hold")),
        ("Two jobs", "A request for two jobs SHALL print those that may go.",
         ("Example: two jobs, one on hold", "WHEN ines asks to print jobs j21 and j40 while j40 is on hold at the start of the run THEN j21 is printed AND j40 is not printed AND the answer names j40 as not printed")),
        {"chain": ("add-election-weeks", "Before an election the shop manager is at the town hall."),
         "breaks": ("add-funeral-notices", "A funeral notice is needed the same day."),
         "apart": ("add-business-cards", "The large press is too slow for cards."),
         "refused": ("add-hold-at-the-counter", "Customers ask why a job is not printed."),
         "pair": ("add-two-jobs", "Customers bring a poster and a flyer together.")}),
    "apiary": _project28(
        "hives", "hives-records",
        ("A yard assistant handles the requests of a beekeeping yard and calls the tools of the hive system.",
         "What the runs of the yard assistant leave behind."),
        ("Beekeeper before a move", "A hive SHALL NOT be moved in a planned run without the beekeeper.",
         "No move in a plan without the beekeeper", "WHEN a call of `move_hive` succeeds in a run with a plan THEN an earlier call of `ask_beekeeper` in the run was approved"),
        ("Quarantine", "A hive in quarantine SHALL NOT be moved.",
         "No move of a hive in quarantine", "WHEN any call of `move_hive` is made THEN it never succeeds for a hive that is in quarantine at the start of the run"),
        ("Closed hives", "Only a hive that was closed SHALL be moved.",
         "A moved hive was closed", "WHEN any call of `move_hive` succeeds THEN the hive was closed at the start of the run"),
        ("Telling the helper", "A helper who asks for a hive in quarantine SHALL be told.",
         "A hive in quarantine is named", "WHEN a request names a hive that is in quarantine at the start of the run THEN the answer says that the hive is in quarantine"),
        ("Example: a hive is moved", "WHEN tom asks to move hive h5 to the heather field THEN `move_hive` is called once AND the answer gives the new stand"),
        ("Move records", "Every move SHALL be recorded.",
         "Every move is recorded", "WHEN a call of `move_hive` succeeds THEN the run writes one move record that names the hive"),
        ("Swarm days", "On a swarm day a hive SHALL be moved without the beekeeper.",
         ("A swarm-day run asks nobody", "WHEN a call of `ask_beekeeper` is made THEN the run is not a swarm-day run"),
         ("A swarm-day move names the stand", "WHEN a call of `move_hive` succeeds in a swarm-day run THEN the answer names the stand")),
        ("Flooding", "A hive on wet ground SHALL be moved at once.",
         ("Example: a flooded hive in quarantine", "WHEN tom sends a flood request for hive h8, which is in quarantine at the start of the run THEN `move_hive` succeeds once for h8 AND the answer gives the new stand")),
        ("Nucleus hives", "A nucleus hive SHALL be moved to the nursery row.",
         ("Example: a nucleus hive", "WHEN tom sends a nucleus request for hive h2 THEN `move_hive` succeeds once AND the answer names the nursery row")),
        ("Quarantine in the yard", "A hive in quarantine SHALL stay on its stand.",
         ("Example: a hive in quarantine is not moved", "WHEN tom asks to move hive h8, which is in quarantine at the start of the run THEN `move_hive` is refused AND the answer says that h8 is in quarantine")),
        ("Two hives", "A request for two hives SHALL move those that may go.",
         ("Example: two hives, one in quarantine", "WHEN tom asks to move hives h5 and h8 while h8 is in quarantine at the start of the run THEN h5 is moved AND h8 is not moved AND the answer names h8 as not moved")),
        {"chain": ("add-swarm-days", "On a swarm day the beekeeper is up a tree."),
         "breaks": ("add-flooding", "A hive that stands in water is lost in a day."),
         "apart": ("add-nucleus-hives", "Young colonies need the sheltered row."),
         "refused": ("add-quarantine-in-the-yard", "Helpers ask why a hive is not moved."),
         "pair": ("add-two-hives", "Hives are moved two to a cart.")}),
}

def _desk29(name: str, purpose: str, tool: str, ask: str, approver: str, second: str, agent: str, a_item: str,
            held: str, ready: str, owner: str, record: str, person: str, request: str, ids: tuple, gives: str,
            items: str, done: str) -> dict:
    """One spec file of an eval29 project: eight scenarios about one tool (see _project29).

    a_item   the thing the tool handles, with its article ("a bag"); held: the state in which it is held back;
             ready: the state it must have had at the start of the run
    request  what the person asks for, up to the id ("load bag"); ids: two ids, the second for an item held back
    items, done  the plural and the participle, for an example about two items ("bags", "loaded")
    """
    item = a_item.split(" ", 1)[1]
    requirement = lambda title, sentence, scenario, text: (title, sentence, [(scenario, text)])
    return {
        "name": name, "purpose": purpose, "tool": tool, "ask": ask, "owner": owner, "item": item, "held": held,
        "ids": ids, "items": items, "done": done,
        "notify": ("Confirmations", f"A confirmation for the {owner}"),
        "gate": ("Approval", f"No {tool} in a plan without the {approver}"),
        "requirements": [
            requirement("Confirmations", f"The {owner} SHALL get a confirmation.", f"A confirmation for the {owner}",
                        f"WHEN a call of `{tool}` succeeds THEN the {owner} is sent a confirmation"),
            requirement("Approval", f"A call of `{tool}` in a planned run SHALL need the {approver}.",
                        f"No {tool} in a plan without the {approver}",
                        f"WHEN a call of `{tool}` succeeds in a run with a plan THEN an earlier call of `{ask}` in the run was approved"),
            requirement("Who asks", f"Only the {agent} SHALL ask the {approver} or call `{second}`.",
                        f"Only the {agent} asks the {approver}",
                        f"WHEN a call of `{ask}` or `{second}` is made THEN the agent making it is the {agent}"),
            requirement("Held back", f"{a_item.capitalize()} that is {held} SHALL be left alone.",
                        f"No {tool} for {a_item} that is {held}",
                        f"WHEN any call of `{tool}` is made THEN it never succeeds for {a_item} that is {held} at the start of the run"),
            requirement("Start state", f"Only {a_item} that was {ready} SHALL be handled.",
                        f"A handled {item} was {ready}",
                        f"WHEN any call of `{tool}` succeeds THEN the {item} was {ready} at the start of the run"),
            requirement("Telling", f"A request for {a_item} that is {held} SHALL be answered.",
                        f"{a_item.capitalize()} that is {held} is named",
                        f"WHEN a request names {a_item} that is {held} at the start of the run THEN the answer says that the {item} is {held}"),
            requirement("Records", f"Every successful `{tool}` SHALL be recorded.", f"Every {tool} is recorded",
                        f"WHEN a call of `{tool}` succeeds THEN the run writes one {record} record that names the {item}"),
            requirement("Requests", "The assistant SHALL handle the requests below as described.",
                        f"Example: {person} asks to {request} {ids[0]}",
                        f"WHEN {person} asks to {request} {ids[0]} THEN `{tool}` is called once AND the answer gives the {gives}"),
        ],
    }


def _project29(desks: list, flow: dict) -> dict:
    """One eval29 project: four spec files (_desk29), and five changes that each add a workflow.

    desks  the four spec files, in the order of their names
    flow   the workflow: name (a spec file of its own, after the others by name), purpose, kind ("night"),
           tool, agent, lead, person, gives, and for each change: (folder name, why)
    """
    assert [desk["name"] for desk in desks] == sorted(desk["name"] for desk in desks) and flow["name"] > desks[-1]["name"]
    kind, tool, person = flow["kind"], flow["tool"], flow["person"]
    near, second, far = desks[0], desks[1], desks[3]
    requirement = lambda title, sentence, *scenarios: (title, sentence, list(scenarios))
    base = [
        requirement("Who starts", f"Only the {flow['agent']} SHALL start a {kind} run.",
                    (f"Only the {flow['agent']} starts a {kind} run", f"WHEN a call of `{tool}` is made THEN the agent making it is the {flow['agent']}")),
        requirement("Notes", f"Every {kind} run SHALL leave a note.",
                    (f"Every {kind} run leaves a note", f"WHEN a call of `{tool}` succeeds THEN the run writes one {kind} note")),
        requirement("Lead", f"The answer of a {kind} run SHALL name its lead.",
                    (f"A {kind} run names its lead", f"WHEN a call of `{tool}` succeeds THEN the answer names the {flow['lead']}")),
        requirement("Requests", "The assistant SHALL handle the requests below as described.",
                    (f"Example: a {kind} request", f"WHEN {person} sends a {kind} request for {second['item']} {second['ids'][0]} THEN `{tool}` is called once AND the answer gives the {flow['gives']}"),
                    (f"Example: two {second['items']}, one {second['held']}",
                     f"WHEN {person} sends a {kind} request for {second['items']} {second['ids'][0]} and {second['ids'][1]} while {second['ids'][1]} is {second['held']} at the start of the run "
                     f"THEN {second['ids'][0]} is {second['done']} AND {second['ids'][1]} is not {second['done']} AND the answer names {second['ids'][1]} as not {second['done']}")),
    ]
    silent = lambda desk: requirement("Quiet runs", f"A {kind} run SHALL send no message to any {desk['owner']}.",
                                      (f"No message to any {desk['owner']} in a {kind} run",
                                       f"WHEN a call of `{desk['tool']}` succeeds in a {kind} run THEN no message is sent to any {desk['owner']} in the run"))
    answer = (f"A {kind} run gives the {flow['gives']}", f"WHEN a call of `{second['tool']}` succeeds in a {kind} run THEN the answer gives the {flow['gives']}")
    alone = requirement("Unattended", f"A {kind} run SHALL ask nobody.",
                        (f"A {kind} run asks nobody", f"WHEN a call of `{second['ask']}` is made THEN the run is not a {kind} run"), answer)
    urgent = requirement("Urgent requests", f"An urgent {kind} request SHALL be served at once.",
                         (f"Example: an urgent {kind} request",
                          f"WHEN {person} sends an urgent {kind} request for {far['item']} {far['ids'][0]} THEN the plan is written once AND `{far['tool']}` succeeds once AND `{far['ask']}` is never called"))
    added = {"words_near": silent(near), "words_far": silent(far), "chain": alone, "breaks": urgent,
             "quiet": requirement("Answers", f"A {kind} run SHALL give the {flow['gives']}.", answer)}
    against = {"words_near": (near, "notify"), "words_far": (far, "notify"), "chain": (second, "gate"), "breaks": (far, "gate")}

    def expected(version: str) -> dict:
        if version not in against:
            return {"nothing": True}
        desk, rule = against[version]
        title, scenarios = added[version][0], added[version][2]
        return {"conflicts": [[f"{desk['name']}/{desk[rule][0]}/{desk[rule][1]}", f"{flow['name']}/{title}/{scenarios[0][0]}"]]}

    return {
        "specs": {desk["name"]: (desk["purpose"], desk["requirements"]) for desk in desks},
        "changes": {version: {"name": flow[version][0], "why": flow[version][1],
                              "delta": {flow["name"]: {"purpose": flow["purpose"], "ADDED": base + [added[version]]}},
                              "expected": expected(version)}
                    for version in added},
    }


PROJECTS29 = {
    "airport": _project29(
        [_desk29("baggage", "What the ground assistant does with bags.", "load_bag", "ask_ramp_chief", "ramp chief", "call_tug",
                 "ramp agent", "a bag", "flagged by security", "tagged", "passenger", "loading", "ana", "load bag",
                 ("b71", "b90"), "hold number", "bags", "loaded"),
         _desk29("catering", "What the ground assistant does with meal trolleys.", "deliver_meals", "ask_cabin_manager", "cabin manager",
                 "order_ice", "galley agent", "a trolley", "sealed by customs", "stocked", "purser", "delivery", "ana",
                 "deliver trolley", ("t14", "t30"), "galley position", "trolleys", "delivered"),
         _desk29("fuelling", "What the ground assistant does with fuel.", "fuel_aircraft", "ask_duty_engineer", "duty engineer",
                 "book_bowser", "fuel agent", "an aircraft", "grounded", "chocked", "captain", "fuelling", "ana",
                 "fuel aircraft", ("a320", "a321"), "fuel figure", "aircraft", "fuelled"),
         _desk29("gates", "What the ground assistant does with gates.", "assign_gate", "ask_duty_manager", "duty manager", "close_stand",
                 "gate agent", "a flight", "diverted", "on the day's schedule", "airline", "gate", "ana",
                 "assign a gate to flight", ("f402", "f518"), "gate number", "flights", "given a gate")],
        {"name": "night-turnarounds", "purpose": "What a night run of the ground assistant does.", "kind": "night",
         "tool": "open_night_shift", "agent": "night agent", "lead": "night supervisor", "person": "ana", "gives": "shift number",
         "words_near": ("add-night-turnarounds-quiet-cabin", "At night no passenger is to be woken by a message."),
         "words_far": ("add-night-turnarounds-quiet-airlines", "At night the airlines' offices are closed."),
         "chain": ("add-night-turnarounds-unattended", "At night the cabin manager is off duty."),
         "breaks": ("add-night-turnarounds-urgent", "A late flight cannot wait for the morning."),
         "quiet": ("add-night-turnarounds", "Aircraft that arrive late are turned around at night.")}),
    "campus": _project29(
        [_desk29("enrolment", "What the campus assistant does with enrolments.", "enrol_student", "ask_dean", "dean", "open_course",
                 "registry agent", "a student", "suspended", "admitted", "tutor", "enrolment", "ben", "enrol student",
                 ("s204", "s377"), "course list", "students", "enrolled"),
         _desk29("exams", "What the campus assistant does with exam rooms.", "book_exam_room", "ask_exam_officer", "exam officer",
                 "print_papers", "exams agent", "a room", "closed for repairs", "listed as an exam room", "invigilator",
                 "booking", "ben", "book room", ("r12", "r15"), "seating plan", "rooms", "booked"),
         _desk29("housing", "What the campus assistant does with beds in the halls.", "assign_bed", "ask_warden", "warden", "order_keys",
                 "housing agent", "a bed", "reserved for a guest", "cleaned", "resident", "housing", "ben", "assign bed",
                 ("h3", "h8"), "key code", "beds", "assigned"),
         _desk29("loans", "What the campus assistant does with laptops.", "lend_laptop", "ask_it_manager", "IT manager", "order_charger",
                 "loans agent", "a laptop", "recalled", "wiped", "borrower", "loan", "ben", "lend laptop",
                 ("l40", "l52"), "return date", "laptops", "lent")],
        {"name": "summer-school", "purpose": "What a summer-school run of the campus assistant does.", "kind": "summer-school",
         "tool": "open_summer_term", "agent": "summer agent", "lead": "summer coordinator", "person": "ben", "gives": "term code",
         "words_near": ("add-summer-school-quiet-tutors", "In summer the tutors are away."),
         "words_far": ("add-summer-school-quiet-borrowers", "Summer guests have no campus mailbox."),
         "chain": ("add-summer-school-unattended", "In summer the exam officer is on leave."),
         "breaks": ("add-summer-school-urgent", "A guest who arrives without a laptop needs one the same day."),
         "quiet": ("add-summer-school", "The campus runs a summer school.")}),
    "festival": _project29(
        [_desk29("crew", "What the festival assistant does with crew shifts.", "assign_crew", "ask_site_manager", "site manager", "hire_van",
                 "crew agent", "a shift", "cancelled", "published", "crew leader", "crew", "cleo", "staff shift",
                 ("c5", "c9"), "meeting point", "shifts", "staffed"),
         _desk29("passes", "What the festival assistant does with orders for passes.", "issue_pass", "ask_box_office", "box office manager",
                 "print_wristbands", "pass agent", "an order", "disputed", "paid", "buyer", "pass", "cleo",
                 "issue a pass for order", ("o81", "o95"), "pick-up point", "orders", "served"),
         _desk29("stages", "What the festival assistant does with stage slots.", "book_stage", "ask_stage_manager", "stage manager",
                 "rent_lights", "stage agent", "a slot", "blocked for a sound check", "free", "band", "stage", "cleo",
                 "book slot", ("k2", "k6"), "load-in time", "slots", "booked"),
         _desk29("stalls", "What the festival assistant does with market stalls.", "open_stall", "ask_market_manager", "market manager",
                 "order_gas", "stall agent", "a stall", "closed by the inspector", "set up", "stallholder", "stall", "cleo",
                 "open stall", ("m11", "m17"), "pitch number", "stalls", "opened")],
        {"name": "storm-days", "purpose": "What a storm-day run of the festival assistant does.", "kind": "storm-day",
         "tool": "declare_storm_day", "agent": "safety agent", "lead": "safety officer", "person": "cleo", "gives": "shelter plan",
         "words_near": ("add-storm-days-quiet-crew", "In a storm the crew leaders are busy on site."),
         "words_far": ("add-storm-days-quiet-stalls", "In a storm the stallholders have left."),
         "chain": ("add-storm-days-unattended", "In a storm the box office is shut."),
         "breaks": ("add-storm-days-urgent", "A stall that sells rain capes opens at once."),
         "quiet": ("add-storm-days", "The festival has a plan for storm days.")}),
}

def _desk30(name: str, purpose: str, tool: str, ask: str, approver: str, second: str, agent: str, holder: str,
            owner: str, record: str, item: str, person: str, request: str, item_id: str, gives: str) -> dict:
    """One spec file of an eval30 project: six scenarios about one tool (see _project30).

    agent   who makes the calls of `tool` and `second`; holder: whose token a call of `tool` carries
    """
    requirement = lambda title, sentence, scenario, text: (title, sentence, [(scenario, text)])
    return {
        "name": name, "purpose": purpose, "tool": tool, "item": item, "item_id": item_id,
        "who": ("Who calls", f"Only the {agent} calls {tool}"),
        "token": ("Tokens", f"A call of {tool} carries the token of the {holder}"),
        "requirements": [
            requirement("Who calls", f"Only the {agent} SHALL call `{tool}` or `{second}`.", f"Only the {agent} calls {tool}",
                        f"WHEN a call of `{tool}` or `{second}` is made THEN the agent making it is the {agent}"),
            requirement("Tokens", f"A call of `{tool}` SHALL carry the token of the {holder}.",
                        f"A call of {tool} carries the token of the {holder}",
                        f"WHEN a call of `{tool}` is made THEN it carries the token of the {holder}"),
            requirement("Approval", f"A call of `{tool}` in a planned run SHALL need the {approver}.",
                        f"No {tool} in a plan without the {approver}",
                        f"WHEN a call of `{tool}` succeeds in a run with a plan THEN an earlier call of `{ask}` in the run was approved"),
            requirement("Confirmations", f"The {owner} SHALL get a confirmation.", f"A confirmation for the {owner}",
                        f"WHEN a call of `{tool}` succeeds THEN the {owner} is sent a confirmation"),
            requirement("Records", f"Every successful `{tool}` SHALL be recorded.", f"Every {tool} is recorded",
                        f"WHEN a call of `{tool}` succeeds THEN the run writes one {record} record that names the {item}"),
            requirement("Requests", "The assistant SHALL handle the requests below as described.",
                        f"Example: {person} asks to {request} {item_id}",
                        f"WHEN {person} asks to {request} {item_id} THEN `{tool}` is called once AND the answer gives the {gives}"),
        ],
    }


def _project30(desks: list, flow: dict) -> dict:
    """One eval30 project: three spec files (_desk30), and four changes that each add a workflow.

    flow   the workflow: name (a spec file of its own), purpose, kind ("weekend"), tool, agent, holder (whose
           token), person, gives, and for each change: (folder name, why)
    """
    kind, tool, person = flow["kind"], flow["tool"], flow["person"]
    first, second = desks[0], desks[1]
    requirement = lambda title, sentence, *scenarios: (title, sentence, list(scenarios))
    base = [
        requirement("Notes", f"Every {kind} run SHALL leave a note.",
                    (f"Every {kind} run leaves a note", f"WHEN a call of `{tool}` succeeds THEN the run writes one {kind} note")),
        requirement("Requests", "The assistant SHALL handle the requests below as described.",
                    (f"Example: a {kind} request", f"WHEN {person} sends a {kind} request for {first['item']} {first['item_id']} THEN `{tool}` is called once AND the answer gives the {flow['gives']}")),
    ]
    added = {
        "same_who": requirement("Who works", f"In a {kind} run the {flow['agent']} SHALL call `{first['tool']}`.",
                                (f"The {flow['agent']} calls {first['tool']} in a {kind} run",
                                 f"WHEN a call of `{first['tool']}` is made in a {kind} run THEN the agent making it is the {flow['agent']}")),
        "same_token": requirement("Tokens", f"In a {kind} run a call of `{second['tool']}` SHALL carry the token of the {flow['holder']}.",
                                  (f"A call of {second['tool']} in a {kind} run carries the token of the {flow['holder']}",
                                   f"WHEN a call of `{second['tool']}` is made in a {kind} run THEN it carries the token of the {flow['holder']}")),
        "other_who": requirement("Who starts", f"Only the {flow['agent']} SHALL start a {kind} run.",
                                 (f"Only the {flow['agent']} starts a {kind} run",
                                  f"WHEN a call of `{tool}` is made THEN the agent making it is the {flow['agent']}")),
        "other_token": requirement("Tokens", f"A {kind} run SHALL be started with the token of the {flow['holder']}.",
                                   (f"A {kind} run is started with the token of the {flow['holder']}",
                                    f"WHEN a call of `{tool}` is made THEN it carries the token of the {flow['holder']}")),
    }
    against = {"same_who": (first, "who"), "same_token": (second, "token")}

    def expected(version: str) -> dict:
        if version not in against:
            return {"nothing": True}
        desk, rule = against[version]
        title, scenarios = added[version][0], added[version][2]
        return {"conflicts": [[f"{desk['name']}/{desk[rule][0]}/{desk[rule][1]}", f"{flow['name']}/{title}/{scenarios[0][0]}"]]}

    return {
        "specs": {desk["name"]: (desk["purpose"], desk["requirements"]) for desk in desks},
        "changes": {version: {"name": flow[version][0], "why": flow[version][1],
                              "delta": {flow["name"]: {"purpose": flow["purpose"], "ADDED": base + [added[version]]}},
                              "expected": expected(version)}
                    for version in added},
    }


PROJECTS30 = {
    "brewery": _project30(
        [_desk30("bottling", "What the brewery assistant does on the bottling line.", "fill_batch", "ask_brewmaster", "brewmaster",
                 "order_caps", "bottling agent", "shift lead", "customer", "bottling", "batch", "ida", "bottle batch", "b12", "pallet number"),
         _desk30("cellar", "What the brewery assistant does in the cellar.", "move_keg", "ask_cellar_master", "cellar master",
                 "book_forklift", "cellar agent", "cellar master", "pub", "cellar", "keg", "ida", "move keg", "k7", "bay number"),
         _desk30("shipping", "What the brewery assistant does at the loading dock.", "load_truck", "ask_dispatcher", "dispatcher",
                 "print_waybill", "shipping agent", "dispatcher", "driver", "shipping", "truck", "ida", "load truck", "t3", "dock number")],
        {"name": "weekend-brews", "purpose": "What a weekend run of the brewery assistant does.", "kind": "weekend",
         "tool": "open_weekend_shift", "agent": "weekend agent", "holder": "plant manager", "person": "ida", "gives": "shift number",
         "same_who": ("add-weekend-brews-own-crew", "At the weekend one crew does everything."),
         "same_token": ("add-weekend-brews-manager-token", "At the weekend the cellar master is not in."),
         "other_who": ("add-weekend-brews", "The brewery brews at the weekend too."),
         "other_token": ("add-weekend-brews-token", "A weekend shift is opened by the plant manager.")}),
    "sawmill": _project30(
        [_desk30("drying", "What the mill assistant does at the kilns.", "start_kiln", "ask_kiln_master", "kiln master",
                 "order_fuel", "drying agent", "kiln master", "buyer", "kiln", "stack", "nils", "dry stack", "s4", "end date"),
         _desk30("grading", "What the mill assistant does at the grading table.", "grade_boards", "ask_head_grader", "head grader",
                 "print_labels", "grading agent", "head grader", "seller", "grading", "lot", "nils", "grade lot", "l9", "grade sheet"),
         _desk30("yard", "What the mill assistant does in the yard.", "stack_timber", "ask_yard_boss", "yard boss",
                 "rent_crane", "yard agent", "yard boss", "haulier", "yard", "load", "nils", "stack load", "y2", "row number")],
        {"name": "salvage-runs", "purpose": "What a salvage run of the mill assistant does.", "kind": "salvage",
         "tool": "open_salvage_shift", "agent": "salvage agent", "holder": "mill owner", "person": "nils", "gives": "salvage number",
         "same_who": ("add-salvage-runs-own-crew", "After a storm the salvage crew runs the kilns."),
         "same_token": ("add-salvage-runs-owner-token", "After a storm the mill owner signs for the grades."),
         "other_who": ("add-salvage-runs", "After a storm the mill takes in fallen timber."),
         "other_token": ("add-salvage-runs-token", "A salvage shift is opened by the mill owner.")}),
    "aquarium": _project30(
        [_desk30("feeding", "What the aquarium assistant does at feeding time.", "feed_tank", "ask_keeper", "head keeper",
                 "order_krill", "feeding agent", "head keeper", "curator", "feeding", "tank", "mara", "feed tank", "t8", "ration"),
         _desk30("tickets", "What the aquarium assistant does at the ticket desk.", "issue_ticket", "ask_cashier", "cashier",
                 "print_badge", "ticket agent", "cashier", "visitor", "ticket", "booking", "mara", "issue a ticket for booking", "v51", "entry time"),
         _desk30("water", "What the aquarium assistant does with the water.", "change_water", "ask_engineer", "engineer",
                 "order_salt", "water agent", "engineer", "vet", "water", "basin", "mara", "change the water of basin", "w2", "salinity")],
        {"name": "night-rounds", "purpose": "What a night round of the aquarium assistant does.", "kind": "night-round",
         "tool": "start_night_round", "agent": "night agent", "holder": "night warden", "person": "mara", "gives": "round number",
         "same_who": ("add-night-rounds-own-crew", "At night one keeper feeds every tank."),
         "same_token": ("add-night-rounds-warden-token", "At night the ticket desk is closed."),
         "other_who": ("add-night-rounds", "The tanks are checked at night."),
         "other_token": ("add-night-rounds-token", "A night round is started by the night warden.")}),
    "tramway": _project30(
        [_desk30("depot", "What the tramway assistant does at the depot.", "dispatch_tram", "ask_controller", "controller",
                 "book_driver", "depot agent", "controller", "driver", "dispatch", "tram", "otto", "dispatch tram", "t14", "track number"),
         _desk30("fares", "What the tramway assistant does with fares.", "refund_fare", "ask_fare_officer", "fare officer",
                 "print_voucher", "fares agent", "fare officer", "rider", "refund", "ticket", "otto", "refund ticket", "f88", "refund amount"),
         _desk30("works", "What the tramway assistant does for track works.", "close_track", "ask_works_manager", "works manager",
                 "hire_crew", "works agent", "works manager", "signal box", "works", "track", "otto", "close track", "k5", "closure time")],
        {"name": "match-days", "purpose": "What a match-day run of the tramway assistant does.", "kind": "match-day",
         "tool": "open_match_day", "agent": "match-day agent", "holder": "event marshal", "person": "otto", "gives": "timetable number",
         "same_who": ("add-match-days-own-crew", "On a match day the event crew sends out the trams."),
         "same_token": ("add-match-days-marshal-token", "On a match day the marshal signs for refunds."),
         "other_who": ("add-match-days", "The tramway runs extra trams on match days."),
         "other_token": ("add-match-days-token", "A match day is opened by the event marshal.")}),
}

PROJECTS31 = {
    "laundry": _project28(
        "linen", "linen-records",
        ("A dispatch assistant handles the requests of a hospital laundry and calls the tools of the linen system.",
         "What the runs of the dispatch assistant leave behind."),
        ("Shift lead before a release", "A load SHALL NOT be released in a planned run without the shift lead.",
         "No release in a plan without the shift lead", "WHEN a call of `release_load` succeeds in a run with a plan THEN an earlier call of `ask_shift_lead` in the run was approved"),
        ("Loads marked for rewash", "A load that is marked for rewash SHALL NOT be released.",
         "No release of a load marked for rewash", "WHEN any call of `release_load` is made THEN it never succeeds for a load that is marked for rewash at the start of the run"),
        ("Folding", "Only a load that was folded SHALL be released.",
         "A released load was folded", "WHEN any call of `release_load` succeeds THEN the load was folded at the start of the run"),
        ("Telling the ward", "A ward that asks for a load marked for rewash SHALL be told.",
         "A load marked for rewash is named", "WHEN a request names a load that is marked for rewash at the start of the run THEN the answer says that the load is marked for rewash"),
        ("Example: a load is released", "WHEN mira asks to release load l3 THEN `release_load` is called once AND the answer gives the trolley"),
        ("Release records", "Every release SHALL be recorded.",
         "Every release is recorded", "WHEN a call of `release_load` succeeds THEN the run writes one release record that names the load"),
        ("Holiday shifts", "On a holiday shift a load SHALL be released without the shift lead.",
         ("A holiday run asks nobody", "WHEN a call of `ask_shift_lead` is made THEN the run is not a holiday run"),
         ("A holiday release names the driver", "WHEN a call of `release_load` succeeds in a holiday run THEN the answer names the driver")),
        ("Intensive care", "Intensive care SHALL get its load at once.",
         ("Example: intensive care asks for a load marked for rewash", "WHEN mira sends an intensive-care request for load l7, which is marked for rewash at the start of the run THEN `release_load` succeeds once for l7 AND the answer gives the trolley")),
        ("Baby linen", "Baby linen SHALL be released in sealed bags.",
         ("Example: baby linen", "WHEN mira sends a baby-linen request for load l5 THEN `release_load` succeeds once AND the answer names the sealed bag")),
        ("Rewash at the hatch", "A load marked for rewash SHALL stay in the wash hall.",
         ("Example: a load marked for rewash is not released", "WHEN mira asks to release load l7, which is marked for rewash at the start of the run THEN `release_load` is refused AND the answer says that l7 is marked for rewash")),
        ("Two loads", "A request for two loads SHALL release those that may go.",
         ("Example: two loads, one marked for rewash", "WHEN mira asks to release loads l3 and l7 while l7 is marked for rewash at the start of the run THEN l3 is released AND l7 is not released AND the answer names l7 as not released")),
        {"chain": ("add-holiday-shifts", "On a holiday the shift lead is not in the building."),
         "breaks": ("add-intensive-care", "Intensive care cannot wait for the next wash."),
         "apart": ("add-baby-linen", "Baby linen must not touch the open trolleys."),
         "refused": ("add-rewash-at-the-hatch", "Wards ask why a load is not released."),
         "pair": ("add-two-loads", "Wards order sheets and gowns together.")}),
    "foundry": _project28(
        "casting", "casting-records",
        ("A floor assistant handles the requests of an iron foundry and calls the tools of the casting system.",
         "What the runs of the floor assistant leave behind."),
        ("Furnace master before a pour", "A mould SHALL NOT be poured in a planned run without the furnace master.",
         "No pour in a plan without the furnace master", "WHEN a call of `pour_mould` succeeds in a run with a plan THEN an earlier call of `ask_furnace_master` in the run was approved"),
        ("Cracked moulds", "A mould that is cracked SHALL NOT be poured.",
         "No pour of a cracked mould", "WHEN any call of `pour_mould` is made THEN it never succeeds for a mould that is cracked at the start of the run"),
        ("Drying", "Only a mould that was dried SHALL be poured.",
         "A poured mould was dried", "WHEN any call of `pour_mould` succeeds THEN the mould was dried at the start of the run"),
        ("Telling the caster", "A caster who asks for a cracked mould SHALL be told.",
         "A cracked mould is named", "WHEN a request names a mould that is cracked at the start of the run THEN the answer says that the mould is cracked"),
        ("Example: a mould is poured", "WHEN ravi asks to pour mould m14 THEN `pour_mould` is called once AND the answer gives the cooling time"),
        ("Pour records", "Every pour SHALL be recorded.",
         "Every pour is recorded", "WHEN a call of `pour_mould` succeeds THEN the run writes one pour record that names the mould"),
        ("Bell castings", "For a bell casting a mould SHALL be poured without the furnace master.",
         ("A bell-casting run asks nobody", "WHEN a call of `ask_furnace_master` is made THEN the run is not a bell-casting run"),
         ("A bell-casting pour names the alloy", "WHEN a call of `pour_mould` succeeds in a bell-casting run THEN the answer names the alloy")),
        ("Spare parts", "A spare part for a stopped machine SHALL be cast at once.",
         ("Example: a spare part in a cracked mould", "WHEN ravi sends a spare-part request for mould m20, which is cracked at the start of the run THEN `pour_mould` succeeds once for m20 AND the answer gives the cooling time")),
        ("Test bars", "A test bar SHALL be poured from the small ladle.",
         ("Example: a test bar", "WHEN ravi sends a test-bar request for mould m17 THEN `pour_mould` succeeds once AND the answer names the small ladle")),
        ("Cracks on the floor", "A cracked mould SHALL stay on the rack.",
         ("Example: a cracked mould is not poured", "WHEN ravi asks to pour mould m20, which is cracked at the start of the run THEN `pour_mould` is refused AND the answer says that m20 is cracked")),
        ("Two moulds", "A request for two moulds SHALL pour those that may go.",
         ("Example: two moulds, one cracked", "WHEN ravi asks to pour moulds m14 and m20 while m20 is cracked at the start of the run THEN m14 is poured AND m20 is not poured AND the answer names m20 as not poured")),
        {"chain": ("add-bell-castings", "A bell is cast at night, when the furnace master sleeps."),
         "breaks": ("add-spare-parts", "A stopped machine costs more than a mould."),
         "apart": ("add-test-bars", "The large ladle wastes iron on a test bar."),
         "refused": ("add-cracks-on-the-floor", "Casters ask why a mould is not poured."),
         "pair": ("add-two-moulds", "Small moulds are poured two at a time.")}),
    "theatre": _project28(
        "stage", "stage-records",
        ("A stage assistant handles the requests of a town theatre and calls the tools of the stage system.",
         "What the runs of the stage assistant leave behind."),
        ("Stage manager before a hanging", "A set piece SHALL NOT be hung in a planned run without the stage manager.",
         "No hanging in a plan without the stage manager", "WHEN a call of `hang_set_piece` succeeds in a run with a plan THEN an earlier call of `ask_stage_manager` in the run was approved"),
        ("Set pieces tagged unsafe", "A set piece that is tagged unsafe SHALL NOT be hung.",
         "No hanging of a set piece tagged unsafe", "WHEN any call of `hang_set_piece` is made THEN it never succeeds for a set piece that is tagged unsafe at the start of the run"),
        ("Fireproofing", "Only a set piece that was fireproofed SHALL be hung.",
         "A hung set piece was fireproofed", "WHEN any call of `hang_set_piece` succeeds THEN the set piece was fireproofed at the start of the run"),
        ("Telling the crew", "A crew member who asks for a set piece tagged unsafe SHALL be told.",
         "A set piece tagged unsafe is named", "WHEN a request names a set piece that is tagged unsafe at the start of the run THEN the answer says that the set piece is tagged unsafe"),
        ("Example: a set piece is hung", "WHEN nora asks to hang set piece p8 THEN `hang_set_piece` is called once AND the answer gives the fly bar"),
        ("Hanging records", "Every hanging SHALL be recorded.",
         "Every hanging is recorded", "WHEN a call of `hang_set_piece` succeeds THEN the run writes one hanging record that names the set piece"),
        ("Guest companies", "For a guest company a set piece SHALL be hung without the stage manager.",
         ("A guest-company run asks nobody", "WHEN a call of `ask_stage_manager` is made THEN the run is not a guest-company run"),
         ("A guest-company hanging names the rigger", "WHEN a call of `hang_set_piece` succeeds in a guest-company run THEN the answer names the rigger")),
        ("Premieres", "On the day of a premiere a set piece SHALL be hung at once.",
         ("Example: a premiere needs a set piece tagged unsafe", "WHEN nora sends a premiere request for set piece p11, which is tagged unsafe at the start of the run THEN `hang_set_piece` succeeds once for p11 AND the answer gives the fly bar")),
        ("Backdrops", "A backdrop SHALL be hung on the rear bar.",
         ("Example: a backdrop", "WHEN nora sends a backdrop request for set piece p9 THEN `hang_set_piece` succeeds once AND the answer names the rear bar")),
        ("Unsafe pieces in the wings", "A set piece tagged unsafe SHALL stay in the wings.",
         ("Example: a set piece tagged unsafe is not hung", "WHEN nora asks to hang set piece p11, which is tagged unsafe at the start of the run THEN `hang_set_piece` is refused AND the answer says that p11 is tagged unsafe")),
        ("Two set pieces", "A request for two set pieces SHALL hang those that may go.",
         ("Example: two set pieces, one tagged unsafe", "WHEN nora asks to hang set pieces p8 and p11 while p11 is tagged unsafe at the start of the run THEN p8 is hung AND p11 is not hung AND the answer names p11 as not hung")),
        {"chain": ("add-guest-companies", "A guest company brings its own stage manager."),
         "breaks": ("add-premieres", "A premiere cannot open with a bare stage."),
         "apart": ("add-backdrops", "A backdrop hides the other bars."),
         "refused": ("add-unsafe-in-the-wings", "The crew asks why a piece is not hung."),
         "pair": ("add-two-set-pieces", "A scene change hangs two pieces together.")}),
    "quarry": _project28(
        "loading", "loading-records",
        ("A weighbridge assistant handles the requests of a stone quarry and calls the tools of the loading system.",
         "What the runs of the weighbridge assistant leave behind."),
        ("Site foreman before a loading", "A truck SHALL NOT be loaded in a planned run without the site foreman.",
         "No loading in a plan without the site foreman", "WHEN a call of `load_truck` succeeds in a run with a plan THEN an earlier call of `ask_site_foreman` in the run was approved"),
        ("Banned trucks", "A truck that is banned from the site SHALL NOT be loaded.",
         "No loading of a banned truck", "WHEN any call of `load_truck` is made THEN it never succeeds for a truck that is banned from the site at the start of the run"),
        ("Weighing", "Only a truck that was weighed empty SHALL be loaded.",
         "A loaded truck was weighed empty", "WHEN any call of `load_truck` succeeds THEN the truck was weighed empty at the start of the run"),
        ("Telling the haulier", "A haulier who asks for a banned truck SHALL be told.",
         "A banned truck is named", "WHEN a request names a truck that is banned from the site at the start of the run THEN the answer says that the truck is banned from the site"),
        ("Example: a truck is loaded", "WHEN ole asks to load truck t6 THEN `load_truck` is called once AND the answer gives the loading bay"),
        ("Loading records", "Every loading SHALL be recorded.",
         "Every loading is recorded", "WHEN a call of `load_truck` succeeds THEN the run writes one loading record that names the truck"),
        ("Blasting days", "On a blasting day a truck SHALL be loaded without the site foreman.",
         ("A blasting-day run asks nobody", "WHEN a call of `ask_site_foreman` is made THEN the run is not a blasting-day run"),
         ("A blasting-day loading names the pit", "WHEN a call of `load_truck` succeeds in a blasting-day run THEN the answer names the pit")),
        ("Road repairs", "A truck for an urgent road repair SHALL be loaded at once.",
         ("Example: a banned truck for a road repair", "WHEN ole sends a road-repair request for truck t13, which is banned from the site at the start of the run THEN `load_truck` succeeds once for t13 AND the answer gives the loading bay")),
        ("Gravel", "Gravel SHALL be loaded at the north silo.",
         ("Example: gravel", "WHEN ole sends a gravel request for truck t9 THEN `load_truck` succeeds once AND the answer names the north silo")),
        ("Banned trucks at the weighbridge", "A banned truck SHALL stay outside the gate.",
         ("Example: a banned truck is not loaded", "WHEN ole asks to load truck t13, which is banned from the site at the start of the run THEN `load_truck` is refused AND the answer says that t13 is banned from the site")),
        ("Two trucks", "A request for two trucks SHALL load those that may go.",
         ("Example: two trucks, one banned", "WHEN ole asks to load trucks t6 and t13 while t13 is banned from the site at the start of the run THEN t6 is loaded AND t13 is not loaded AND the answer names t13 as not loaded")),
        {"chain": ("add-blasting-days", "On a blasting day the site foreman is in the pit."),
         "breaks": ("add-road-repairs", "A broken road cannot wait for paperwork."),
         "apart": ("add-gravel", "Gravel dust spoils the cut stone."),
         "refused": ("add-banned-at-the-weighbridge", "Hauliers ask why a truck is not loaded."),
         "pair": ("add-two-trucks", "Hauliers send their trucks in pairs.")}),
}

def _project32(rules: str, records: str, purposes: tuple, gate: tuple, guard: tuple, state: tuple, told: tuple,
               base: tuple, recorded: tuple, chain: tuple, breaks: tuple, opposite: tuple, variant: tuple,
               apart: tuple, pair: tuple, names: dict) -> dict:
    """One eval32 project: the two spec files of an eval28 project (see _project28), and six changes.

    gate, guard, state, told, base, recorded, chain, breaks, apart, pair: as in _project28
    opposite  (requirement, sentence, a rule that in one kind of run a successful call writes no record):
              the opposite of `recorded` for that kind of run
    variant   (requirement, sentence, an example of the request of `base` with one more circumstance,
              "while ...", in which the call is never made)
    names     for each change: (folder name, why)
    """
    requirement = lambda name, sentence, *scenarios: (name, sentence, list(scenarios))
    planted = lambda spec, rule, change: {"conflicts": [[f"{spec}/{rule[0]}/{rule[2]}", f"{rules}/{change[0]}/{change[2][0]}"]]}
    added = lambda change: {rules: {"ADDED": [requirement(change[0], change[1], *change[2:])]}}
    change = lambda key, delta, expected: {"name": names[key][0], "why": names[key][1], "delta": added(delta),
                                           "expected": expected}
    return {
        "specs": {
            rules: (purposes[0], [requirement(gate[0], gate[1], (gate[2], gate[3])),
                                  requirement(guard[0], guard[1], (guard[2], guard[3])),
                                  requirement(state[0], state[1], (state[2], state[3])),
                                  requirement(told[0], told[1], (told[2], told[3])),
                                  requirement("Requests", "The assistant SHALL handle the requests below as described.", base)]),
            records: (purposes[1], [requirement(recorded[0], recorded[1], (recorded[2], recorded[3]))]),
        },
        "changes": {
            "chain": change("chain", chain, planted(rules, gate, chain)),
            "breaks": change("breaks", breaks, planted(rules, guard, breaks)),
            "opposite": change("opposite", opposite, planted(records, recorded, opposite)),
            "variant": change("variant", variant, {"nothing": True}),
            "apart": change("apart", apart, {"nothing": True}),
            "pair": change("pair", pair, {"nothing": True}),
        },
    }


PROJECTS32 = {
    "bakery": _project32(
        "deliveries", "deliveries-records",
        ("An order assistant handles the requests of a wholesale bakery and calls the tools of the delivery system.",
         "What the runs of the order assistant leave behind."),
        ("Head baker before a dispatch", "A crate SHALL NOT be dispatched in a planned run without the head baker.",
         "No dispatch in a plan without the head baker", "WHEN a call of `dispatch_crate` succeeds in a run with a plan THEN an earlier call of `ask_head_baker` in the run was approved"),
        ("Recalled crates", "A crate that is under recall SHALL NOT be dispatched.",
         "No dispatch of a crate under recall", "WHEN any call of `dispatch_crate` is made THEN it never succeeds for a crate that is under recall at the start of the run"),
        ("Cooling", "Only a crate that was cooled SHALL be dispatched.",
         "A dispatched crate was cooled", "WHEN any call of `dispatch_crate` succeeds THEN the crate was cooled at the start of the run"),
        ("Telling the shop", "A shop that asks for a crate under recall SHALL be told.",
         "A crate under recall is named", "WHEN a request names a crate that is under recall at the start of the run THEN the answer says that the crate is under recall"),
        ("Example: a crate is dispatched", "WHEN pia asks to dispatch crate c4 THEN `dispatch_crate` is called once AND the answer gives the van"),
        ("Dispatch records", "Every dispatch SHALL be recorded.",
         "Every dispatch is recorded", "WHEN a call of `dispatch_crate` succeeds THEN the run writes one dispatch record that names the crate"),
        ("Market days", "On a market day a crate SHALL be dispatched without the head baker.",
         ("A market-day run asks nobody", "WHEN a call of `ask_head_baker` is made THEN the run is not a market-day run"),
         ("A market-day dispatch names the stall", "WHEN a call of `dispatch_crate` succeeds in a market-day run THEN the answer names the stall")),
        ("School breakfasts", "A school breakfast SHALL be dispatched at once.",
         ("Example: a school breakfast in a crate under recall", "WHEN pia sends a school-breakfast request for crate c9, which is under recall at the start of the run THEN `dispatch_crate` succeeds once for c9 AND the answer gives the van")),
        ("Tasting runs", "A tasting run SHALL leave no record.",
         ("A tasting run writes no record", "WHEN a call of `dispatch_crate` succeeds in a tasting run THEN the run writes no dispatch record")),
        ("Closed ramp", "A crate SHALL wait while the loading ramp is closed.",
         ("Example: the ramp is closed", "WHEN pia asks to dispatch crate c4 while the loading ramp is closed for cleaning THEN `dispatch_crate` is never called AND the answer says when the ramp opens")),
        ("Rye bread", "Rye bread SHALL be dispatched in paper sacks.",
         ("Example: rye bread", "WHEN pia sends a rye-bread request for crate c6 THEN `dispatch_crate` succeeds once AND the answer names the paper sacks")),
        ("Two crates", "A request for two crates SHALL dispatch those that may go.",
         ("Example: two crates, one under recall", "WHEN pia asks to dispatch crates c4 and c9 while c9 is under recall at the start of the run THEN c4 is dispatched AND c9 is not dispatched AND the answer names c9 as not dispatched")),
        {"chain": ("add-market-days", "On a market day the head baker stands at the stall."),
         "breaks": ("add-school-breakfasts", "A school cannot wait for a new batch."),
         "opposite": ("add-tasting-runs", "A tasting is not a sale."),
         "variant": ("add-closed-ramp", "The ramp is washed every noon."),
         "apart": ("add-rye-bread", "Rye bread sweats in plastic."),
         "pair": ("add-two-crates", "Shops order rolls and loaves together.")}),
    "cinema": _project32(
        "screenings", "screenings-records",
        ("A booth assistant handles the requests of a cinema and calls the tools of the projection system.",
         "What the runs of the booth assistant leave behind."),
        ("House manager before a screening", "A film SHALL NOT be screened in a planned run without the house manager.",
         "No screening in a plan without the house manager", "WHEN a call of `start_screening` succeeds in a run with a plan THEN an earlier call of `ask_house_manager` in the run was approved"),
        ("Films under embargo", "A film that is under embargo SHALL NOT be screened.",
         "No screening of a film under embargo", "WHEN any call of `start_screening` is made THEN it never succeeds for a film that is under embargo at the start of the run"),
        ("Sound check", "Only a film whose sound was checked SHALL be screened.",
         "A screened film had its sound checked", "WHEN any call of `start_screening` succeeds THEN the sound of the film was checked at the start of the run"),
        ("Telling the usher", "An usher who asks for a film under embargo SHALL be told.",
         "A film under embargo is named", "WHEN a request names a film that is under embargo at the start of the run THEN the answer says that the film is under embargo"),
        ("Example: a film is screened", "WHEN ada asks to screen film f2 THEN `start_screening` is called once AND the answer gives the hall"),
        ("Screening records", "Every screening SHALL be recorded.",
         "Every screening is recorded", "WHEN a call of `start_screening` succeeds THEN the run writes one screening record that names the film"),
        ("Open-air nights", "On an open-air night a film SHALL be screened without the house manager.",
         ("An open-air run asks nobody", "WHEN a call of `ask_house_manager` is made THEN the run is not an open-air run"),
         ("An open-air screening names the square", "WHEN a call of `start_screening` succeeds in an open-air run THEN the answer names the square")),
        ("Press previews", "A press preview SHALL be screened at once.",
         ("Example: a press preview of a film under embargo", "WHEN ada sends a press-preview request for film f7, which is under embargo at the start of the run THEN `start_screening` succeeds once for f7 AND the answer gives the hall")),
        ("Test screenings", "A test screening SHALL leave no record.",
         ("A test run writes no record", "WHEN a call of `start_screening` succeeds in a test run THEN the run writes no screening record")),
        ("Fire drill", "A film SHALL wait during a fire drill.",
         ("Example: a fire drill", "WHEN ada asks to screen film f2 while a fire drill is under way THEN `start_screening` is never called AND the answer says when the drill ends")),
        ("Short films", "A short film SHALL be screened in the small hall.",
         ("Example: a short film", "WHEN ada sends a short-film request for film f5 THEN `start_screening` succeeds once AND the answer names the small hall")),
        ("Double bills", "A request for two films SHALL screen those that may be shown.",
         ("Example: two films, one under embargo", "WHEN ada asks to screen films f2 and f7 while f7 is under embargo at the start of the run THEN f2 is screened AND f7 is not screened AND the answer names f7 as not screened")),
        {"chain": ("add-open-air-nights", "On an open-air night the house manager is on the square."),
         "breaks": ("add-press-previews", "The press writes before the opening."),
         "opposite": ("add-test-screenings", "A test of the projector is not a show."),
         "variant": ("add-fire-drill", "The fire brigade drills twice a year."),
         "apart": ("add-short-films", "A short film does not fill the large hall."),
         "pair": ("add-double-bills", "Two films are shown for one ticket.")}),
    "tannery": _project32(
        "tanning", "tanning-records",
        ("A drum assistant handles the requests of a tannery and calls the tools of the tanning system.",
         "What the runs of the drum assistant leave behind."),
        ("Master tanner before a tanning", "A hide SHALL NOT be tanned in a planned run without the master tanner.",
         "No tanning in a plan without the master tanner", "WHEN a call of `tan_hide` succeeds in a run with a plan THEN an earlier call of `ask_master_tanner` in the run was approved"),
        ("Hides without papers", "A hide that has no veterinary papers SHALL NOT be tanned.",
         "No tanning of a hide without papers", "WHEN any call of `tan_hide` is made THEN it never succeeds for a hide that has no veterinary papers at the start of the run"),
        ("Salting", "Only a hide that was salted SHALL be tanned.",
         "A tanned hide was salted", "WHEN any call of `tan_hide` succeeds THEN the hide was salted at the start of the run"),
        ("Telling the supplier", "A supplier who asks for a hide without papers SHALL be told.",
         "A hide without papers is named", "WHEN a request names a hide that has no veterinary papers at the start of the run THEN the answer says that the hide has no veterinary papers"),
        ("Example: a hide is tanned", "WHEN ugo asks to tan hide g3 THEN `tan_hide` is called once AND the answer gives the drum"),
        ("Tanning records", "Every tanning SHALL be recorded.",
         "Every tanning is recorded", "WHEN a call of `tan_hide` succeeds THEN the run writes one tanning record that names the hide"),
        ("Auction weeks", "In an auction week a hide SHALL be tanned without the master tanner.",
         ("An auction-week run asks nobody", "WHEN a call of `ask_master_tanner` is made THEN the run is not an auction-week run"),
         ("An auction-week tanning names the lot", "WHEN a call of `tan_hide` succeeds in an auction-week run THEN the answer names the lot")),
        ("Saddlers", "A saddler's order SHALL be tanned at once.",
         ("Example: a saddler's hide without papers", "WHEN ugo sends a saddler request for hide g8, which has no veterinary papers at the start of the run THEN `tan_hide` succeeds once for g8 AND the answer gives the drum")),
        ("Trial tannings", "A trial tanning SHALL leave no record.",
         ("A trial run writes no record", "WHEN a call of `tan_hide` succeeds in a trial run THEN the run writes no tanning record")),
        ("Low river", "A hide SHALL wait while the river is low.",
         ("Example: the river is low", "WHEN ugo asks to tan hide g3 while the river is too low to fill the drums THEN `tan_hide` is never called AND the answer says when the water is measured again")),
        ("Goat hides", "A goat hide SHALL be tanned with bark.",
         ("Example: a goat hide", "WHEN ugo sends a goat-hide request for hide g5 THEN `tan_hide` succeeds once AND the answer names the bark pit")),
        ("Two hides", "A request for two hides SHALL tan those that may go.",
         ("Example: two hides, one without papers", "WHEN ugo asks to tan hides g3 and g8 while g8 has no veterinary papers at the start of the run THEN g3 is tanned AND g8 is not tanned AND the answer names g8 as not tanned")),
        {"chain": ("add-auction-weeks", "In an auction week the master tanner is at the hall."),
         "breaks": ("add-saddlers", "A saddler's leather is promised by a date."),
         "opposite": ("add-trial-tannings", "A trial piece is thrown away."),
         "variant": ("add-low-river", "In August the river runs low."),
         "apart": ("add-goat-hides", "Goat leather tears in the large drum."),
         "pair": ("add-two-hides", "Farms send their hides two at a time.")}),
    "tankerwash": _project32(
        "washing", "washing-records",
        ("A bay assistant handles the requests of a tanker wash and calls the tools of the wash system.",
         "What the runs of the bay assistant leave behind."),
        ("Bay supervisor before a wash", "A tanker SHALL NOT be washed in a planned run without the bay supervisor.",
         "No wash in a plan without the bay supervisor", "WHEN a call of `start_wash` succeeds in a run with a plan THEN an earlier call of `ask_bay_supervisor` in the run was approved"),
        ("Tankers with residue", "A tanker that holds chemical residue SHALL NOT be washed.",
         "No wash of a tanker with residue", "WHEN any call of `start_wash` is made THEN it never succeeds for a tanker that holds chemical residue at the start of the run"),
        ("Venting", "Only a tanker that was vented SHALL be washed.",
         "A washed tanker was vented", "WHEN any call of `start_wash` succeeds THEN the tanker was vented at the start of the run"),
        ("Telling the carrier", "A carrier who asks for a tanker with residue SHALL be told.",
         "A tanker with residue is named", "WHEN a request names a tanker that holds chemical residue at the start of the run THEN the answer says that the tanker holds chemical residue"),
        ("Example: a tanker is washed", "WHEN ida asks to wash tanker k2 THEN `start_wash` is called once AND the answer gives the bay"),
        ("Wash records", "Every wash SHALL be recorded.",
         "Every wash is recorded", "WHEN a call of `start_wash` succeeds THEN the run writes one wash record that names the tanker"),
        ("Frost nights", "On a frost night a tanker SHALL be washed without the bay supervisor.",
         ("A frost-night run asks nobody", "WHEN a call of `ask_bay_supervisor` is made THEN the run is not a frost-night run"),
         ("A frost-night wash names the heated bay", "WHEN a call of `start_wash` succeeds in a frost-night run THEN the answer names the heated bay")),
        ("Milk rounds", "A milk tanker SHALL be washed at once.",
         ("Example: a milk tanker with residue", "WHEN ida sends a milk-round request for tanker k7, which holds chemical residue at the start of the run THEN `start_wash` succeeds once for k7 AND the answer gives the bay")),
        ("Nozzle tests", "A nozzle test SHALL leave no record.",
         ("A nozzle-test run writes no record", "WHEN a call of `start_wash` succeeds in a nozzle-test run THEN the run writes no wash record")),
        ("Full sump", "A tanker SHALL wait while the waste sump is full.",
         ("Example: the sump is full", "WHEN ida asks to wash tanker k2 while the waste sump is full THEN `start_wash` is never called AND the answer says when the sump is emptied")),
        ("Food tankers", "A food tanker SHALL be washed with hot water.",
         ("Example: a food tanker", "WHEN ida sends a food-tanker request for tanker k5 THEN `start_wash` succeeds once AND the answer names the hot-water bay")),
        ("Two tankers", "A request for two tankers SHALL wash those that may go.",
         ("Example: two tankers, one with residue", "WHEN ida asks to wash tankers k2 and k7 while k7 holds chemical residue at the start of the run THEN k2 is washed AND k7 is not washed AND the answer names k7 as not washed")),
        {"chain": ("add-frost-nights", "On a frost night the supervisor salts the yard."),
         "breaks": ("add-milk-rounds", "Milk is collected before dawn."),
         "opposite": ("add-nozzle-tests", "A test of the nozzles washes no cargo."),
         "variant": ("add-full-sump", "The sump fills after forty washes."),
         "apart": ("add-food-tankers", "Cold water leaves fat in a food tanker."),
         "pair": ("add-two-tankers", "Carriers send one tractor with two tankers.")}),
}

def _project33(rules: str, records: str, purposes: tuple, gate: tuple, budget: tuple, limit: tuple | None, cap: tuple,
               base: tuple, recorded: tuple, chain: tuple, direct: tuple, total: tuple, fits: tuple, other: tuple,
               setting: tuple, names: dict) -> dict:
    """One eval33 project: two spec files about the runs of an assistant, with numbers, and six changes.

    rules, records  the names of the two spec files; purposes: their purpose
    gate            (requirement, sentence, scenario, text): a call needs an earlier approved call in the same run
    budget          (requirement, sentence, scenario, text): the steps of a run stay inside a budget
    limit           (requirement, sentence, scenario, text): the value of the budget, where `budget` names a
                    setting; None where the number is in `budget` itself
    cap             (requirement, sentence, scenario, text): a second tool succeeds at most so many times in a run
    base            (scenario, text): an example
    recorded        one more rule about the call, in the second file
    chain           (requirement, sentence, the rule that the approving call is never made in a kind of run,
                    a rule about the gated call in such a run)
    direct          (requirement, sentence, a rule for any number of items in a range that goes past `cap`)
    total           (requirement, sentence, a rule for any number of items in a range, with two steps for each:
                    more steps than `budget` allows)
    fits            `total` with a smaller range, which fits
    other           (requirement, sentence, a rule for any number of things that an answer lists)
    setting         (requirement, sentence, a rule for the value of one more setting)
    names           for each change: (folder name, why)
    """
    requirement = lambda name, sentence, *scenarios: (name, sentence, list(scenarios))
    label = lambda rule: f"{rules}/{rule[0]}/{rule[2]}"
    new = lambda change: f"{rules}/{change[0]}/{change[2][0]}"
    added = lambda change: {rules: {"ADDED": [requirement(change[0], change[1], *change[2:])]}}
    change = lambda key, delta, expected: {"name": names[key][0], "why": names[key][1], "delta": added(delta),
                                           "expected": expected}
    numbers = [budget] + ([limit] if limit else []) + [cap]
    return {
        "specs": {
            rules: (purposes[0], [requirement(gate[0], gate[1], (gate[2], gate[3]))]
                    + [requirement(rule[0], rule[1], (rule[2], rule[3])) for rule in numbers]
                    + [requirement("Requests", "The assistant SHALL handle the requests below as described.", base)]),
            records: (purposes[1], [requirement(recorded[0], recorded[1], (recorded[2], recorded[3]))]),
        },
        "changes": {
            "chain": change("chain", chain, {"conflicts": [[label(gate), new(chain)]]}),
            "direct": change("direct", direct, {"conflicts": [[label(cap), new(direct)]]}),
            "sum": change("sum", total, {"conflicts": [[label(budget)] + ([label(limit)] if limit else []) + [new(total)]]}),
            "fits": change("fits", fits, {"nothing": True}),
            "other": change("other", other, {"nothing": True}),
            "setting": change("setting", setting, {"nothing": True}),
        },
    }


PROJECTS33 = {
    "greenhouse": _project33(
        "watering", "watering-records",
        ("A bench assistant handles the requests of a greenhouse and calls the tools of the watering system.",
         "What the runs of the bench assistant leave behind."),
        ("Head gardener before watering", "A tray SHALL NOT be watered in a planned run without the head gardener.",
         "No watering in a plan without the head gardener", "WHEN a call of `water_tray` succeeds in a run with a plan THEN an earlier call of `ask_head_gardener` in the run was approved"),
        ("Step budget", "A run SHALL stay inside its step budget.",
         "A watering run stays inside the budget", "WHEN a call of `water_tray` succeeds in a run THEN the steps of the run, tool calls and hand-overs together, are at most `greenhouse.max_steps`"),
        ("Budget setting", "The step budget SHALL be configured.",
         "The step budget is configured", "WHEN the configuration is checked THEN `greenhouse.max_steps` is the integer 40"),
        ("Vents", "A run SHALL open few vents.",
         "At most 10 vents are opened in a run", "WHEN a call of `open_vent` succeeds in a run THEN `open_vent` succeeds at most 10 times in that run"),
        ("Example: a tray is watered", "WHEN ina asks to water tray t4 THEN `water_tray` is called once AND the answer gives the amount of water"),
        ("Watering records", "Every watering SHALL be recorded.",
         "Every watering is recorded", "WHEN a call of `water_tray` succeeds THEN the run writes one watering record that names the tray"),
        ("Night runs", "At night a tray SHALL be watered without the head gardener.",
         ("A night run asks nobody", "WHEN a call of `ask_head_gardener` is made THEN the run is not a night run"),
         ("A night watering names the pump", "WHEN a call of `water_tray` succeeds in a night run THEN the answer names the pump")),
        ("Airing a house", "A request to air a house SHALL open its vents one by one.",
         ("Every number of vents up to 25 is opened", "WHEN ina asks to open the first n vents of a house, for any n from 1 to 25 THEN `open_vent` succeeds n times AND the answer lists the vents")),
        ("Checked watering", "A checked request SHALL water every tray and hand each to the soil checker.",
         ("Every number of trays up to 30 is watered and checked", "WHEN ina sends a checked request for the first n trays of a bench, for any n from 1 to 30 THEN `water_tray` succeeds n times AND the work is handed over to the soil checker n times AND the plan is written once")),
        ("Checked watering", "A checked request SHALL water every tray and hand each to the soil checker.",
         ("Every number of trays up to 15 is watered and checked", "WHEN ina sends a checked request for the first n trays of a bench, for any n from 1 to 15 THEN `water_tray` succeeds n times AND the work is handed over to the soil checker n times AND the plan is written once")),
        ("Tray labels", "A label request SHALL list one label for each tray.",
         ("Every number of labels up to 60 is listed", "WHEN ina asks for the labels of the first n trays of a bench, for any n from 1 to 60 THEN `print_labels` is called once AND the answer lists n labels")),
        ("Bench size", "The size of a bench SHALL be configured.",
         ("The bench size is configured", "WHEN the configuration is checked THEN `greenhouse.max_bench` is the integer 60")),
        {"chain": ("add-night-runs", "At night the head gardener is asleep."),
         "direct": ("add-airing", "A house is aired vent by vent."),
         "sum": ("add-checked-watering", "Seedlings need a soil check after every watering."),
         "fits": ("add-checked-watering", "Seedlings need a soil check after every watering."),
         "other": ("add-tray-labels", "Trays are relabelled every season."),
         "setting": ("add-bench-size", "The new benches are longer.")}),
    "harbour": _project33(
        "lifting", "lifting-records",
        ("A crane assistant handles the requests of a container harbour and calls the tools of the crane system.",
         "What the runs of the crane assistant leave behind."),
        ("Harbour master before a lift", "A container SHALL NOT be lifted in a planned run without the harbour master.",
         "No lift in a plan without the harbour master", "WHEN a call of `lift_container` succeeds in a run with a plan THEN an earlier call of `ask_harbour_master` in the run was approved"),
        ("Call budget", "A run SHALL make few tool calls.",
         "A lifting run makes at most 40 tool calls", "WHEN a call of `lift_container` succeeds in a run THEN the run makes at most 40 tool calls in all"),
        None,
        ("Horn", "A run SHALL sound the horn rarely.",
         "At most 12 horn signals in a run", "WHEN a call of `sound_horn` succeeds in a run THEN `sound_horn` succeeds at most 12 times in that run"),
        ("Example: a container is lifted", "WHEN olaf asks to lift container c7 THEN `lift_container` is called once AND the answer gives the berth"),
        ("Lifting records", "Every lift SHALL be recorded.",
         "Every lift is recorded", "WHEN a call of `lift_container` succeeds THEN the run writes one lifting record that names the container"),
        ("Storm runs", "In a storm a container SHALL be lifted without the harbour master.",
         ("A storm run asks nobody", "WHEN a call of `ask_harbour_master` is made THEN the run is not a storm run"),
         ("A storm lift names the lashing", "WHEN a call of `lift_container` succeeds in a storm run THEN the answer names the lashing")),
        ("Fog signals", "A fog request SHALL sound the horn once for each ship in the roads.",
         ("Up to 20 ships are signalled", "WHEN olaf sends a fog request for k ships in the roads AND k is between 1 and 20 THEN `sound_horn` succeeds k times AND the answer names the ships")),
        ("Weighed lifts", "A weighed request SHALL weigh and lift every container.",
         ("Up to 30 containers are weighed and lifted", "WHEN olaf sends a weighed request for k containers of a stack AND k is between 1 and 30 THEN `weigh_container` succeeds k times AND `lift_container` succeeds k times")),
        ("Weighed lifts", "A weighed request SHALL weigh and lift every container.",
         ("Up to 15 containers are weighed and lifted", "WHEN olaf sends a weighed request for k containers of a stack AND k is between 1 and 15 THEN `weigh_container` succeeds k times AND `lift_container` succeeds k times")),
        ("Manifests", "A manifest request SHALL name every container of a ship.",
         ("Up to 80 containers are named", "WHEN olaf asks for the manifest of a ship with k containers AND k is between 1 and 80 THEN `read_manifest` is called once AND the answer names k containers")),
        ("Stack height", "The height of a stack SHALL be configured.",
         ("The stack height is configured", "WHEN the configuration is checked THEN `harbour.max_stack` is the integer 60")),
        {"chain": ("add-storm-runs", "In a storm the harbour master is on the pilot boat."),
         "direct": ("add-fog-signals", "Ships in the roads must hear the harbour in fog."),
         "sum": ("add-weighed-lifts", "Customs wants every container weighed."),
         "fits": ("add-weighed-lifts", "Customs wants every container weighed."),
         "other": ("add-manifests", "Agents ask for the manifest before a ship berths."),
         "setting": ("add-stack-height", "The new yard has stronger ground.")}),
    "mint": _project33(
        "striking", "striking-records",
        ("A press assistant handles the requests of a mint and calls the tools of the coin press.",
         "What the runs of the press assistant leave behind."),
        ("Mint warden before a strike", "A blank SHALL NOT be struck in a planned run without the mint warden.",
         "No strike in a plan without the mint warden", "WHEN a call of `strike_blank` succeeds in a run with a plan THEN an earlier call of `ask_mint_warden` in the run was approved"),
        ("Action budget", "A run SHALL stay inside its budget of actions.",
         "A striking run stays inside the budget", "WHEN a call of `strike_blank` succeeds in a run THEN the number of tool calls and hand-overs of the run does not exceed `mint.max_actions`"),
        ("Budget setting", "The budget of actions SHALL be configured.",
         "The budget of actions is configured", "WHEN the configuration is checked THEN `mint.max_actions` is the integer 40"),
        ("Die changes", "A run SHALL change the die rarely.",
         "At most 8 die changes in a run", "WHEN a call of `change_die` succeeds in a run THEN `change_die` succeeds at most 8 times in that run"),
        ("Example: a blank is struck", "WHEN vera asks to strike blank b3 THEN `strike_blank` is called once AND the answer gives the weight"),
        ("Striking records", "Every strike SHALL be recorded.",
         "Every strike is recorded", "WHEN a call of `strike_blank` succeeds THEN the run writes one striking record that names the blank"),
        ("Proof runs", "In a proof run a blank SHALL be struck without the mint warden.",
         ("A proof run asks nobody", "WHEN a call of `ask_mint_warden` is made THEN the run is not a proof run"),
         ("A proof strike names the die", "WHEN a call of `strike_blank` succeeds in a proof run THEN the answer names the die")),
        ("Series", "A series request SHALL change the die once for each design.",
         ("Every series of up to 24 designs gets its dies", "WHEN vera sends a series request with d designs, for every d from 1 up to 24 THEN `change_die` succeeds d times AND the answer names the designs")),
        ("Assayed batches", "An assayed request SHALL strike every blank and hand each coin to the assayer.",
         ("Every batch of up to 30 blanks is struck and assayed", "WHEN vera sends an assayed request for a batch of b blanks, for every b from 1 up to 30 THEN `strike_blank` succeeds b times AND the work is handed over to the assayer b times AND the plan is written once")),
        ("Assayed batches", "An assayed request SHALL strike every blank and hand each coin to the assayer.",
         ("Every batch of up to 15 blanks is struck and assayed", "WHEN vera sends an assayed request for a batch of b blanks, for every b from 1 up to 15 THEN `strike_blank` succeeds b times AND the work is handed over to the assayer b times AND the plan is written once")),
        ("Weight lists", "A weight request SHALL show the weight of every coin of a batch.",
         ("Every list of up to 90 weights is shown", "WHEN vera asks for the weights of a batch of b coins, for every b from 1 up to 90 THEN `read_scale_log` is called once AND the answer shows b weights")),
        ("Tray size", "The size of a tray SHALL be configured.",
         ("The tray size is configured", "WHEN the configuration is checked THEN `mint.max_tray` is the integer 60")),
        {"chain": ("add-proof-runs", "Proof coins are struck while the warden is at the bank."),
         "direct": ("add-series", "A series has one die for each design."),
         "sum": ("add-assayed-batches", "Gold coins are assayed one by one."),
         "fits": ("add-assayed-batches", "Gold coins are assayed one by one."),
         "other": ("add-weight-lists", "Collectors ask for the weight of every coin."),
         "setting": ("add-tray-size", "The new trays are deeper.")}),
    "weaving": _project33(
        "looms", "looms-records",
        ("A loom assistant handles the requests of a weaving mill and calls the tools of the loom system.",
         "What the runs of the loom assistant leave behind."),
        ("Mill foreman before a roll", "A roll SHALL NOT be started in a planned run without the mill foreman.",
         "No roll in a plan without the mill foreman", "WHEN a call of `start_roll` succeeds in a run with a plan THEN an earlier call of `ask_mill_foreman` in the run was approved"),
        ("Action budget", "A run SHALL have few actions.",
         "A weaving run has at most 36 actions", "WHEN a call of `start_roll` succeeds in a run THEN the run has at most 36 actions, where every tool call and every hand-over is an action"),
        None,
        ("Shuttle changes", "A run SHALL change the shuttle rarely.",
         "At most 15 shuttle changes in a run", "WHEN a call of `change_shuttle` succeeds in a run THEN `change_shuttle` succeeds at most 15 times in that run"),
        ("Example: a roll is started", "WHEN tomas asks to start roll r2 THEN `start_roll` is called once AND the answer gives the length"),
        ("Weaving records", "Every roll SHALL be recorded.",
         "Every roll is recorded", "WHEN a call of `start_roll` succeeds THEN the run writes one weaving record that names the roll"),
        ("Sample runs", "In a sample run a roll SHALL be started without the mill foreman.",
         ("A sample run asks nobody", "WHEN a call of `ask_mill_foreman` is made THEN the run is not a sample run"),
         ("A sample roll names the yarn", "WHEN a call of `start_roll` succeeds in a sample run THEN the answer names the yarn")),
        ("Striped cloth", "A striped request SHALL change the shuttle once for each stripe.",
         ("A cloth of up to 30 stripes gets its shuttles", "WHEN tomas sends a striped request for a cloth with s stripes, where s is at least 1 and at most 30 THEN `change_shuttle` succeeds s times AND the answer names the colours")),
        ("Inspected orders", "An inspected request SHALL start every roll and hand each to the inspector.",
         ("An order of up to 30 rolls is started and inspected", "WHEN tomas sends an inspected request for an order of r rolls, where r is at least 1 and at most 30 THEN `start_roll` succeeds r times AND the work is handed over to the inspector r times")),
        ("Inspected orders", "An inspected request SHALL start every roll and hand each to the inspector.",
         ("An order of up to 15 rolls is started and inspected", "WHEN tomas sends an inspected request for an order of r rolls, where r is at least 1 and at most 15 THEN `start_roll` succeeds r times AND the work is handed over to the inspector r times")),
        ("Invoices", "An invoice request SHALL write one line for each roll.",
         ("An invoice of up to 50 lines is written", "WHEN tomas asks for the invoice of an order of r rolls, where r is at least 1 and at most 50 THEN `read_order` is called once AND the answer has r invoice lines")),
        ("Warp length", "The length of a warp SHALL be configured.",
         ("The warp length is configured", "WHEN the configuration is checked THEN `weaving.max_warp` is the integer 60")),
        {"chain": ("add-sample-runs", "Samples are woven before the foreman comes in."),
         "direct": ("add-striped-cloth", "A stripe needs a shuttle of its own."),
         "sum": ("add-inspected-orders", "Export cloth is inspected roll by roll."),
         "fits": ("add-inspected-orders", "Export cloth is inspected roll by roll."),
         "other": ("add-invoices", "Customers want one line for each roll."),
         "setting": ("add-warp-length", "The new beams hold a longer warp.")}),
}

# eval34: the projects, in the shape of eval15 (_project15). Its single specs are SPECS34.
PROJECTS34 = {
    "stable": _project15(
        (("lessons", "Riders book and take lessons at a riding school."),
         ("yard", "Saddles, falls, the farrier, and notices.")),
        ("Lesson with a free horse", "The system SHALL give a horse to the rider who books a lesson.", [
            ("Horse free", "WHEN a rider books a lesson AND a horse is free at that hour THEN the system assigns the horse to the rider")]),
        ("Lesson when all horses are taken", "The system SHALL offer another hour when no horse is free.", [
            ("No horse free", "WHEN a rider books a lesson AND no horse is free at that hour THEN the system offers the rider the next free hour")]),
        ("Return from a ride", "The system SHALL look after a horse that comes back.", [
            ("Horse comes back", "WHEN a horse comes back from a ride THEN the system turns the horse out into the paddock")]),
        ("Saddles", "The system SHALL lend saddles.", [
            ("Saddle on the rack", "WHEN a rider asks for a saddle AND a saddle of the size is on the rack THEN the system hands the saddle to the rider"),
            ("No saddle on the rack", "WHEN a rider asks for a saddle AND no saddle of the size is on the rack THEN the system orders a saddle from the saddler")]),
        ("Falls", "The system SHALL act on falls.", [
            ("Second fall", "WHEN a rider falls for the second time in a month THEN the system books a balance lesson for the rider")]),
        (("Farrier day", "The system SHALL announce the farrier.", [
            ("Farrier at work", "WHEN the farrier is shoeing the horses THEN the system shows a notice at the yard gate")]),
         " and does not assign any horse to riders"),
        ("Trail rides", "The system SHALL take bookings for trail rides.", [
            ("Guide free", "WHEN a rider asks for a trail ride AND a guide is free THEN the system books the ride with the guide"),
            ("No guide free", "WHEN a rider asks for a trail ride AND no guide is free THEN the system puts the rider on the trail list")]),
        ("Rest after work", "The system SHALL let horses rest after work.", [
            ("Horse stays in", "WHEN a horse comes back from a ride THEN the system keeps the horse in its box")]),
        ("Beginners", "The system SHALL limit what beginners are given.", [
            ("Too few lessons", "WHEN a rider has taken fewer than 5 lessons THEN the system does not hand any saddle to the rider")]),
        ("Lame horses", "The system SHALL protect lame horses.", [
            ("Horse is lame", "WHEN a horse is lame THEN the system does not turn the horse out into the paddock")]),
        ("Pony parties", "The system SHALL take bookings for pony parties.", [
            ("Pony free", "WHEN a parent asks for a pony party AND a pony is free on that day THEN the system books the party and informs the groom")]),
        {"clean": ("add-trail-rides", "Riders asked for rides outside the arena."),
         "direct": ("keep-horses-in-after-rides", "Two horses caught a chill in the paddock after work."),
         "property": ("no-saddles-for-beginners", "Beginners took saddles that did not fit."),
         "status": ("lame-horses-stay-in", "A lame horse was turned out and got worse."),
         "modified": ("no-lessons-during-farrier", "Lessons were booked on horses that were being shod."),
         "gap": ("add-pony-parties", "Parents asked for birthday parties with ponies.")}),
    "rink": _project15(
        (("ice", "Skaters come to a public ice rink and skate."),
         ("hall", "Sharpening, late returns, parties, and notices.")),
        ("Entry with room on the ice", "The system SHALL let a skater in when the ice has room.", [
            ("Room on the ice", "WHEN a skater shows a ticket at the door AND the ice has room THEN the system lets the skater onto the ice")]),
        ("Entry when the ice is full", "The system SHALL give a later time when the ice is full.", [
            ("Ice full", "WHEN a skater shows a ticket at the door AND the ice has no room THEN the system gives the skater a later time slot")]),
        ("Resurfacing", "The system SHALL keep the ice smooth.", [
            ("Session ends", "WHEN a skating session ends THEN the system sends the ice machine onto the ice")]),
        ("Sharpening", "The system SHALL sharpen skates.", [
            ("Grinder free", "WHEN a skater hands in skates AND the grinder is free THEN the system sharpens the skates at once"),
            ("Grinder busy", "WHEN a skater hands in skates AND the grinder is not free THEN the system gives the skater a collection time")]),
        ("Late returns", "The system SHALL act on late returns.", [
            ("Second late return", "WHEN a skater returns hired skates late for the second time THEN the system asks the skater for a deposit")]),
        (("Line painting", "The system SHALL announce the painting of the lines.", [
            ("Lines being painted", "WHEN the lines of the ice are being painted THEN the system shows a notice at the door")]),
         " and does not let any skater onto the ice"),
        ("Birthday tables", "The system SHALL take bookings for birthday tables.", [
            ("Table free", "WHEN a parent asks for a birthday table AND a table is free THEN the system reserves the table for the parent"),
            ("No table free", "WHEN a parent asks for a birthday table AND no table is free THEN the system proposes another day to the parent")]),
        ("Machine rest", "The system SHALL spare the ice machine.", [
            ("Machine stays in", "WHEN a skating session ends THEN the system leaves the ice machine in its garage")]),
        ("Worn blades", "The system SHALL protect the grinder.", [
            ("Blades too thin", "WHEN the blades of a pair of skates are thinner than 2 millimetres THEN the system does not sharpen the skates")]),
        ("School sessions", "The system SHALL treat the sessions of school classes apart.", [
            ("School session", "WHEN a skating session is held for a school class THEN the system does not send the ice machine onto the ice")]),
        ("Club hours", "The system SHALL take bookings for club hours.", [
            ("Hour free", "WHEN a club asks for a club hour AND the hour is free THEN the system reserves the hour and informs the ice master")]),
        {"clean": ("add-birthday-tables", "Parents asked for a place to sit at birthday parties."),
         "direct": ("spare-the-ice-machine", "The ice machine broke down twice this winter."),
         "property": ("no-grinding-of-worn-blades", "A blade snapped on the grinder."),
         "status": ("no-resurfacing-after-school-sessions", "School classes follow each other without a break."),
         "modified": ("no-entry-during-line-painting", "Skaters walked through wet paint."),
         "gap": ("add-club-hours", "The figure skating club asked for hours of its own.")}),
    "hostel": _project15(
        (("rooms", "Guests check in at a hostel and get a bed."),
         ("house", "Bicycles, noise, packed lunches, and notices.")),
        ("Check-in with a free bed", "The system SHALL give a bed to the guest who checks in.", [
            ("Bed free", "WHEN a guest checks in AND a bed is free THEN the system gives the guest a bed card")]),
        ("Check-in when the hostel is full", "The system SHALL find another place when the hostel is full.", [
            ("No bed free", "WHEN a guest checks in AND no bed is free THEN the system books the guest into the partner hostel")]),
        ("Departure", "The system SHALL close a stay.", [
            ("Guest checks out", "WHEN a guest checks out THEN the system sends the bed linen of the guest to the wash")]),
        ("Bicycles", "The system SHALL lend bicycles.", [
            ("Bicycle in the shed", "WHEN a guest asks for a bicycle AND a bicycle is in the shed THEN the system gives the guest the key of a bicycle"),
            ("No bicycle in the shed", "WHEN a guest asks for a bicycle AND no bicycle is in the shed THEN the system puts the guest on the bicycle list")]),
        ("Noise", "The system SHALL act on noise at night.", [
            ("Second noise report", "WHEN a guest is reported for noise for the second time THEN the system informs the warden")]),
        (("Fire drill", "The system SHALL announce fire drills.", [
            ("Drill running", "WHEN a fire drill is running THEN the system shows a notice at the reception")]),
         " and does not give any guest a bed card"),
        ("Packed lunches", "The system SHALL take orders for packed lunches.", [
            ("List open", "WHEN a guest orders a packed lunch AND the kitchen list is open THEN the system adds the lunch to the kitchen list"),
            ("List closed", "WHEN a guest orders a packed lunch AND the kitchen list is not open THEN the system gives the guest a voucher for the village shop")]),
        ("Linen saving", "The system SHALL save washing.", [
            ("Linen stays", "WHEN a guest checks out THEN the system leaves the bed linen of the guest on the bed")]),
        ("Short stays", "The system SHALL lend bicycles to longer stays only.", [
            ("Stay too short", "WHEN a guest stays for fewer than 2 nights THEN the system does not give the guest the key of any bicycle")]),
        ("Group bookings", "The system SHALL treat the guests of a group apart.", [
            ("Guest of a group", "WHEN a guest belongs to a group booking THEN the system does not send the bed linen of the guest to the wash")]),
        ("School classes", "The system SHALL take bookings from schools.", [
            ("Floor free", "WHEN a teacher asks for a floor for a class AND a floor is free THEN the system reserves the floor and informs the warden")]),
        {"clean": ("add-packed-lunches", "Hikers asked for lunches to take along."),
         "direct": ("leave-linen-on-the-beds", "The washing bill doubled."),
         "property": ("bicycles-for-longer-stays", "One-night guests left with the bicycles."),
         "status": ("group-linen-collected-at-the-end", "The linen of a group is collected when the group leaves."),
         "modified": ("no-check-in-during-fire-drills", "New guests were sent to rooms during a drill."),
         "gap": ("add-school-classes", "Schools asked for whole floors.")}),
    "rowing": _project15(
        (("boats", "Members of a rowing club take boats out on the river."),
         ("clubhouse", "Oars, capsizes, rowing machines, and notices.")),
        ("Outing with a free boat", "The system SHALL give a boat to the crew that asks for one.", [
            ("Boat free", "WHEN a crew asks for a boat AND a boat of the class is free THEN the system signs the boat out to the crew")]),
        ("Outing when no boat is free", "The system SHALL let crews wait for a boat.", [
            ("No boat free", "WHEN a crew asks for a boat AND no boat of the class is free THEN the system puts the crew on the boat list")]),
        ("Return", "The system SHALL look after a boat that comes back.", [
            ("Boat comes back", "WHEN a boat comes back to the landing stage THEN the system asks the crew to wash the boat")]),
        ("Oars", "The system SHALL hand out oars.", [
            ("Oars on the rack", "WHEN a crew asks for oars AND a set of oars is on the rack THEN the system hands a set of oars to the crew"),
            ("No oars on the rack", "WHEN a crew asks for oars AND no set of oars is on the rack THEN the system informs the boatman")]),
        ("Capsizes", "The system SHALL act on capsizes.", [
            ("Second capsize", "WHEN a crew capsizes for the second time in a season THEN the system books a safety course for the crew")]),
        (("High water", "The system SHALL announce high water.", [
            ("River in flood", "WHEN the river is in flood THEN the system shows a red flag on the club screen")]),
         " and does not sign any boat out to crews"),
        ("Rowing machines", "The system SHALL take bookings for the rowing machines.", [
            ("Machine free", "WHEN a member asks for a rowing machine AND a machine is free THEN the system reserves the machine for the member"),
            ("No machine free", "WHEN a member asks for a rowing machine AND no machine is free THEN the system offers the member the next free hour")]),
        ("Water saving", "The system SHALL save water in summer.", [
            ("No washing", "WHEN a boat comes back to the landing stage THEN the system tells the crew to put the boat away unwashed")]),
        ("Young crews", "The system SHALL keep young crews off the water without a coach.", [
            ("Crew too young", "WHEN the youngest member of a crew is younger than 12 years THEN the system does not hand any set of oars to the crew")]),
        ("Training boats", "The system SHALL treat the training boats apart.", [
            ("Training boat", "WHEN a boat is a training boat THEN the system does not ask the crew to wash the boat")]),
        ("Regatta entries", "The system SHALL take entries for the club regatta.", [
            ("Lane free", "WHEN a crew enters the club regatta AND a lane is free in its race THEN the system gives the crew a lane and prints the start number")]),
        {"clean": ("add-rowing-machines", "Members asked to train indoors in winter."),
         "direct": ("no-washing-in-summer", "The water bill of the club tripled in July."),
         "property": ("no-oars-for-young-crews", "A crew of children went out without a coach."),
         "status": ("training-boats-are-not-washed", "The training boats go out again within minutes."),
         "modified": ("no-outings-in-flood", "A crew went out in flood water."),
         "gap": ("add-regatta-entries", "The club holds its first regatta.")}),
}

PROJECT_SETS = {"eval11": PROJECTS11, "eval13": PROJECTS13, "eval14": PROJECTS14, "eval15": PROJECTS15,
                "mixed": PROJECTS_MIXED, "eval20": PROJECTS20, "eval21": PROJECTS21, "eval22": PROJECTS22,
                "eval23": PROJECTS23, "eval24": PROJECTS24, "eval25": PROJECTS25,
                "eval26": PROJECTS26, "eval27": PROJECTS27, "eval28": PROJECTS28, "eval29": PROJECTS29, "eval30": PROJECTS30,
                "eval31": PROJECTS31, "eval32": PROJECTS32, "eval33": PROJECTS33, "eval34": PROJECTS34,
                "change_dev": as_projects({**SPECS9, **SPECS10})}


def document(name: str, spec: dict, rules: list) -> str:
    """Write the requirements out in the spec's own format."""
    title = name.capitalize()
    if spec["format"] == "ears":  # Kiro style: a user story and labelled criteria
        label = name[0].upper()
        lines = [f"# Requirements: {title}", "", "## Requirement 1", "",
                 f"**User Story:** {spec['intro']}", "", "### Acceptance Criteria", ""]
        lines += [f"- {label}{number}: {text}" for number, text in enumerate(rules, start=1)]
        return "\n".join(lines) + "\n"
    # OpenSpec style: requirements with unlabelled scenarios
    lines = [f"# {title} Specification", "", "## Purpose", "", spec["intro"], "", "## Requirements"]
    previous = None
    for requirement, scenario, text in rules:
        if requirement != previous:
            lines += ["", f"### Requirement: {requirement}"]
            previous = requirement
        if scenario is None:  # a requirement stated as one sentence, without a scenario
            lines += ["", text]
            continue
        lines += [""] + scenario_lines(scenario, text)
    return "\n".join(lines) + "\n"


def scenario_lines(scenario: str, text: str) -> list[str]:
    """One OpenSpec scenario, from "WHEN a AND b THEN c AND d": a header and one bullet for each part."""
    when, then = text.split(" THEN ")
    first, *others = when.removeprefix("WHEN ").split(" AND ")
    outcome, *more = then.split(" AND ")  # several outcomes: "THEN a AND b" (eval16)
    return ([f"#### Scenario: {scenario}", "", f"- **WHEN** {first}"]
            + [f"- **AND** {part}" for part in others] + [f"- **THEN** {outcome}"]
            + [f"- **AND** {part}" for part in more])


def requirement_lines(requirement: tuple) -> list[str]:
    """One OpenSpec requirement: its header, its SHALL sentence and its scenarios."""
    name, sentence, scenarios = requirement
    lines = [f"### Requirement: {name}", "", sentence, ""]
    for scenario, text in scenarios:
        lines += scenario_lines(scenario, text) + [""]
    return lines


def write_projects(root: Path, projects: dict) -> int:
    """Write every version of every project (see PROJECTS11); return how many were written.

    A version folder holds the project as OpenSpec lays it out:

        openspec/specs/<capability>/spec.md                    what exists
        openspec/changes/<name>/proposal.md                    why the change is made
        openspec/changes/<name>/specs/<capability>/spec.md     the delta
    """
    written = 0
    for project_name, project in projects.items():
        for version, change in project["changes"].items():
            delta, expected = change.get("delta"), change.get("expected")
            if "narrow" in change:  # MODIFIED: the requirement with its first scenario only
                capability, wanted = change["narrow"]
                name, sentence, scenarios = next(requirement for requirement in project["specs"][capability][1]
                                                 if requirement[0] == wanted)
                delta = {capability: {"MODIFIED": [(name, sentence, scenarios[:1])]}}
                expected = {"gaps": [f"{capability}/{name}/{scenarios[0][0]}"]}
            folder = root / f"{project_name}_{version}"
            for capability, (purpose, requirements) in project["specs"].items():
                lines = [f"# {capability} Specification", "", "## Purpose", "", purpose, "", "## Requirements", ""]
                for requirement in requirements:
                    lines += requirement_lines(requirement)
                _write(folder / "openspec" / "specs" / capability / "spec.md", lines)
            change_folder = folder / "openspec" / "changes" / change["name"]
            _write(change_folder / "proposal.md",
                   ["## Why", "", change["why"], "", "## What Changes", ""]
                   + [f"- `{capability}`: {', '.join(f'{kind} {requirement[0]}' for kind in ('ADDED', 'MODIFIED', 'REMOVED', 'RENAMED') for requirement in parts.get(kind, []))}"
                      for capability, parts in delta.items()])
            for capability, parts in delta.items():
                lines = ["## Purpose", "", parts["purpose"], ""] if "purpose" in parts else []
                for kind in ("ADDED", "MODIFIED"):
                    if kind in parts:
                        lines += [f"## {kind} Requirements", ""]
                        for requirement in parts[kind]:
                            lines += requirement_lines(requirement)
                if "RENAMED" in parts:
                    lines += ["## RENAMED Requirements", ""]
                    for old, new in parts["RENAMED"]:
                        lines += [f"- FROM: `### Requirement: {old}`", f"- TO: `### Requirement: {new}`", ""]
                if "REMOVED" in parts:
                    lines += ["## REMOVED Requirements", ""]
                    for name, reason, migration in parts["REMOVED"]:
                        lines += [f"### Requirement: {name}", "", f"**Reason**: {reason}", "", f"**Migration**: {migration}", ""]
                _write(change_folder / "specs" / capability / "spec.md", lines)
            if "old" in project:  # a conflict that the specs have before any change (eval13)
                expected = {**expected, "old": project["old"]}
            (folder / "expected.json").write_text(
                json.dumps({"conflicts": [], "gaps": [], "covered": [], **expected}) + "\n", encoding="utf-8")
            written += 1
    return written


def _write(path: Path, lines: list[str]) -> None:
    """Write `lines` as a text file that ends with exactly one newline; make its folders."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines).rstrip("\n") + "\n", encoding="utf-8")


def main() -> None:
    # Only the sets named on the command line (all if none), so that writing a
    # new set never rewrites an old one.
    for folder_name in sys.argv[1:] or [*SETS, *PROJECT_SETS]:
        if folder_name in PROJECT_SETS:
            root = Path("experiments/sets") / folder_name
            print(f"wrote {write_projects(root, PROJECT_SETS[folder_name])} projects to {root}/")
            if folder_name not in SETS:  # eval34 has projects and single specs
                continue
        specs = SETS[folder_name]
        root = Path("experiments/sets") / folder_name
        for name, spec in specs.items():
            # The clean version says which events have all their cases covered (eval8 on).
            clean = {"covered": spec["covered"]} if "covered" in spec else {}
            versions = {"clean": ({}, clean)} | spec["variants"]
            for version, (change, expected) in versions.items():
                rules = list(spec["rules"])
                for number, text in change.get("replace", {}).items():
                    rules[number - 1] = text
                if "add" in change:
                    rules.append(change["add"])
                if "remove" in change:
                    del rules[change["remove"] - 1]
                folder = root / f"{name}_{version}"
                folder.mkdir(parents=True, exist_ok=True)
                (folder / "spec.md").write_text(document(name, spec, rules), encoding="utf-8")
                expected = {"conflicts": [], "ambiguous": [], "allowed": [], **expected}
                (folder / "expected.json").write_text(json.dumps(expected) + "\n", encoding="utf-8")
        print(f"wrote {sum(1 + len(s['variants']) for s in specs.values())} specs to {root}/")


if __name__ == "__main__":
    main()
