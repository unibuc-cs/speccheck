# eval43: two rules that disagree only on the order of two calls

A rule about a run can say in which order two things happen in it: "WHEN a
call of `bottle_barrel` succeeds in a run THEN `taste_barrel` succeeded
earlier in the run". To the solver a run is one situation, in which things
happen but in no order (experiments.md 9.23). So a change that bottles first
and tastes only afterwards looks as if it agrees with that rule.

Each of the four projects (a winery, a pottery, a lighthouse and a chocolate
maker) has three rules about the order of two calls, and six changes.
`experiments/make_eval43.py` writes them.

| Change | What it adds | What the tool should report |
|---|---|---|
| `after` | the earlier call is made once, after the other: "`bottle_barrel` succeeds AND `taste_barrel` is called once in the run, after `bottle_barrel`" | a conflict with the rule that it comes earlier |
| `before` | a call that may not come first comes first | a conflict with the rule that forbids it |
| `last` | the run ends with a call that must be followed by another | a conflict with the rule that demands the other |
| `same` | the two calls in the order of the rule | nothing |
| `again` | the earlier call, then the other, then the earlier call once more | nothing |
| `follow` | the calls of the other two rules, each pair in its order | nothing |

It's the test set of the step that writes an order as a fact of the run. It
was written before that step, and it isn't run until the step is frozen.
`order_dev`, written with it, is the development data.

## The rule that decides whether the step stays

Written before the step was tried. A conflict counts with the doubtful ones
set aside, as in E57. The step stays if all three hold:

1. On `eval43`, each change checked 5 times with the code before the step
   and 5 times with it (120 runs each): the runs that are right are at
   least 15 more with the step. A run is right when it finds the planted
   conflict (`after`, `before`, `last`), or reports no conflict about the
   change (`same`, `again`, `follow`).
2. With the step, the planted conflict of `after`, the case that brought
   the problem up, is found in at least 10 of its 20 runs.
3. The older sets that are run as whole runs, checked once with the step
   and compared with the rounds of E57 with 8 answers, lose little: in all
   of them together (`eval20` to `eval33`, `eval35` to `eval42` with their
   catalogs, and the four changes of TestingTheAgents), at most 4 fewer
   planted things are found, and at most 4 more runs report something
   where nothing may be found.

`specs/` isn't about runs, so its prompts don't change. It's run three
times all the same, and isn't counted.
