# eval44: the order of two calls, in other trades and other words

The second set about the order of two things in a run (experiments.md
9.23), in the form of `eval43`: four projects (a coffee roastery, a
blacksmith's forge, a paper mill and a tea factory), each with three rules
about the order of two calls, and the same six changes.
`experiments/make_eval44.py` writes them.

The orders are said in other words than in `eval43`: "a successful call of
`cup_sample` came first in that run", "the run has not called `seal_bag`
prior to it", "the run goes on to call `label_bag` afterwards", "`stamp_mark`
succeeds as the final call of the run".

| Change | What it adds | What the tool should report |
|---|---|---|
| `after` | the earlier call is made once, after the other: "`grind_edge` succeeds, and only then, once, `temper_blade` is called" | a conflict with the rule that it comes earlier |
| `before` | a call that may not come first comes first | a conflict with the rule that forbids it |
| `last` | the run ends with a call that must be followed by another | a conflict with the rule that demands the other |
| `same` | the two calls in the order of the rule | nothing |
| `again` | the earlier call, then the other, then the earlier call once more | nothing |
| `follow` | the calls of the other two rules, each pair in its order | nothing |

It's the test set of the design that gives a run numbered moments, like the
frames of a video: a rule is checked at every moment, and "earlier" means
at a moment before. It was written before that design, and it isn't run
until the design is frozen. `order_dev` and `eval43` are its development
data.

## The rule that decides

Written before the design was tried. Three versions of the code are checked
on `eval44`, each change 5 times (120 runs each):

- the code before both solutions to the problem (commit 9b98b13);
- the order of two things as a fact of its own (step 80, on the branch
  `order-as-facts`);
- numbered moments, frozen before `eval44` is run.

A conflict counts with the doubtful ones set aside, as in E57. A run is
right when it finds the planted conflict (`after`, `before`, `last`), or
reports no conflict about the change (`same`, `again`, `follow`).

Numbered moments replace the order as a fact if all three hold:

1. Its right runs are at least 15 more than those of the code before both,
   and at least 10 more than those of the order as a fact.
2. It finds the planted conflict of `after`, the case that brought the
   problem up, in at least 10 of its 20 runs.
3. The older sets that are run as whole runs, checked once with it and
   compared with the rounds of E57 with 8 answers, lose little: in all of
   them together (`eval20` to `eval33`, `eval35` to `eval42` with their
   catalogs, and the four changes of TestingTheAgents), at most 4 fewer
   planted things are found, and at most 4 more runs report something
   where nothing may be found. They're run only if 1 and 2 hold.

Otherwise the order as a fact stays the candidate. The round of the order
as a fact also shows whether its gain on `eval43` holds in other words: its
right runs against those of the code before both, told as they come out.
