# eval45: examples of values, and "such as" that means the whole kind

The test set of the step that doesn't ask about another reading when it
differs from the translation only on names the rule doesn't give
(experiments.md 9.42). Eight OpenSpec projects, each with one spec file of
three requirements and one change that adds to it, in two versions.
`experiments/make_eval45.py` writes them.

**Half A** (a print shop, a kennel, a plant nursery, a forum). The change
gives examples of values, each with an outcome of its own, as the OpenSpec
spec of change names does: "WHEN a file like `setup.exe` is uploaded THEN
the shop rejects the upload", next to "a file like `poster.pdf`" that is
accepted. The words mean files of that kind, which the logic can't hold, so
the check can only stand behind the named files.

| Version | What the change adds | What the tool should report |
|---|---|---|
| `examples` | six examples | nothing |
| `clash` | the same, and a requirement that gives one example the opposite outcome ("a file like `bundle.zip`" is accepted, where the examples reject it) | that conflict |

**Half B** (a web shop, a ferry, a museum, a hotel). The change says "such
as X", "for example X" or "e.g. X" and means the whole kind, and an existing
rule treats another member of the kind otherwise.

| Version | What the change adds | What the tool should report |
|---|---|---|
| `kind` | "WHEN a payment such as a card payment is declined THEN the shop retries the payment", where the spec says that a declined bank transfer isn't retried | the conflict, or the new rule put to the author as unclear: either one catches it |
| `quiet` | "WHEN a payment such as a card payment is declined THEN the shop emails the customer" | nothing |

The examples are said with "like", "such as", "for example" and "e.g." in
both halves, so the words alone don't tell the halves apart.

## The rule that decides

Written before the step was built (plan.md section 2). Each case is checked
5 times with the code before the step (80 runs). Each run is scored as it
is, and once more with the questions that the step skips taken out, so the
two scores differ only by the step. A conflict counts with the doubtful
ones set aside, as in E57. The step stays if all three hold:

1. Half A: the rules of the change put to the author as unclear fall by at
   least half, the planted conflicts found are no fewer, and the quiet
   changes with a conflict are no more.
2. Half B: the planted cases caught are no fewer, and the quiet changes
   with a conflict are no more.
3. On the saved runs of E57, the status of no rule changes.

A round with the step, 5 runs of each case, shows that the built step
skips the questions that were counted.
