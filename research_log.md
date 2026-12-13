# Research log (the full record)

**You do not need to read this file to understand the project.** What was tried and
what came of it is in [experiments.md](experiments.md), one row for each idea, and
the experiments are listed in [research.md](research.md). This file is the archive
behind them: every experiment, trial and correction in the order it happened, with
all tables and the exact prompts that were tried, and at the end the list of steps,
the plan of each step from 44 on as it was written before the build, and the
decisions. It is kept for writing the paper.

Entry names: `E` = experiment with a table, `T` = small trial or probe, `L` = lesson
from a bug, `C` = correction of something we had wrong, `D` = decision.

## Common setup

- **Model:** `Qwen/Qwen3.8-27B-FP8`, served locally with vLLM 0.31.0 on 2x H100 80GB
  (`--data-parallel-size 2`). Every LLM call of the pipeline goes to this one local
  model; no other model is involved anywhere.
- **Model settings:** its "thinking" mode is off (see T2), answers are forced into a
  JSON schema, at most 4096 output tokens.
- **Pipeline defaults:** read step at temperature 0 (one call); 8 samples per rule at
  temperature 0.7; entropy thresholds 0.4 (accepted) and 1.0 (rejected); conflicts
  triggered by at most 2 rules; at most 3 gaps. Changes over time: assumed facts from
  E2; conflicts triggered by up to 3 rules from E4; links (formalize step 5) from E5.
- **Specs and the conflicts we expect** (rule numbers = position in the document):

  | Spec | Format | Expected conflicts | Source of the expectation |
  |---|---|---|---|
  | `order` | Kiro EARS | {2,3}, {1,5} | the Kiro blog reports them |
  | `auth_openspec` | OpenSpec | {1,4}, {3,5} | we seeded them when writing the spec |
  | `delete_property` | Kiro EARS | {2,4} | the Kiro blog's "remove the record" vs soft deletion. Kiro finds it with its LLM refinement stage, not the solver (see C1) |

  E1 and E2 used our own paraphrase of the `delete_property` text; from E3 on the
  file holds the blog's wording. Each experiment file stores the text it used.

- **Scoring:** a run "finds the expected conflicts" when all of them are in its list
  of conflicts. Rules are matched by position, because the model renumbers rules that
  have no label (L6).

---

## E1 — How stable are the findings? (2026-11-17)

**Question.** The LLM is the only random part. How often does the same spec give the
expected conflicts, and which setting matters?

**Setup.** 3 specs x 4 settings x 10 runs = 120 pipeline runs, 5.4 minutes on 2 GPUs.
No domain facts (the code before E2).

| Spec | Setting | Expected found | Runs with other conflicts | Gaps per run (gaps: runs) | Rule flagged ambiguous (rule: runs) |
|---|---|---|---|---|---|
| auth_openspec | 1 greedy translation | 10/10 | 0 | 0: 10 | none |
| auth_openspec | 8 samples, T=0.7 (default) | 10/10 | 0 | 0: 10 | rule 3: 8 |
| auth_openspec | 8 samples, T=1.0 | 10/10 | 0 | 0: 10 | rule 3: 5, rule 5: 1 |
| auth_openspec | 8 samples, symbols also vary | 6/10 | 1 | 0: 3, 1: 1, 3: 6 | rule 1: 1, rule 2: 2, rule 3: 7, rule 4: 1, rule 5: 1 |
| delete_property | 1 greedy translation | 0/10 | 0 | 1: 9, 2: 1 | none |
| delete_property | 8 samples, T=0.7 (default) | 0/10 | 0 | 1: 5, 2: 5 | rule 4: 8 |
| delete_property | 8 samples, T=1.0 | 0/10 | 0 | 1: 8, 2: 2 | rule 4: 6 |
| delete_property | 8 samples, symbols also vary | 0/10 | 0 | 1: 6, 2: 4 | rules 1, 2, 3: 1 each, rule 4: 7 |
| order | 1 greedy translation | 10/10 | 0 | 1: 10 | none |
| order | 8 samples, T=0.7 (default) | 10/10 | 0 | 1: 10 | none |
| order | 8 samples, T=1.0 | 10/10 | 0 | 1: 10 | rule 3: 1 |
| order | 8 samples, symbols also vary | 10/10 | 0 | 1: 10 | none |

"Symbols also vary" = the read step runs at temperature 0.7, so each run gets a
different symbol list. In the other rows the read step is at temperature 0.

**What it shows.**

1. **The symbol-choosing (read) step is the fragile part.** With fixed symbols the
   login spec gives both conflicts in 10/10 runs. When the symbols are re-drawn on
   every run it drops to 6/10, and one run reports a conflict nobody planted.
2. **Sampling more translations per rule does not help recall.** Conflict recall is
   the same for 1 greedy translation and for 8 samples at T=0.7 or T=1.0, on all three
   specs. All samples of a rule share one symbol list, so they cannot repair it.
3. **Sampling is what makes ambiguity visible.** "Reaches 5 failed attempts" (login,
   rule 3) splits into "= 5" and ">= 5" in 8/10 runs at T=0.7, 5/10 at T=1.0, and by
   construction never with a single translation. Nobody planted this ambiguity.
4. **`delete_property` is missed in 0/40 runs.** Its rule 4 (soft deletion) is flagged
   ambiguous in 6 to 8 of 10 runs, so the pipeline senses something there but cannot
   name the conflict. Cause: see T1.
5. **Gaps follow the symbols.** Login: 0 gaps in all 30 fixed-symbol runs, 0 to 3 when
   the symbols vary.

**Raw data.** Only the table was saved: [experiments/results/E1_stability.md](experiments/results/E1_stability.md).
The 120 formalizations were not kept. From E2 on every formalization is saved.

---

## T1 — Domain facts as hard truths (2026-11-17, dropped)

**Question.** `delete_property` is missed because "remove the record" and "soft
deletion" become two unrelated symbols. If the LLM also states the domain facts that
link symbols, does the solver see the clash?

**Setup.** One extra LLM question, 8 samples at T=0.7; a fact kept if at least half of
the samples state it; kept facts added as hard constraints to every solver query. One
run per spec. The prompt saw only the symbols, not the requirements:

> You are given the symbols of a formal model, each with its meaning. List the facts
> that always hold between these symbols purely because of what they mean, whatever any
> requirement says. Typical cases: two symbols that cannot both be true (a door cannot
> be open and closed), one symbol that implies another, a quantity that cannot be
> negative. Give only facts that are certain from the meaning of the words. Do not
> guess how the system is supposed to behave. Return an empty list if there are none.

**Result.**

| Spec | Facts kept | Effect on findings |
|---|---|---|
| delete_property | none | unchanged: one gap, conflict still missed |
| order | 5 (below) | conflict {R2,R3} kept, **conflict {R1,R5} lost**, gap changed |
| auth_openspec | none | unchanged |

Facts kept for `order` (agreement of 8 samples):

| Agreement | Fact | Formula |
|---|---|---|
| 8/8 | A canceled-and-refunded order has been canceled | `(=> order_canceled_and_refunded order_canceled)` |
| 8/8 | A canceled-and-refunded order has its payments refunded | `(=> order_canceled_and_refunded payments_refunded)` |
| 7/8 | An order cannot be both fulfilled and canceled | `(not (and order_fulfilled order_canceled))` |
| 7/8 | An order cannot be both fulfilled and on backorder | `(not (and order_fulfilled order_on_backorder))` |
| 7/8 | An order cannot be both canceled and on backorder | `(not (and order_canceled order_on_backorder))` |

**Why it failed.**

- **order.** The third fact is a business rule, not a truth about the words, yet 7 of
  8 samples state it. In the situation that triggers R1/R5 (submitted, inventory
  available, canceled-and-refunded) the facts alone already forbid fulfilment. R1 then
  contradicts the facts by itself, the check took that for "a situation the spec
  forbids", and the conflict was dropped.
- **delete_property.** The read step had described the symbol for "remove the Property
  record" as *"no longer accessible as an active record (logically deleted)"*. It had
  quietly picked the meaning of "remove" that agrees with the soft-deletion rule. With
  that description no fact separates the two symbols, and none should.

**Conclusions.**

1. Agreement between samples does not make a fact true. LLM-proposed facts must never
   be able to remove a finding. This led to the design of E2.
2. A conflict can be lost before any logic runs: when the model chooses symbols it
   reads the document charitably and harmonizes two requirements that disagree.

**Raw data.** Not saved; the numbers above are from the session record.

---

## T2 — The model's "thinking" mode for the read step (2026-11-17, one probe)

**Question.** Does the read step choose better symbols if the local Qwen model is
allowed to reason before it answers ("thinking" mode, a switch of the same model)?

**Setup.** One call: read step on `delete_property`, temperature 0, thinking on,
8192 output tokens.

**Result.** 108.9 seconds, 38,648 characters of reasoning, stopped at the token limit
before producing any answer (`finish_reason = length`).

**Conclusion.** Not usable as tried; thinking is off everywhere. This is a single
probe, not evidence that thinking cannot help: a larger token budget or a cap on the
reasoning was not tried.

---

## E2 — Domain facts that can only add findings (2026-11-17)

**Question.** Same as T1, without its failure: can sampled domain facts reveal clashes
between different phrases while never hiding a finding?

**Design.**

- Facts are sampled like rules (8 answers). A fact is kept when it *follows from* the
  facts of more than half of the answers (checked by Z3, so wording does not matter).
  Facts that are true by logic alone, repeat a kept fact, or contradict better
  supported ones are dropped.
- The conflict search runs twice: with the rules alone, then with the facts. From the
  second run only conflicts that need a fact are added, each naming its facts. Gaps
  ignore the facts.
- Guaranteed by construction and by a test: the findings without facts are a subset
  of the findings with facts.
- The report lists every assumed fact and marks each conflict that depends on one.

**Solver side (no LLM), verified.** 10 tests pass. Replaying the five `order` facts of
T1, including the wrong one, now leaves the findings exactly as without facts. A
hand-written fact on a two-symbol version of the delete clash gives the conflict with
the fact named.

**The facts prompt** differs from T1 in one paragraph, a test the model must apply:
*"A fact is about meaning, never about desired behaviour. Test each one: it must stay
true even for a badly built system that breaks every requirement."* Full text: in the
experiment file.

### E2a — 120 runs (3 specs x 4 settings x 10)

Each run is scored twice from the same formalization: with the facts switched off
("rules alone") and on ("with facts").

| Spec | Setting | Expected found: rules alone | Expected found: with facts | Runs with other conflicts (alone / with facts) | Facts kept per run (facts: runs) |
|---|---|---|---|---|---|
| auth_openspec | 1 greedy translation | 10/10 | 10/10 | 0 / 0 | 1: 10 |
| auth_openspec | 8 samples, T=0.7 (default) | 10/10 | 10/10 | 0 / 0 | 0: 8, 1: 2 |
| auth_openspec | 8 samples, T=1.0 | 10/10 | 10/10 | 0 / 0 | 0: 9, 1: 1 |
| auth_openspec | 8 samples, symbols also vary | 3/10 | **7/10** | 0 / 0 | 0: 3, 1: 2, 2: 3, 3: 2 |
| delete_property | 1 greedy translation | 0/10 | **3/10** | 0 / 0 | 0: 7, 1: 1, 10: 1, 11: 1 |
| delete_property | 8 samples, T=0.7 (default) | 0/10 | 0/10 | 0 / 0 | 0: 9, 1: 1 |
| delete_property | 8 samples, T=1.0 | 0/10 | 0/10 | 0 / 0 | 0: 9, 2: 1 |
| delete_property | 8 samples, symbols also vary | 0/10 | **3/10** | 0 / 0 | 0: 6, 1: 4 |
| order | 1 greedy translation | 10/10 | 10/10 | 0 / 0 | 5: 10 |
| order | 8 samples, T=0.7 (default) | 10/10 | 10/10 | 0 / 0 | 2: 4, 4: 1, 5: 5 |
| order | 8 samples, T=1.0 | 10/10 | 10/10 | 0 / 0 | 2: 5, 4: 3, 5: 2 |
| order | 8 samples, symbols also vary | 10/10 | 10/10 | 0 / 0 | 0: 2, 3: 1, 5: 5, 7: 2 |

Gaps and ambiguity flags are in [experiments/results/E2a_facts.md](experiments/results/E2a_facts.md).
No run failed.

**What it shows.**

1. **Facts did no harm in 120 runs.** No finding was removed (by construction, and
   asserted on every run). No unexpected conflict was added: all 10 conflicts that
   depend on a fact are expected ones.
2. **Facts recover clashes between two phrases.** Login spec with varying symbols:
   3/10 from the rules alone, 7/10 with facts. In the 4 recovered runs the read step
   had made separate symbols for "grant access" and "deny access", and the fact
   "access cannot be both granted and denied" (6/8 to 8/8 agreement) linked them.
3. **`delete_property`: from 0/40 to 6/40, and still 0/10 with the default settings.**
   All 6 use the fact "a record cannot be both removed and retained". The other 34 runs:
   - 9 runs: no symbol for "retained" at all (the soft-deletion rule got a policy
     symbol such as `soft_deletion_implemented`).
   - 23 runs: no fact links removal and retention. In almost all of them the read
     step describes the "removed" symbol as *"no longer accessible as an active record
     (logically deleted)"*, the charitable reading seen in T1, and under that reading
     the two do not exclude each other.
   - 2 runs: the linking fact was kept (5/8, 6/8) but the soft-deletion rule itself
     was rejected as unstable (samples split 3/2/2/1 and 4/2/1/1), so it was left
     out of the conflict check.
4. **The vote costs recall on this spec.** With one greedy answer there is no vote
   and every stated fact is kept (up to 11): 3/10. With 8 samples and the majority
   rule: 0/10 at both temperatures. The linking fact is stated by a minority of
   answers. Unvoted facts still added no unexpected conflict in 30 greedy runs.
5. **Wrong facts still get a majority.** On `order`, "an order cannot be both
   fulfilled and canceled", the business rule that broke T1, is kept in 17 of the 30
   runs with 8 samples (agreement 5/8 to 8/8) and in all 10 greedy runs. With the
   add-only design the findings are the three Kiro findings in all 40 runs.
6. **Run-to-run variance is large at n=10.** Login, symbols vary, rules alone: 6/10
   in E1, 3/10 here, 9/10 in E2b, same settings. Single rates from 10 runs are rough.

**Raw data.** [experiments/results/E2a_facts.json](experiments/results/E2a_facts.json): all 120
formalizations with their facts, plus the three prompts. Re-score without a GPU:
`python -m experiments.stability --rescore experiments/results/E2a_facts.json`.

### E2b — the same 120 runs again, keeping every raw answer

Same code, prompts and settings as E2a. The file also holds all sampled answers (the
8 translations of every rule and the 8 fact lists), so clustering and voting can be
redone offline.

| Spec | Setting | Expected found: rules alone | Expected found: with facts | Runs with other conflicts (alone / with facts) | Facts kept per run (facts: runs) |
|---|---|---|---|---|---|
| auth_openspec | 1 greedy translation | 10/10 | 10/10 | 0 / 0 | 1: 10 |
| auth_openspec | 8 samples, T=0.7 (default) | 10/10 | 10/10 | 0 / 0 | 0: 10 |
| auth_openspec | 8 samples, T=1.0 | 10/10 | 10/10 | 0 / 0 | 0: 10 |
| auth_openspec | 8 samples, symbols also vary | 9/10 | 9/10 | 1 / 1 | 0: 10 |
| delete_property | 1 greedy translation | 0/10 | 1/10 | 0 / 0 | 0: 8, 1: 1, 9: 1 |
| delete_property | 8 samples, T=0.7 (default) | 0/10 | 2/10 | 0 / 0 | 0: 8, 1: 2 |
| delete_property | 8 samples, T=1.0 | 0/10 | 1/10 | 0 / 0 | 0: 9, 1: 1 |
| delete_property | 8 samples, symbols also vary | 0/10 | 1/10 | 0 / 0 | 0: 8, 1: 2 |
| order | 1 greedy translation | 10/10 | 10/10 | 0 / 0 | 5: 10 |
| order | 8 samples, T=0.7 (default) | 10/10 | 10/10 | 0 / 0 | 2: 3, 4: 1, 5: 5, 7: 1 |
| order | 8 samples, T=1.0 | 10/10 | 10/10 | 0 / 0 | 0: 1, 2: 6, 4: 2, 6: 1 |
| order | 8 samples, symbols also vary | 10/10 | 10/10 | 0 / 0 | 2: 3, 3: 1, 5: 5, 7: 1 |

The one "other" conflict (login, symbols vary) comes from the rules alone, not from a
fact. No run failed. Raw data: [experiments/results/E2b_facts_samples.json](experiments/results/E2b_facts_samples.json).

### E2a + E2b together (240 runs)

| | Rules alone | With facts |
|---|---|---|
| `order`: expected conflicts found | 80/80 | 80/80 |
| `auth_openspec`, temperature-0 symbols | 60/60 | 60/60 |
| `auth_openspec`, symbols vary | 12/20 | 16/20 |
| `delete_property`, all settings | 0/80 | 11/80 |
| `delete_property`, default settings | 0/20 | 2/20 |
| Runs where facts removed a finding | | 0/240 |
| Runs where facts added an unexpected conflict | | 0/240 |
| Conflicts that depend on a fact | | 15, all expected |

Ambiguity flags with the default settings, over the three experiments:

| Rule | E1 | E2a | E2b |
|---|---|---|---|
| login rule 3, "reaches 5" (= 5 or >= 5) | 8/10 | 6/10 | 4/10 |
| delete_property rule 4, soft deletion | 8/10 | 5/10 | 9/10 |

**Conclusion of E2.** The add-only design holds: in 240 runs facts never cost a
finding and never produced a wrong one, while wrong facts were present in many runs.
The gain is real where the read step gives two phrases two symbols (login with
varying symbols), and small on `delete_property`, where the miss is decided earlier,
by how the read step describes "remove" (T3).

**Examples kept.** Two runs with a fact-dependent conflict were copied to
`experiments/examples/` (`delete_property_found` from E2b, `auth_split_symbols` from
E2a) and passed through the explanation step. In both, the explanation names the
assumption in plain words; for delete-property the proposed change is "mark the
Property record as deleted rather than removing it". Two cases, read by hand.

### E2 threshold — how strict should the vote be? (offline, on E2b's raw answers)

**Question.** E2a hinted that the majority vote throws away the fact
`delete_property` needs. Would a lower threshold find more, and at what price?

**Setup.** `experiments/fact_threshold.py` redoes the vote on the saved answers of the
90 E2b runs that have 8 samples (30 per spec), with four thresholds, then runs the
checks again. No GPU.

| Spec | Fact kept if implied by | Expected found | Runs with other conflicts | Facts kept per run |
|---|---|---|---|---|
| auth_openspec | at least 5 of 8 (default) | 29/30 | 1 | 0.0 |
| auth_openspec | at least 3 of 8 | 29/30 | 1 | 0.4 |
| auth_openspec | at least 2 of 8 | 29/30 | 1 | 0.7 |
| auth_openspec | at least 1 of 8 (no vote) | 29/30 | 1 | 1.4 |
| delete_property | at least 5 of 8 (default) | 4/30 | 0 | 0.2 |
| delete_property | at least 3 of 8 | 6/30 | 0 | 0.4 |
| delete_property | at least 2 of 8 | 7/30 | 0 | 1.6 |
| delete_property | at least 1 of 8 (no vote) | 7/30 | **4** | 4.6 |
| order | at least 5 of 8 (default) | 30/30 | 0 | 3.6 |
| order | at least 3 of 8 | 30/30 | 0 | 5.4 |
| order | at least 2 of 8 | 30/30 | 0 | 5.8 |
| order | at least 1 of 8 (no vote) | 30/30 | **5** | 6.8 |

(The login "1" is the rules-alone conflict noted above, the same at every threshold.)

**What it shows.**

1. **Without a vote, facts start to produce wrong conflicts**: 9 of 90 runs get an
   unexpected conflict when every stated fact is kept. So the add-only rule is not
   enough by itself; the vote is what keeps fact-based findings clean.
2. **Any vote of 2 or more removed all of them** in this data.
3. **A lower threshold gains little**: `delete_property` 4/30 at the default, 6/30 and
   7/30 at lower thresholds. With 30 runs these differences are within noise.

**Decision.** The default stays "more than half". Table:
[experiments/results/E2b_facts_samples_threshold.md](experiments/results/E2b_facts_samples_threshold.md).

---

## T3 — Telling the read step to read literally (2026-11-17, probes, not adopted)

**Question.** E2a blames the charitable symbol description for most `delete_property`
misses. Does an instruction in the read prompt remove it?

**Setup.** One extra bullet in the read prompt, default settings, facts on.

- **v1** (1 run per spec): *"Take every requirement literally and on its own. Never
  bend the meaning of one requirement so that it agrees with another: if two
  requirements seem to disagree, the symbols must let that disagreement show. A
  description says what the words of the requirement say, not what would make the
  document consistent."*
- **v2** (3 runs on delete_property, 1 on each other spec): v1 plus *"... adds no
  qualification the requirement does not state (for "block the sender", not "block or
  warn", "partly block" or "block where possible")"*.

**Result.**

| | delete_property | order | auth_openspec |
|---|---|---|---|
| v1 | not found (0/1). "Removed" described as *"removed from the system's active data store"*; symbols for both "removed" and "retained" exist; no fact agreed; rule 4 ambiguous 4/4 | 3 Kiro findings; 5 facts | "grant" and "deny" became two symbols; conflict {1,4} found only through the fact "access cannot be both granted and denied" (7/8); rule 1 newly ambiguous 6/2; 3 gaps |
| v2 | not found (0/3). Same description in all three runs; rule 4 ambiguous each time | 3 Kiro findings; 2 facts | unchanged from the normal prompt |

**Conclusion.** The instruction does not change how the model reads "remove the
record": it keeps adding "active". The model appears to hold that, next to a
soft-deletion rule, "remove" means logical removal. Two wordings, four runs on the
target spec, so this is an indication, not a rate. Not adopted. What the pipeline does
report for this spec in most runs is an ambiguity on the soft-deletion rule.

**Raw data.** Not saved (probe output only).

---

## C1 — Correction: how Kiro itself finds the delete-property contradiction (2026-11-17)

Re-reading the Kiro blog showed that we had set the wrong target for
`delete_property`. Quotes below were retrieved on 2026-11-17 through a page-reading
tool; check them against the page before citing.

**What the blog says.**

- The contradiction is reported by the **LLM-driven refinement stage**, not by the
  solver. Under the heading "Refinement: getting requirements to the right level of
  detail", the refinement analysis lists "Criterion 2 contradicts Criterion 4"
  ("Criterion 2 says 'remove the record,' which is a hard delete"). Refinement then
  rewrites criterion 2 to mark the record as deleted, and adds criteria for missing
  paths (active leases, nonexistent property, cancelled confirmation).
- The **solver** examples in the blog (conflict {R2,R3}, conflict {R1,R5}, the gap)
  all come from the order spec, which we reproduce in 80/80 runs.
- Separately, "remove the record" appears as an **ambiguity question** from
  auto-formalization (semantic entropy): *"The phrase 'remove the record' could mean
  the record is gone entirely, or marked as deleted and retained for audit."*
- **Scope:** the analysis "analyzes your `requirements.md`", plus the user story. The
  docs say it "reasons across your full requirement set - not just each requirement in
  isolation". Nothing in the blog or the docs mentions other existing specs, steering
  files or the codebase as input.
- Domain facts ("background assertions") are sampled and kept by "a frequency
  threshold", and the blog says extracting implicit domain knowledge "needs more work
  in the future".

**What this changes.**

1. `delete_property` at 2/20 is **not a failure to reproduce Kiro's solver**. Kiro does
   not get this finding from the solver either. Our expected conflict {2,4} stays as a
   measure of "can the formal layer see it", but must be labelled that way.
2. The closest formal-side counterpart in Kiro is the ambiguity question. We flag an
   ambiguity on this spec in most default runs, but on rule 4 (soft deletion), not on
   rule 2 ("remove the record") where Kiro asks it.
3. What is missing to reproduce Kiro on this example is the **refinement stage**
   (built next: T4, E3).
4. The idea "choose each requirement's symbols without showing the other requirements"
   is **withdrawn**. It tried to force the solver to do refinement's job, and it would
   cost shared symbols, on which the solid findings depend.
5. Our `specs/delete_property/requirements.md` paraphrased the blog. It was replaced
   by the blog's own wording before E3 ("... SHALL remove the Property record from the
   Platform", "... SHALL implement soft deletion to retain Property records in the
   database for audit purposes while hiding them from the user interface").

---

## T4 — Wording of the review prompt (2026-11-17, probes)

**Question.** The review track (`refine.py`) is one LLM call that reads the text and
notes contradictions, wording problems and missing cases. How much does its prompt
matter?

**Setup.** Review only, temperature 0, 6 to 10 calls per spec on an otherwise idle
server. Counted: calls that report each expected conflict as a "contradiction".

| Prompt | delete {2,4} | order {2,3} | order {1,5} | login {3,5} | login {1,4} |
|---|---|---|---|---|---|
| v1: first definitions of the three kinds | 6/6 | 6/6 | 0/6 | 1/6 | 0/6 |
| v2: sharper definitions (**adopted**) | 10/10 | 10/10 | 0/10 | 10/10 | 0/10 |
| v3: v2 + answer in steps "goal, obstacles, notes" + "compare every pair" | 0/10 | 10/10 | 0/10 | 0/10 | 0/10 |
| v4: v2 + "compare every pair of requirements" | 10/10 | 10/10 | 0/10 | 10/10 | 0/10 |

- **v1 to v2.** v1 filed the login clashes under "wording" ("R3 does not exclude
  administrators"). v2 defines a contradiction as "can apply in the same situation and
  demand incompatible outcomes" and adds "any problem that involves a second
  requirement is a contradiction, not wording". v1 also called "prompt for
  confirmation" vague and proposed a modal dialog; v2 adds "do not ask for more detail
  than a tester needs", and that note disappeared. With v2 the note "D4 prescribes an
  implementation" appears in 10 of 10, as in the Kiro blog.
- **v3.** Making the model list goal and obstacles first (to get more "missing" notes)
  made it lose the contradictions. Dropped.
- **v4.** Asking for pairwise comparison changed nothing.

**Conclusion.** The review is sensitive to how the prompt is built, more than to its
instructions: a scaffold meant to help removed its best finding. No wording made it
find the two conflicts that need several conditions to line up (order {1,5},
login {1,4}); the solver finds those.

**Raw data.** Not saved (probe output only). The adopted prompt is stored in the E3 file.

---

## E3 — Two tracks: solver and review (2026-11-17)

**Question.** With the review added, how often is each expected conflict found, by
which track, and does the review raise false alarms?

**Setup.** As E2 (3 specs x 4 settings x 10 runs = 120 runs), each run now also
making one review call. The review does not depend on the settings, so per spec it is
simply repeated 40 times. `delete_property` in the blog's wording. Review prompt v2.

How often each expected conflict is found (40 runs per spec):

| Expected conflict | Solver, rules alone | Solver, with facts | Review | Either track |
|---|---|---|---|---|
| order {2,3}: backorder demanded and forbidden | 40/40 | 40/40 | 40/40 | 40/40 |
| order {1,5}: fulfil a canceled-and-refunded order | 40/40 | 40/40 | 0/40 | 40/40 |
| login {1,4}: correct password on a locked account | 35/40 | 38/40 | 0/40 | 38/40 |
| login {3,5}: lock at 5 failures, never lock administrators | 40/40 | 40/40 | 31/40 | 40/40 |
| delete_property {2,4}: remove the record, retain the record | 0/40 | 1/40 | 40/40 | 40/40 |

Unexpected conflicts: none from the solver and none from the review, in 120 runs.

What the review notes, per spec (runs out of 40):

| Spec | Notes |
|---|---|
| order | contradiction {2,3}: 40. One "missing" note: 40 (25 "cancellation is not validated", 15 "nothing handles unavailable inventory") |
| login | contradiction {3,5}: 31; in the other 9 runs the same clash is filed as "wording" of rule 3. "wording" of rule 1: 8, of rule 5: 7. One "missing" note: 39, nearly always "no way to unlock an account" |
| delete_property | contradiction {2,4}: 40. "wording" of rule 4 (prescribes an implementation): 40. No "missing" note |

**What it shows.**

1. **The two tracks are complementary.** The solver nearly never finds
   delete_property {2,4}; the review never finds order {1,5} or login {1,4}. Together
   they find every expected conflict in 198 of 200 cases.
2. **Why the solver misses {2,4}:** in 40 of 40 runs the read step describes the
   symbol of rule 2 as *"removed from the Platform's active data set"* or similar, a
   reading under which rule 2 agrees with rule 4. The review, reading the words, says
   "remove ... from the Platform" against "retain ... in the database".
3. **What the review misses** are clashes that need conditions of two rules to hold
   at once (a submitted order that is also canceled-and-refunded; a correct password
   on a locked account). That is the case-by-case reasoning the solver does.
4. **No false alarm from the review here**, but its labels move: the login clash is a
   "contradiction" in 31 runs and "wording" in 9. In the idle-server probes of T4 it
   was 10 of 10. Server load changes the answers (L10).
5. **Compared with Kiro's own refinement result** for delete_property (blog): Kiro
   reports the contradiction, "criterion 4 mixes what and how", a wrong EARS pattern in
   criterion 5, and adds three missing cases. Our review reports the first two in 40
   of 40 runs, and none of the others.
6. **The loop closes** (one run). Applying the review's proposals gives `refined.md`;
   speccheck on that file: all five rules accepted 8 of 8 (rule 4 was ambiguous 4/4
   before), no conflict, no ambiguity, one remaining wording note.

Formal-track side numbers of E3 (facts, gaps, ambiguity flags per setting):
[experiments/results/E3_refine.md](experiments/results/E3_refine.md).

**Raw data.** [experiments/results/E3_refine.json](experiments/results/E3_refine.json): every
formalization with its raw answers, every review, the four prompts.

### E3 offline — can facts that few samples state recover delete_property?

**Question.** The solver misses delete_property {2,4} because no fact links "removed"
and "retained". Do some of the 8 sampled fact lists state that link, below the
majority?

**Setup.** No GPU: the 30 delete_property runs of E3 that have 8 samples. First we
count, per run, how many of the 8 fact lists imply "a removed record is not retained".
Then `experiments/fact_threshold.py` redoes the vote with lower thresholds on all
three specs (90 runs).

| Fact lists (of 8) that imply "removed excludes retained" | 0 | 1 | 2 | 3 | 4 | 5 or more |
|---|---|---|---|---|---|---|
| Runs (27 have both symbols; 3 have no such pair) | 4 | 7 | 5 | 9 | 2 | 0 |

The opposite statement ("a removed record is still retained") appears in 1 list of 8,
in 4 runs. So a minority states the link, the rest are silent, and almost none
disagrees. A majority is never reached.

| Spec | Fact kept if implied by | Expected found | Runs with other conflicts | Facts kept per run |
|---|---|---|---|---|
| delete_property | at least 5 of 8 (default) | 0/30 | 0 | 0.2 |
| delete_property | at least 3 of 8 | 4/30 | 1 | 2.7 |
| delete_property | at least 2 of 8 | 4/30 | **10** | 6.9 |
| delete_property | at least 1 of 8 | 3/30 | 5 | 16.3 |
| order | at least 5 / 3 / 2 of 8 | 30/30 each | 0 | 3.5 / 5.4 / 5.8 |
| order | at least 1 of 8 | 30/30 | 4 | 6.9 |
| auth_openspec | any threshold | 28/30 | 0 | 0.3 to 1.3 |

**Conclusion.** Lowering the threshold is not a way out: the conflict is found in at
most 4 of 30 runs, and wrong conflicts appear in up to 10. (On our earlier paraphrase
of this spec, E2, the same thresholds looked harmless; the blog's wording gives more
symbols and more stray facts.) The majority rule stays. The formal check has no
answer to this spec yet.

Table: [experiments/results/E3_refine_threshold.md](experiments/results/E3_refine_threshold.md).

---

## D1 — Decision: the formal part only (2026-11-17)

The LLM review of the text ("refinement", T4, E3) stays in the code but is switched
off by default (`--review` turns it on). Reason, from the project owner: reading the
text with an LLM is what every tool does; this work is about the formal check. The
review results above remain as a comparison point. The default pipeline, the saved
outputs under `specs/` and the experiments are formal-only from here on.

---

## T5 — Translating a rule again without its private symbols (2026-11-17, probe)

**Question.** The solver misses `delete_property` because "removed" is a symbol that
only rule 2 uses, so nothing can clash with it. What does the model say if rule 2 has
to be written without that symbol?

**Setup.** After a normal formalization, every rule whose consequent uses a symbol
that no other rule uses is translated 8 more times with that symbol hidden. The
answers are clustered by meaning as usual; "none" = cannot be expressed. Three runs on
`delete_property`, two on `order` and `auth_openspec`. Development specs only.

| Rule (hidden symbol) | Result |
|---|---|
| delete_property rule 2 ("remove the Property record"; `property_record_removed`) | 7/8, 8/8, 7/8: `deletion_confirmed => (not property_record_retained_in_db)` |
| delete_property rule 1 ("prompt for confirmation") | 4/8, 6/8, 7/8: `deletion_initiated => deletion_confirmed`, which is **wrong** |
| delete_property rules 3 and 4 | 8/8 and 7/8 "cannot be expressed", which is right |
| order rule 4 ("refund all payments") | 8/8, twice: `order_canceled => order_canceled_and_refunded` |
| auth_openspec rule 1 in a run with a separate "access denied" symbol | 8/8: `... => (not access_denied)` |

**Conclusions.**

1. Asked this way, the model takes "remove the record" literally: not retained in the
   database. That is the reading under which rule 2 clashes with rule 4. When it chose
   the symbols (read step) it had described the same phrase charitably in 40 of 40
   runs (E3). The question decides the reading.
2. Shown every other symbol, the model also "explains" an outcome by an event of
   another rule ("the system prompts for confirmation" becomes "the owner confirms").
   So the step was built to show only the rule's own condition and the *outcomes* of
   the other rules.
3. It finds the same links the open question about domain facts finds only sometimes
   ("granted excludes denied").

This became step 5 of `formalize.py` ("links"): an agreed restatement (more than half
of the samples) is added as an assumed fact, add-only like the others. Measured in E5.

---

## E4 — Evaluation on specs the prompts have not seen (2026-11-17)

**Question.** All earlier numbers come from the three specs the prompts were developed
on. What are the rates on other specs, and how often does a clean spec get a false
alarm?

**Setup.** `eval/`: 6 small specs in new domains (library, parking, thermostat,
upload, booking, vending), 3 in Kiro EARS and 3 in OpenSpec format, written after the
prompts were fixed. Each has a clean version and versions with one defect planted by
rule (`experiments/make_eval.py`): a *direct* conflict (a blanket prohibition or the
opposite outcome on the same trigger), an *overlap* conflict (an exception whose
condition can hold together with an existing rule), and for 3 specs an *ambiguity*.
21 specs, 3 runs each, 5 symbol sets per run = 315 formalizations. 16 planted
conflicts (48 with repetitions), 6 clean specs (18 runs), 3 planted ambiguities (9).
Code before step 5 (no links). Scored offline under seven configurations.

| Configuration | Planted conflicts found | direct | overlap | Clean runs with a false alarm | Unexpected conflicts, all runs | Planted ambiguities found | Other ambiguity flags |
|---|---|---|---|---|---|---|---|
| 1 symbol set (default) | 35/48 | 15/21 | 20/27 | 0/18 | 2 | 1/9 | 10 |
| 1 symbol set, without assumed facts | 24/48 | 9/21 | 15/27 | 0/18 | 2 | 1/9 | 10 |
| 1 symbol set, pairs of rules only | 35/48 | 15/21 | 20/27 | 0/18 | 2 | 1/9 | 10 |
| 3 symbol sets, found with any | 42/48 | 18/21 | 24/27 | 2/18 | 5 | 3/9 | 22 |
| 3 symbol sets, found with most | 36/48 | 15/21 | 21/27 | 0/18 | 0 | 1/9 | 6 |
| 5 symbol sets, found with any | 45/48 | 18/21 | 27/27 | 2/18 | 5 | 5/9 | 26 |
| 5 symbol sets, found with most | 36/48 | 15/21 | 21/27 | 0/18 | 0 | 3/9 | 7 |

**What it shows.**

1. **Recall on unseen specs is 73% with the default settings** (35 of 48), against
   nearly 100% on the development specs (delete_property aside). The earlier numbers
   were optimistic, as expected.
2. **No false alarm on a clean spec** with one symbol set (0 of 18 runs). Two
   unexpected conflicts in the 45 runs with planted defects, both the same pair in
   `booking_overlap`.
3. **Assumed facts matter here: 50% without them, 73% with them.** On the development
   specs they hardly mattered. Unseen specs get more split symbols.
4. **Several symbol sets trade recall against false alarms, and the count separates
   them.** Reporting what any of 5 sets finds: 94% recall, but false alarms on 2 of 18
   clean runs. Reporting only what most sets find: 75% recall, no unexpected conflict
   at all. So "found with k of K" is a usable confidence.
5. **Triples of rules add nothing here.** No planted conflict needs three rules, and
   allowing triples produced no extra false alarm.
6. **Ambiguity detection is weak on planted ambiguities: 1 of 9** with one symbol
   set, while 10 other rules were flagged. "For 14 days" and the and/or scope were
   never flagged; "within 24 hours" once. The sampled translations mostly agree on one
   reading of a phrase we consider ambiguous.
7. **Consistent misses.** `parking_direct` (0/3: "keeps the barrier closed until an
   attendant opens it" against "opens the barrier") and `upload_direct` (0/3: "does
   not notify anyone" against "notifies the folder owner"; rule 6 is flagged ambiguous
   in 3 of 3 runs instead).

**Looking inside the cases** (read off the saved formal models; nothing was tuned):

| Case | What the formalization did |
|---|---|
| `upload_direct`, missed | Two symbols: `owner_notified` and `anyone_notified`, with no fact linking them. A split-symbol miss |
| `parking_direct`, missed | Rule 6 became `arrives => (not open or attendant_opens)`. That is faithful, and it leaves a way out (the attendant opens), so no forced situation is contradictory. Our planted "direct" conflict was not direct |
| `booking_overlap`, the 2 unexpected conflicts | "at least 24 hours" and "less than 24 hours" became two yes/no symbols that can both be true. A fact saying they exclude each other was kept, but facts are add-only, so it could not stop the false conflict |
| `vending_ambiguity`, `library_ambiguity`, not flagged | All 8 samples chose the same reading ("(credit or card) and in stock"; "exactly 14 days"). The model is sure where a human would ask |

Two things follow. A proven conflict whose situation the assumed facts call impossible
could be marked as doubtful (not removed: T1). And entropy over samples measures the
model's doubt, not the reader's. Both are observations made on the evaluation set, so
acting on them would use up the hold-out.

Per-spec table: [experiments/results/E4_eval.md](experiments/results/E4_eval.md).

**Raw data.** [experiments/results/E4_eval.json](experiments/results/E4_eval.json): all 315 formal
models with their raw answers, the expected findings, the prompts. Re-score:
`python -m experiments.evaluate --rescore experiments/results/E4_eval.json`.

**Hold-out rule.** The prompts must not be tuned on `eval/`. Step 5 (T5) was designed
on the development specs before E4's numbers were read.

---

## E5 — The same evaluation with links (2026-11-17)

**Question.** Step 5 ("links", T5) was built on the development specs. Does it help on
the unseen specs, and does it cause false alarms?

**Setup.** As E4, with step 5 switched on. Held-out set: 21 specs, 3 runs, 3 symbol
sets per run (189 formalizations). Development specs: 8 runs each, 1 symbol set. The
step was designed and fixed before any E4 or E5 number was read.

Held-out set, same counting as E4:

| Configuration | Planted conflicts found | direct | overlap | Clean runs with a false alarm | Unexpected conflicts, all runs | Planted ambiguities found | Other ambiguity flags |
|---|---|---|---|---|---|---|---|
| 1 symbol set (default) | **44/48** | 21/21 | 23/27 | 0/18 | 2 | 2/9 | 7 |
| 1 symbol set, without assumed facts | 27/48 | 10/21 | 17/27 | 0/18 | 2 | 2/9 | 7 |
| 1 symbol set, pairs of rules only | 44/48 | 21/21 | 23/27 | 0/18 | 2 | 2/9 | 7 |
| 3 symbol sets, found with any | 48/48 | 21/21 | 27/27 | 1/18 | 3 | 5/9 | 21 |
| 3 symbol sets, found with most | 43/48 | 20/21 | 23/27 | 0/18 | 0 | 0/9 | 7 |

Development specs (8 runs each, default configuration):

| Spec | Expected conflicts found | Unexpected |
|---|---|---|
| order | {1,5}: 8/8, {2,3}: 8/8 | none |
| auth_openspec | {1,4}: 8/8, {3,5}: 8/8 | none |
| delete_property | {2,4}: **8/8** (1/40 before, E3) | none |

**What it shows.**

1. **Links raise recall on unseen specs from 73% to 92%** with the default settings
   (35/48 in E4, 44/48 here), and the two specs E4 always missed are now always found
   (`parking_direct`, `upload_direct`: 0/3 to 3/3).
2. **No new false alarm.** Clean specs: still 0 of 18 runs. The same two unexpected
   conflicts as in E4 (`booking_overlap`, the two-symbol "24 hours" case).
3. **`delete_property` is now found by the solver: 8 of 8 runs**, as a conflict that
   depends on the link "what rule 2 demands: the record is no longer retained in the
   database" (8 of 8 samples each time). This is the Kiro blog's contradiction, which
   Kiro itself gets from its LLM refinement stage.
4. **Assumed facts (voted facts plus links) carry a large part of the result:** 27/48
   without them, 44/48 with them.
5. **Symbol sets:** with 3 sets, "found with any" reaches 48/48 at the price of one
   false alarm on a clean run; "found with most" has no unexpected conflict at all.
6. **Not every link is right.** In the development runs a wrong link appeared in 3 of
   8 `delete_property` runs ("confirmation message shown" taken for "confirmation
   prompt"). It caused no finding. 28 of the 63 held-out runs made at least one link.
7. **Ambiguity stays weak:** 2 of 9 planted ambiguities.

E4 and E5 are separate LLM runs of 63 each, so part of the 35-to-44 difference is run
noise; the two always-missed specs turning into always-found is not.

Tables: [experiments/results/E5_eval_links.md](experiments/results/E5_eval_links.md),
[experiments/results/E5_dev_links.md](experiments/results/E5_dev_links.md).

**Raw data.** `experiments/results/E5_eval_links.json`, `experiments/results/E5_dev_links.json`.

---

## Notes on the new formal features (2026-11-17)

- **Conflicts that need three rules** are now searched (unit-tested on a hand-written
  case). On the held-out set they changed nothing: no planted conflict needs three
  rules, and no false alarm came from triples.
- **Scenarios** (behaviours the rules allow or rule out, as in Kiro): the solver lists
  one candidate per rule or pair; an LLM judge scores how surprising each is; at most
  three are shown. On the order spec the one shown is "the order is fulfilled although
  it was never submitted". There is no ground truth for scenarios, so there is no
  rate. First try: a yes/no judge kept 5 of 5 candidates on `delete_property`; a 0 to
  3 score with a threshold of 2 and a cap of 3 replaced it.

---

## D2 — Decision: a second held-out set (2026-11-18)

Better ambiguity detection and the two repairs (doubtful conflicts, checked
links) were designed after reading the results of E4 and E5 on `eval/`. So
`eval/` became development data, and `eval2/` was written as a new held-out set
before any of the new parts was tried on it.

`eval2/`: 6 new domains (transfer, newsletter, discounts, exam, pharmacy,
rental), half Kiro EARS and half OpenSpec. 30 specs: 6 clean, 6 with a planted
direct conflict, 6 with a planted overlap conflict, 12 with a planted
ambiguity. The ambiguities are of four kinds, chosen so that both readings make
sense in the domain: a boundary ("within", "between", "after"), the scope of
"and"/"or", the scope of "only", the scope of "if". The expected answers are in
each `expected.json`; generator: `experiments/make_eval.py`.

---

## T6 — Building step 6 on development data (2026-11-18, probes)

**Question.** All 8 samples can agree on a wrong translation, and on a wrong
link. Does a different kind of question reveal it: Z3 picks a concrete
situation, and the LLM says what ONE requirement, read on its own, demands
there?

**Setup.** Development specs only (`specs/`, and `eval/`, now development
data). 3 runs per spec per round. Four rounds:

| Round | What was tried | What happened |
|---|---|---|
| 1 | Readings: "list other readings, or an empty list". Links: "is the rule broken in this situation?" | Almost every rule got an empty list: the model is sure there is only one reading. Every link was confirmed, wrong ones too: the situation shows the rule applying but not its demand being met, so "broken" is the natural answer |
| 2 | Readings: always propose two or three. Links: "can the rule be fully obeyed while these facts hold?" | The right `delete_property` link (removed means not kept in the database) was confirmed 8/8 in 3 of 3 runs; a wrong one ("confirmation message" taken for "confirmation prompt") was rejected 5 to 3. The login translation "reaches 5" = "exactly 5", agreed by all 8 samples, was contradicted 8 of 8 when asked about 6 attempts. But readings that borrow a condition from another rule ("fulfil the order only if it is not canceled") got split answers: false flags |
| 3 | Other readings must use only the translation's own symbols | Planted ambiguities: "on loan for 14 days" 2/2 (sampling had never caught it), "within 24 hours" 2/2 (by sampling), the and/or case 0/2. Login "reaches 5": 2/2. Clean specs: 3 flags in 12 runs, each with 6 of 8 answers for the translation. The wrong link above was confirmed 7 to 1 in one run |
| 4 | One rule for every assumption: more than half of the answers (was 7 of 8 for translations) | The 3 clean-run flags of round 3 would not have been raised |

The design was then frozen, and E6 and E7 ran on it.

**Raw data.** Not saved (probe output only).

---

## E6 — The old evaluation set with step 6 (2026-11-18)

**Setup.** `eval/` (development data since D2), 21 specs x 3 runs, one symbol
set. The same runs are scored with and without step 6.

| Configuration | Planted conflicts found | Clean runs with a false alarm | Unexpected conflicts | Planted ambiguities found | Ambiguity flags on clean specs |
|---|---|---|---|---|---|
| default (with step 6) | 41/48 | 0/18 | 1 | 5/9 | 1 |
| without step 6 | 41/48 | 0/18 | 1 | 2/9 | 0 |
| doubtful conflicts set aside | 39/48 | 0/18 | 0 | 5/9 | 1 |
| without assumed facts and links | 26/48 | 0/18 | 1 | 5/9 | 1 |

Conflicts marked doubtful: 6 in 63 runs. `booking_ambiguity` (3,4) in 3 runs (an
allowed consequence of the planted ambiguity); `booking_overlap` (3,4) once,
the false alarm of E4 and E5; `library_overlap` (1,6) twice, an expected
conflict: the facts say a book reserved for another member is not "available",
which is one reading of the spec.

E5 found 44/48 on the same specs with the same pipeline without step 6; E6
finds 41/48. Different LLM runs: the run-to-run spread is about 3 of 48.

**Raw data.** [experiments/results/E6_eval_step6.json](experiments/results/E6_eval_step6.json), table
[experiments/results/E6_eval_step6.md](experiments/results/E6_eval_step6.md).

---

## E7 — The held-out set `eval2/` (2026-11-18)

**Setup.** 30 specs x 3 runs = 90 runs, one symbol set. Code frozen after T6.
12 planted conflicts (36 with repetitions), 6 clean specs (18 runs), 12
planted ambiguities (36).

| Configuration | Planted conflicts found | direct | overlap | Clean runs with a false alarm | Unexpected conflicts | Planted ambiguities found | Ambiguity flags on clean specs | Other ambiguity flags |
|---|---|---|---|---|---|---|---|---|
| default (with step 6) | **31/36** | 14/18 | 17/18 | **0/18** | 3 | **17/36** | 9 | 57 |
| without step 6 | 32/36 | 15/18 | 17/18 | 0/18 | 6 | 13/36 | 6 | 40 |
| without link checks | 32/36 | 15/18 | 17/18 | 0/18 | 6 | 17/36 | 9 | 57 |
| doubtful conflicts set aside | 31/36 | 14/18 | 17/18 | 0/18 | 3 | 17/36 | 9 | 57 |
| without assumed facts and links | 18/36 | 6/18 | 12/18 | 0/18 | 0 | 17/36 | 9 | 57 |
| pairs of rules only | 31/36 | 14/18 | 17/18 | 0/18 | 3 | 17/36 | 9 | 57 |

Planted ambiguities found, by kind (default):

| Kind | Found |
|---|---|
| boundary: "within", "between" (2 specs), "after" | 7/12 |
| scope of "and" / "or" (3 specs) | 5/9 |
| scope of "only" (2 specs) | 3/6 |
| scope of "if" (3 specs) | 2/9 |

**What it shows.**

1. **Conflicts: 31 of 36 (86%), no false alarm on clean specs.** Missed:
   `pharmacy_direct` in 3 of 3 runs ("reject the request" against "prepare the
   refill" was never linked), and one run each of `newsletter_direct` and
   `rental_overlap`. Assumed facts and links carry much of it: 18 of 36 without.
2. **Questions find more ambiguities: 13 → 17 of 36,** at a price of 3 more
   flags on clean specs (6 → 9 in 18 runs). On E6: 2 → 5 of 9, clean flags 0 → 1.
   "If" and "only" scopes are the weak kinds.
3. **Link checks halve the unexpected conflicts (6 → 3)** and cost one planted
   conflict (32 → 31, one run of `newsletter_direct`). 15 of 60 links were
   rejected.
4. **The doubtful mark did not trigger once.** The pattern it targets (two
   symbols for complementary conditions) did not occur in E7. On E6, setting
   doubtful conflicts aside removes 1 unexpected conflict and loses 2 expected
   ones. Kept as a mark, not used as a filter.
5. **The 3 unexpected conflicts:** `newsletter_direct` (5,6) twice: a visitor
   signs up at the same moment a subscriber changes an address, and "send no
   email" meets "send a confirmation email". Two events at once: an artefact of
   the one-snapshot model. `pharmacy_overlap` (2,3) once.
6. **Many other ambiguity flags** (57, of which 40 come from sampling alone).
   Some may be real ambiguities nobody planted; there is no ground truth for them.

**Raw data.** [experiments/results/E7_eval2.json](experiments/results/E7_eval2.json), table
[experiments/results/E7_eval2.md](experiments/results/E7_eval2.md).

---

## D3 — Decision: a third held-out set (2026-11-18)

The results of E7 were read to design the next two changes (questions that show
both readings; a mark on conflicts that need two events at once). So `eval2/`
became development data, and `eval3/` was written first, as the new held-out
set: 6 new domains (helpdesk, doors, streaming, claims, gym, moderation), 24
specs. 6 clean, 6 with a planted conflict, 12 with a planted ambiguity: 3 of
each kind (boundary, "and"/"or", "only", "if"). Its clean specs contain, as real
specs do, events whose outcomes would clash if they happened at the same moment.

---

## T7 — Rebuilding the reading questions (2026-11-18, development data)

**Question.** In E7 the questions about readings found "if" and "only"
ambiguities rarely, and flagged clear rules. Can a different question do both
better?

**Setup.** `eval2/`: its 9 ambiguity specs with "if", "only", boundary and
and/or readings, 6 clean specs, `newsletter_direct`; 2 runs each (18 planted
ambiguities, 12 clean runs).

| Version | The question | Planted found | Flags, clean specs | Other flags |
|---|---|---|---|---|
| E7 (for comparison: 3 runs, same specs) | "What does the requirement say about this situation?" obeyed / broken / unclear | 11 of 27 | 9 in 18 runs | many |
| v2 | Both readings shown: "Do the words decide which is meant?" A / B / either, asked in both orders | 5 of 18 | 0 in 12 runs | 4 |
| v3 | "Could a careful developer take the words in the other reading?" yes / no | 9 of 18 | 12 in 12 runs | 32 |

Answers for the translation (of 8) against its strongest other reading, v2:

| | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|
| planted ambiguous rules | 1 | | 1 | 2 | 2 | 4 | 3 |
| all other rules | 1 | 1 | 2 | 3 | 9 | 35 | 73 |

The two groups overlap: asked to choose, the model sides with its own reading of
rules a reader would query almost as often as of clear ones. v3 overlaps the
other way: the model calls nearly every proposed reading defensible.

**Decision.** Keep v2. The threshold is a parameter of the scoring (`settle`):
by default a translation stands when it gets more than half of the answers
(the rule used everywhere else); the stricter "at least 7 of 8" is scored too.
When the words do not support the translation, the author is asked; an earlier
draft that silently replaced the translation was dropped.

Also seen: in 2 of 2 runs the read step put "only" inside a symbol name
(`issue_sent_to_active_subscribers_only`), although a new prompt line forbids
it. No other reading can be written over such a symbol.

**Raw data.** Not saved (probe output only).

---

## E8 — The held-out set `eval3/` (2026-11-18)

**Setup.** 24 specs x 3 runs = 72 runs, one symbol set, code frozen after T7. 7
planted conflicts (21 with repetitions), 6 clean specs (18 runs), 12 planted
ambiguities (36). A run on `eval2/` (E9) was started alongside and stopped to
give E8 the GPUs; it has no results.

| Configuration | Planted conflicts found | Clean runs with a false alarm | Unexpected conflicts | Planted ambiguities found | Ambiguity flags, clean specs | Other ambiguity flags |
|---|---|---|---|---|---|---|
| default, doubtful conflicts counted | 15/21 | 9/18 | 85 | 14/36 | 6 | 15 |
| **default, doubtful conflicts set aside** | **15/21** | **1/18** | **25** | 14/36 | 6 | 15 |
| without step 6 (sampling only), doubtful counted | 15/21 | 12/18 | 88 | 17/36 | 11 | 29 |
| without step 6, doubtful set aside | 15/21 | 4/18 | 28 | 17/36 | 11 | 29 |
| translation needs 7 of 8 answers | 15/21 | 9/18 | 85 | **21/36** | 11 | 36 |
| without assumed facts and links | 10/21 | 3/18 | 12 | 14/36 | 6 | 15 |

Planted ambiguities found, by kind (9 each):

| Kind | Sampling only | Questions, more than half (default) | Questions, 7 of 8 |
|---|---|---|---|
| boundary | 4 | 5 | 6 |
| "and" / "or" | 2 | 2 | 5 |
| "only" | 7 | 6 | 6 |
| "if" | 4 | 1 | 4 |
| all | 17 of 36 | 14 of 36 | 21 of 36 |

**What it shows.**

1. **The mark for two events at once works.** 48 conflicts got it, all of them
   false alarms; the facts mark added 12 more, also all false. No planted
   conflict was marked. Setting marked conflicts aside: false alarms on clean
   runs 9 → 1 of 18, unexpected conflicts 85 → 25, planted conflicts found
   unchanged (15 of 21).
2. **The 25 that remain** are all in `moderation`. "A comment receives its third
   report" was written as a counter, `(= comment_report_count 3)`, a state and
   not an event, so "a moderator approves a comment that has 3 reports" is a
   one-event situation, and the clash between "hide it" and "publish it" stands.
3. **Ambiguity: the questions are a dial, not a fix.** More than half
   (default): flags on clean specs 11 → 6 and other flags 29 → 15, but 14 instead
   of 17 planted ambiguities, and "if" falls from 4 to 1 of 9. At 7 of 8: 21 of
   36 found, the best so far, with as many clean-spec flags as sampling alone.
4. **"If" stays the hardest kind** (at best 4 of 9). "Only" is found well by
   sampling alone (7 of 9).
5. **Conflicts: 15 of 21 (71%)**, lower than on `eval2/` (31 of 36). Missed:
   `doors_overlap` in 6 of 6 ("unlocks all doors" against "keeps the door
   locked": two symbols, never linked).

**Raw data.** [experiments/results/E8_eval3.json](experiments/results/E8_eval3.json), table
[experiments/results/E8_eval3.md](experiments/results/E8_eval3.md).

---

## D4 — Decision: a fourth held-out set, and a caveat for E8 (2026-11-18)

**A fourth set.** The results of E8 were read to design steps 17 (events
written as states) and 18 (ambiguity beyond one model's judgment), so `eval3/`
became development data. `eval4/` was written first, before either step was
designed: 6 new domains (elevator, lockers, irrigation, attendance, printing,
delivery), 24 specs, laid out like `eval3/` (7 planted conflicts, 12 planted
ambiguities, 3 of each kind). On purpose, every spec has a counted event ("the
doors fail to close for the third time in a row"), the kind of event that E8
showed being written as a state.

**A caveat for E8.** The read prompt's example of a restriction kept out of a
symbol name ("not door_opened_only_for_staff, but door_opened and
person_is_staff") was added during T7, five minutes after `eval3/` was
written. `eval3/` has a doors spec whose planted ambiguity is an "only" case
("unlocks the door only for a valid badge"). That spec was found in 2 of 3
runs by sampling only, 3 of 3 by default, 3 of 3 at 7 of 8. Without it, the
"only" row of E8 would read 5 of 6, 3 of 6, 3 of 6. Whether the example helped
cannot be told from the data. Before E9 it is replaced by an example from no
evaluation domain.

---

## T8 — Events written as states, on development data (2026-11-18)

**Change (step 17).** Read prompt: something that happens gets an event symbol
also when the document counts it ("the fifth wrong password": the event, plus a
quantity for the count). Translation prompt: the symbol list marks the event
symbols, and a requirement that reacts to a happening has its event symbol in
the antecedent, also when a count says which time it is. Also: the read
prompt's restriction example moved from doors to lamps (D4).

**Setup.** `eval3/` (development data since D4), 72 runs as in E8 (T8). The
first wording of the translation sentence ended "also when a count or a state
is given as well"; it was then narrowed to counts and re-checked on helpdesk,
moderation, doors and the three development specs, 3 runs each (T8b).

| `eval3/` | E8 | T8 |
|---|---|---|
| Planted conflicts found | 15/21 | 13/21 |
| Clean runs with a false alarm, doubtful set aside | 1/18 | 0/18 |
| Unexpected conflicts, doubtful set aside | 25 | 2 |
| Unexpected conflicts, doubtful counted | 85 | 66 |
| Planted ambiguities: sampling only / default / 7 of 8 | 17 / 14 / 21 | 16 / 18 / 27 |
| Ambiguity flags on clean specs (default) | 6 | 5 |

**What it shows.**

1. **The event is there now.** Where the words describe a happening ("a
   comment receives its third report": clean, direct, ambiguity1), the read
   step made an event symbol in 9 of 9 runs (E8: 1 of 9), and the translation
   used it in 9 of 9 (E8: 0). The clashes with "a moderator approves" are now
   marked doubtful. The 2 left are in `moderation_ambiguity2`, "has been
   reported three times", worded as a state; a counter is a fair reading there.
2. **The first wording had a side effect.** "Also when ... a state is given"
   moved conditions into the antecedent: for "assign the ticket to an available
   agent", the reading `(and submitted agent_available) => assigned` rose from
   2 to 18 of 96 samples over the helpdesk specs, the rule scattered and was
   rejected in 2 of 3 `helpdesk_overlap` runs, and its planted conflict was
   lost. Narrowed to counts (T8b): `helpdesk_overlap` 3 of 3, moderation and
   doors as in T8, order 3 of 3 and login 3 of 3 for both conflicts.
3. **A regression found on the way, not caused by this step:
   `delete_property`.** D2/D4 is found in 2 of 4 (T8) and 1 of 3 (T8b) runs,
   against 8 of 8 in E5. The run saved before this step (E8-era prompts)
   already shows why: the read step now describes `property_deleted` as "the
   Property has been successfully deleted" (in E5: "the deletion process ...
   has been completed"), and D4 scatters. With that description the voted
   facts say, in 3 of 7 runs, that a deleted property is not retained; D4 then
   contradicts the facts on its own, and such a conflict is not reported (L8).
   The read-prompt changes of step 16 caused it; E8 could not show it, as it
   had no development specs.
4. **Ambiguity moved too** (default 14 → 18, at 7 of 8: 21 → 27). Development
   data only; the held-out run says more.

**Design frozen** after T8b, before E9 was started.

**Raw data.** `experiments/results/T8_eval3.json`, `T8_specs.json`, `T8b_subset.json`
(and `.md`).

---

## T9 — A second reader for ambiguity, on development data (2026-11-18)

**Change (step 18).** An optional formalize step 7: a second local model, of
another family, translates every rule 8 times with the prompt of step 2, and
Z3 compares each answer with the translation. The model is
`thelamapi/next-70b` (Llama architecture, 70B), which was already in the
cluster's model cache.

**Serving it took four starts.** Split over the two GPUs (tensor parallel),
NCCL failed ("unhandled cuda error"); one 8-bit copy per GPU then left too
little cache for an 8192-token window; an 8-bit cache needs bfloat16. What
works: 8-bit weights, 8-bit cache, bfloat16, a 6144-token window, one copy per
GPU (`experiments/slurm/serve_second.sbatch`). Its answers were added to the saved T8
runs (`eval3/`); 2803 of 2967 were usable formulas.

**Two rules for using it**, scored on the same runs:

| Rule | Planted ambiguities found: default / without step 6 / 7 of 8 | Flags on clean specs (default) | Other flags (default) |
|---|---|---|---|
| no second reader | 18 / 16 / 27 of 36 | 5 | 20 |
| ambiguous when the second model's majority reading differs | 20 / 16 / 27 | 9 | 30 |
| **ambiguous unless more than half of its answers mean the same** | **28 / 26 / 33** | 17 | 57 |

By kind, default, with the adopted rule: boundary 9 of 9, "if" 9 of 9, "only"
9 of 9, "and"/"or" 1 of 9 (without the second reader: 8, 3, 6, 1).

**Why the second rule.** On the planted ambiguous rules, the second model's 8
answers had no majority in 15 of 33 cases; on all other rules in 34 of 321.
It contradicted the translation outright in 6 of 33 and 17 of 321. Where the
words are ambiguous, the second model hesitates, and the first rule ignores
exactly that. The adopted rule is also the majority rule used for facts,
links and questions: the translation stands only if more than half of an
independent reader's answers mean the same. Its cost is many more flags.

**Design frozen** after T9, before any E9 score was read. E9's second-model
answers were collected with the code of the first rule; the judgement is
redone from the saved answers when they are scored.

**Raw data.** `experiments/results/T8_eval3.json` (now with the second model's
answers) and `.md`.

---

## E9 — The held-out set `eval4/` (2026-11-18)

**Setup.** 24 specs x 3 runs = 72 runs, one symbol set, with the frozen
designs of steps 17 (T8) and 18 (T9). 7 planted conflicts (21), 6 clean
specs (18 runs), 12 planted ambiguities (36). Qwen made the formal models;
the second model's answers were added afterwards (step 7, 8 per rule).

| Configuration | Planted conflicts found | Clean runs with a false alarm | Unexpected conflicts | Planted ambiguities found | Ambiguity flags, clean specs | Other ambiguity flags |
|---|---|---|---|---|---|---|
| default, doubtful conflicts counted | 21/21 | 6/18 | 29 | 14/36 | 7 | 22 |
| **default, doubtful conflicts set aside** | **21/21** | **0/18** | **1** | 14/36 | 7 | 22 |
| without step 6 (sampling only) | 21/21 | 6/18 | 27 | 19/36 | 12 | 44 |
| translation needs 7 of 8 answers | 21/21 | 6/18 | 29 | 16/36 | 18 | 62 |
| **second reader** | 21/21 | 6/18 | 29 | **30/36** | 21 | 80 |
| second reader, without step 6 | 21/21 | 6/18 | 27 | 29/36 | 22 | 91 |
| second reader, 7 of 8 answers | 21/21 | 6/18 | 29 | 30/36 | 28 | 104 |
| without assumed facts and links | 18/21 | 1/18 | 8 | 14/36 | 7 | 22 |

Planted ambiguities found, by kind (9 each):

| Kind | Sampling only | Default | 7 of 8 | Second reader |
|---|---|---|---|---|
| boundary | 2 | 3 | 3 | 6 |
| "and" / "or" | 4 | 4 | 6 | 6 |
| "only" | 9 | 5 | 5 | 9 |
| "if" | 4 | 2 | 2 | 9 |
| all | 19 of 36 | 14 of 36 | 16 of 36 | 30 of 36 |

**What it shows.**

1. **Conflicts: 21 of 21, and no false alarm once doubtful conflicts are set
   aside** (1 unexpected conflict in 72 runs: a wrong voted fact in
   `printing_overlap`). The two-event mark went on 28 unexpected conflicts and
   on 2 "allowed" ones (a fair consequence of a planted ambiguity, which needs
   two events at once), never on a planted conflict.
2. **Counted events: half fixed.** The counted-event rule of each spec has an
   event symbol in 33 of 69 runs: always for "enters a wrong pickup code for
   the third time", "jams for the third time", "fails to deliver an order for
   the second time"; never for "the doors fail to close for the third time in
   a row", "the soil sensor fails to answer for the third time in a row", "is
   recorded as late for the third time" (each became a counter alone, e.g.
   `(= door_close_failure_count 3)`). No false alarm came of it here, because
   those rules clash with no other rule in these specs; the fix is not shown
   to work for failures and for things the system records.
3. **The second reader nearly doubles what is found: 14 → 30 of 36**, "if"
   2 → 9 and "only" 5 → 9 of 9, as on the development data (T9: 28 of 36). It
   holds without step 6 too (29 of 36). The price: flags on clean specs 7 → 21
   in 18 runs, other flags 22 → 80. Over all rules, it did not confirm the
   translation of 25 of 33 planted ambiguous rules and of 64 of 333 others.
4. **"7 of 8" does not hold up.** 27 of 36 on the development data (T8), 16 of
   36 here, with more flags. The second reader is the better way to buy
   recall.
5. **Step 6 still costs recall** (sampling only 19, default 14), as in E8,
   while it halves the flags. "And"/"or" stays the weakest kind with the second
   reader (6 of 9).

**Raw data.** [experiments/results/E9_eval4.json](experiments/results/E9_eval4.json) (with the
second model's answers), table [experiments/results/E9_eval4.md](experiments/results/E9_eval4.md).

---

## D5 — Decision: a fifth held-out set (2026-11-18)

E9 was read, so `eval4/` became development data. `eval5/` was written next,
before any change for steps 19 (`delete_property`) and 20 (failures as events)
was made or tried; the causes were known from T8 and E9. 6 new domains (cards,
messages, hotel, backup, oven, polls), 24 specs: 6 planted conflicts, 12
planted ambiguities (3 of each kind). Unlike `eval4/`, four clean specs have a
counted failure whose outcome clashes with another event's ("a PIN check fails
for the third time": block the card; "the cardholder unblocks the card":
unblock it), so a failure written as a counter shows as a false alarm. Two
planted conflicts are "remove" against "keep" (messages, backup), the pattern
of `delete_property`. Prompt examples written after this avoid its domains.

---

## T10, T11 — `delete_property` and failures as events, on development data (2026-11-18)

**Where `delete_property` was lost (T8 runs, traced).** The shortest proof of
a clash in the failing runs was "D4 against the facts", without D2: voted
facts such as "a deleted property has its record removed" with "a removed
record is not retained", or "a deleted property is not retained", make D4
impossible to obey wherever it applies, so every conflict of D4 falls under
the one-rule filter (L8). In E5 these runs had no voted facts at all. The
votes do not tell the facts apart (the right one tied the wrong one at 5 of 8).

**Tried and dropped, offline on all saved runs.**

| Change | `delete_property` | `eval3/` (E8 runs), doubtful set aside |
|---|---|---|
| none | 3 of 7 | 25 unexpected, 1 of 18 clean runs with a false alarm |
| the one-rule filter uses only the facts of the proof | 3 of 7 | 37, 3 of 18 |
| set aside the facts that make a rule impossible to obey | 4 of 7 | 34, 3 of 18 |

**Adopted.** (1) Check 3 (step 6): a voted fact that makes a requirement
impossible to obey is put to the LLM with the requirement's words, "agrees /
contradicts / unclear", and left out when more than half say "contradicts".
On the three saved failing runs it rejected the wrong fact each time it was
worded plainly (8 of 8 answers), recovered the conflict in one run, but also
rejected a right fact in another, and kept a hedged wrong fact ("... as an
active record") 6 to 2 in the third. (2) A link is kept even when the voted
facts imply it, so it survives when check 3 rejects one of them.

**Failures as events.** Naming "an attempt fails" as a happening in the read
prompt (T10, `eval4/`) gave the event in only 2 of 12 runs for "the doors fail
to close for the third time" and for the soil sensor. It also made the read
step mark "the property is deleted" as an event in 8 of 8 runs, so the D2/D4
conflict needed "two events" and was marked doubtful in all 8 (found in 8 of
8, but 0 of 8 once doubtful conflicts are set aside). Adopted instead (T11):
the read step names, for each rule, the event it reacts to (its trigger), and
a conflict is doubtful when its clashing rules react to two different events.
Formal models without triggers keep the old test.

| T11: 19 development specs x 3 runs | |
|---|---|
| counted happening has its event (elevator, irrigation, moderation) | 12 of 12 each (T10: 2, 2, —) |
| "is recorded as late for the third time" (attendance) | 5 of 12 |
| planted conflicts found, doubtful counted / set aside | 25 / 25 of 27 |
| unexpected conflicts, doubtful set aside | 0 |
| clean runs with a false alarm, doubtful set aside | 0 of 12 |
| `delete_property`, order, login | 3/3, 3/3, 2/3 and 3/3 |

The test first used the triggers of the rule group that found the situation;
D3 ("when the property is deleted, show a message") is in such a group and
reacts to "deleted", which marked D2/D4 again. It now uses the triggers of the
rules that clash.

**Design frozen** after T11, before E10.

**Raw data.** `experiments/results/T10_specs.json`, `T10_eval4.json`,
`T10_check3_cases.json`, `T11_subset.json` (and `.md`).

---

## E10 — The held-out set `eval5/` (2026-11-18)

**Setup.** 24 specs x 3 runs = 72 runs, one symbol set, the frozen designs of
T10/T11 (triggers, check 3, links kept). 6 planted conflicts (18), 6 clean
specs (18 runs), 12 planted ambiguities (36). No second reader.

| Configuration | Planted conflicts found | Clean runs with a false alarm | Unexpected conflicts | Planted ambiguities found | Ambiguity flags, clean specs | Other ambiguity flags |
|---|---|---|---|---|---|---|
| default, doubtful conflicts counted | 14/18 | 11/18 | 41 | 15/36 | 0 | 7 |
| **default, doubtful conflicts set aside** | **11/18** | **0/18** | **0** | 15/36 | 0 | 7 |
| without step 6 (sampling only) | 14/18 | 15/18 | 61 | 20/36 | 2 | 19 |
| translation needs 7 of 8 answers | 14/18 | 11/18 | 41 | 20/36 | 9 | 33 |
| without assumed facts and links | 6/18 | 0/18 | 0 | 15/36 | 0 | 7 |

**What it shows.**

1. **Counted failures are events now: 72 of 72 runs.** In every spec, the
   counted-happening rule has an event symbol in its translation and as its
   trigger (E9: 33 of 69). Their clashes with another event (block / unblock
   a card, unprotected / protected, publish / hide results, stop / retry)
   are all marked: with doubtful conflicts set aside, 0 unexpected conflicts
   and 0 of 18 clean runs with a false alarm (41 and 11 of 18 counted).
2. **A new error: a state read as an event.** "WHEN a member is suspended THEN
   the system counts no vote of the member" got the trigger `member_suspended`
   in 3 of 3 runs, so the planted conflict with "WHEN a member casts a vote"
   needed "two events" and was marked doubtful. It is found when doubtful
   conflicts are counted (14 of 18), lost when they are set aside (11 of 18).
   The first planted conflict ever marked by the two-event test.
3. **"Remove" against "keep" was missed in `messages` (0 of 3).** "WHEN a
   member deletes a message THEN the system removes the message" against "the
   system keeps every message in the archive for five years": the link step
   restated "removes" as "not delivered", not as "not in the archive"; check 2
   rejected that link, and nothing else connects the two symbols. The same
   pattern in `backup` ("deletes the copy" against "keeps every backup copy")
   was found in 3 of 3.
4. **Check 3 never fired:** no voted facts made a requirement impossible to
   obey in these specs. Its effect is shown only on `delete_property` (T10).
5. **Ambiguity: as before** (15 of 36 by default, 20 by sampling only), with
   few flags on clean specs (0 by default).

**Raw data.** [experiments/results/E10_eval5.json](experiments/results/E10_eval5.json), table
[experiments/results/E10_eval5.md](experiments/results/E10_eval5.md).

---

## D6 — Decision: a sixth held-out set, and no new machinery for "remove" (2026-11-19)

**A sixth set.** E10 was read, so `eval5/` became development data. `eval6/`
was written next, before the change for step 21 (states read as events) was
made; its cause was known from E10. 6 new domains (charging, bikes, tickets,
warehouse, auctions, carwash), 24 specs, 6 planted conflicts, 12 planted
ambiguities (3 of each kind). Four planted conflicts pair a rule whose WHEN
part is a state ("WHEN the station is out of order", "WHEN the outside
temperature is below zero") with a rule that reacts to an event, so a state
read as an event shows as a planted conflict marked doubtful. One is "remove"
against "keep" again (auctions: "delete the listing" against "keep every
listing for seven years").

**No change for step 22.** In `messages_direct` (E10) the link step read
"removes the message" as "no longer delivered" (up to 7 of 8 answers), never
as "not in the archive". That is a reading the words allow: a chat can remove
a message from the channel and keep it in an archive. The Kiro blog asks the
author the same question about "remove the record". A repair would need more
LLM steps for a case where the words themselves are open, so it is left as a
known limit, and measured again in E11.

---

## T12 — A state written after WHEN, on development data (2026-11-19, dropped)

**Change tried.** Two sentences in the read prompt: a rule that reacts to a
state has no trigger "also when the document writes it after WHEN ("WHEN the
lamp is lit": the rule holds as long as the lamp is lit)", and "the lamp is
lit is a state, the lamp is switched on an event".

**Result** (`eval5/`, 72 runs; development specs, 12 runs). "WHEN a member is
suspended THEN the system counts no vote of the member" still got the trigger
`member_suspended` in 3 of 3 runs, so the planted conflict stayed marked
doubtful. Nothing else moved: counted failures kept their event in 72 of 72
runs; the development specs found 20 of 20 expected conflicts, none marked.

**Decision.** Dropped, and the prompt is back to the one of E10. "Is
suspended" can be read as the moment it happens as well as the state; a
further prompt change would be guessing. The conflict is still reported, with
the "doubtful" mark. E11 runs the design of E10 unchanged, on `eval6/`.

**Raw data.** `experiments/results/T12_specs.json`, `T12_eval5.json` (and `.md`).

---

## E11 — The held-out set `eval6/` (2026-11-19)

**Setup.** 24 specs x 3 runs = 72 runs, one symbol set, the design of E10
unchanged (T12 was dropped). 6 planted conflicts (18), 6 clean specs (18
runs), 12 planted ambiguities (36).

| Configuration | Planted conflicts found | Clean runs with a false alarm | Unexpected conflicts | Planted ambiguities found | Ambiguity flags, clean specs | Other ambiguity flags |
|---|---|---|---|---|---|---|
| default, doubtful conflicts counted | 15/18 | 8/18 | 25 | 19/36 | 2 | 14 |
| **default, doubtful conflicts set aside** | **15/18** | **0/18** | **0** | 19/36 | 2 | 14 |
| without step 6 (sampling only) | 15/18 | 9/18 | 33 | 16/36 | 5 | 22 |
| translation needs 7 of 8 answers | 15/18 | 8/18 | 25 | 30/36 | 12 | 43 |
| without assumed facts and links | 12/18 | 0/18 | 0 | 19/36 | 2 | 14 |

**What it shows.**

1. **States after WHEN are read as states.** The four planted conflicts that
   pair "WHEN the station is out of order", "WHEN the venue is at full
   capacity", "WHEN the warehouse is closed for a holiday", "WHEN the outside
   temperature is below zero" with an event got no trigger in 12 of 12 runs,
   and were found, unmarked, in 12 of 12. "WHEN a member is suspended" (E10)
   was the exception, not the rule.
2. **No false alarm once doubtful conflicts are set aside** (8 of 18 clean runs
   counted), and no planted conflict marked.
3. **All three misses are "remove" against "keep" again** (`auctions_direct`,
   0 of 3), for a second reason: "keep every listing for seven years" became
   a setting, `(= listing_retention_years 7)`, not a fact about the listing,
   and "delete the listing" could not be restated against it ("cannot be
   expressed" in 7 to 8 of 8 answers). In E10 the link took another reading of
   "remove"; here there was nothing to link to. Both come from the choice of
   symbols.

**Raw data.** [experiments/results/E11_eval6.json](experiments/results/E11_eval6.json), table
[experiments/results/E11_eval6.md](experiments/results/E11_eval6.md).

---

## D7 — Decision: a seventh held-out set (2026-11-19)

E11 was read, so `eval6/` became development data. `eval7/` was written next,
before the changes for steps 23 ("remove" against "keep") and 24 (fewer flags
from the second reader) were made; their causes were known from E10, E11 and
the saved second-reader runs. 6 new domains (photos, taxi, lab, canteen,
skipass, fleet), 24 specs, 6 planted conflicts, 12 planted ambiguities (3 of
each kind). Three planted conflicts are "remove" against "keep", each worded
differently ("erases the photo" / "keep every photo for two years", "disposes
of the sample" / "keep every tested sample in the freezer for ten years",
"deletes the pass" / "keep every pass for the whole season"). Two clean specs
remove one thing and keep another ("erases the photo" / "keeps the upload log
entry for one year"), which must not clash.

---

## T13 — Fewer flags from the second reader, offline (2026-11-19)

**What the flags on clean specs are.** Of the second reader's flags on clean
specs (T9 on `eval3/`, E9 on `eval4/`), about a third are not readings of the
words but a modelling detail: the two models differ only in whether the
event is written into the rule.

```
"WHEN a courier fails to deliver an order for the second time THEN ..."
main model     (and delivery_failed (= failed_delivery_count 2)) => ...
second model   (= failed_delivery_count 2) => ...
```

**Change (step 24).** The second model's answer is compared with the
translation only in the situations where the events that the translation's
condition requires (its antecedent implies them) happen. The two above then
mean the same. A first version assumed every event named in the condition,
also a negated one ("has **not** scanned the card"), and lost a planted
ambiguity; it was corrected before the numbers below.

| Saved runs, second reader on | Planted ambiguities found | Flags on clean specs | Other flags |
|---|---|---|---|
| `eval3/` (T9), before → after | 28 → 28 of 36 | 17 → 13 | 57 → 45 |
| `eval4/` (E9), before → after | 30 → 30 of 36 | 21 → 15 | 80 → 59 |

A lower threshold instead (flag when at most k of 8 answers confirm) only
trades one for the other: on `eval4/`, k = 2 gives 26 of 36 with 15 clean
flags, k = 4 (the rule) 30 with 21.

---

## T14 — "Remove" against "keep", on development data (2026-11-19, dropped)

**Change tried (step 23).** One read-prompt sentence: removing something and
keeping it are opposites about one fact ("delete the email" and "keep every
email for a year" are both about email_stored, plus the email's age).

**Result** (`messages_direct`, `backup_overlap`, `auctions_direct`, their
clean versions, and the development specs; 3 runs each). Still 0 of 3 for
messages and auctions, 3 of 3 for backup, as before. The keep rule was now
written as a stored state with an age, but its 8 translations scattered
(`(< listing_age_years 7) => listing_stored`, `(>= listing_age_years 7) =>
listing_stored`, `true => (and listing_stored ...)`), so it was rejected and
left out of the checks in 6 of 6 runs; the remove rule kept its own symbol
(`listing_deleted`, `message_removed`). No false alarm on the clean versions.

**Decision.** Dropped; the prompt is back to the one of E11. A repair would
have the LLM judge pairs of requirements against each other, which is the
review stage this project leaves out (D1). "Remove" against "keep" stays a
known limit, measured again in E12.

**Raw data.** `experiments/results/T14_subset.json` (and `.md`).

---

## E12 — The held-out set `eval7/` (2026-11-19)

**Setup.** 24 specs x 3 runs = 72 runs, one symbol set. Qwen's prompts as in
E11 (T14 dropped); the second reader's comparison of T13; the second model's
answers added afterwards. 6 planted conflicts (18), 6 clean specs (18 runs),
12 planted ambiguities (36).

| Configuration | Planted conflicts found | Clean runs with a false alarm | Unexpected conflicts | Planted ambiguities found | Ambiguity flags, clean specs | Other ambiguity flags |
|---|---|---|---|---|---|---|
| default, doubtful conflicts counted | 13/18 | 0/18 | 3 | 17/36 | 5 | 27 |
| **default, doubtful conflicts set aside** | **13/18** | **0/18** | **1** | 17/36 | 5 | 27 |
| without step 6 (sampling only) | 13/18 | 0/18 | 10 | 19/36 | 3 | 14 |
| translation needs 7 of 8 answers | 13/18 | 0/18 | 3 | 26/36 | 8 | 40 |
| **second reader** | 13/18 | 0/18 | 3 | **32/36** | 9 | 40 |
| second reader, 7 of 8 answers | 13/18 | 0/18 | 3 | 33/36 | 12 | 53 |
| without assumed facts and links | 3/18 | 0/18 | 0 | 17/36 | 5 | 27 |

By kind, default → second reader: boundary 6 → 9, "and"/"or" 2 → 5, "if" 1 → 9,
"only" 8 → 9 (of 9).

**What it shows.**

1. **"Remove" against "keep": 7 of 9.** Found in `lab` ("disposes of the
   sample" / "keep every tested sample in the freezer") and `skipass`
   ("deletes the pass" / "keep every pass for the whole season") in 3 of 3,
   in `photos` in 1 of 3, where "keep every photo for two years" became a
   setting, `(= photo_retention_years 2)`, as in E11.
2. **The other miss is two unlinked symbols** (`canteen_overlap`, 0 of 3):
   "take the price" (`payment_taken`) against "refuse all payments"
   (`payment_refused`), with no fact or link saying they exclude each other.
3. **No false alarm on clean specs**, also with doubtful conflicts counted;
   the two clean specs that remove one thing and keep another stayed clean.
   Facts and links carry the result: without them, 3 of 18.
4. **The second reader: 17 → 32 of 36**, "if" 1 → 9, with 9 flags on clean
   specs (5 without it). The comparison of T13 changed nothing here: scored
   with the old comparison, the same 32 of 36 and 9 flags. The pattern it
   removes (the event left out of a counted happening) does not occur in
   these specs.

**Raw data.** [experiments/results/E12_eval7.json](experiments/results/E12_eval7.json) (with
the second model's answers), table [experiments/results/E12_eval7.md](experiments/results/E12_eval7.md).

---

## T15 — Findings that depend on the reading of an ambiguous rule, offline (2026-11-20)

**What the report did not say.** An ambiguous rule is reported as a question to
the author, but the checks go on with its first reading, and the conflicts
and gaps found with it did not mention that. Example, `specs/auth_openspec`:

```
R3          "WHEN the number of failed attempts on an account reaches 5 THEN the system locks the account"
reading 1   (= failed_attempts_count 5)     used by the checks (1 of 7 answers of step 6)
reading 2   (>= failed_attempts_count 5)    6 of 7 answers
gaps        failed_attempts_count = 6, 7, 8 with no password submitted
            with reading 2, R3 applies in all three: they are gaps of reading 1 only
```

**Change (step 25).** After the checks, each ambiguous rule is tried once more
with its other reading, one rule at a time, the other rules as they are
(`checks._try_other_readings`, Z3 only). A conflict that is not found then,
and a gap in which a rule then applies, get `depends_on_reading`. The
ambiguity gets `other_reading`: the conflicts that are gone, the conflicts
that appear, the number of gaps covered. Ambiguities that change another
finding are listed first; the others say "changes no conflict and no gap".
Nothing is removed, no finding is added, no prompt was changed.

**Check.** What is found cannot change, so no held-out set is needed. E3 and
E7 to E12 were scored with the code before and after: the same tables, apart
from the new one below. 39 tests, 3 of them new.

**How often does the other reading matter?** Default configuration, first
symbol set, flags with two readings (a rejected rule has none). Each flag is
counted once, under the strongest change:

| Saved runs | Flags | Changes a conflict | Only a gap | Nothing |
|---|---|---|---|---|
| `eval2/` (E7) | 65 | 7 | 19 | 39 |
| `eval3/` (E8) | 24 | 2 | 3 | 19 |
| `eval4/` (E9) | 24 | 1 | 8 | 15 |
| `eval5/` (E10) | 18 | 0 | 8 | 10 |
| `eval6/` (E11) | 24 | 1 | 8 | 15 |
| `eval7/` (E12) | 31 | 4 | 2 | 25 |
| all | 186 | 15 | 48 | 123 |

| Flags on | Flags | Changes a conflict | Only a gap | Nothing |
|---|---|---|---|---|
| rules with a planted ambiguity | 71 | 1 | 17 | 53 |
| other rules | 115 | 14 | 31 | 70 |

- One flag in three (63 of 186) changes another finding. For the other two
  thirds the report now says that the choice changes nothing.
- 15 flags change a conflict, 14 of them on rules where nothing was planted.
  Such flags count as the price of ambiguity detection (research.md 4.1);
  in these 14 the question decides whether a conflict exists.
- A planted ambiguity almost never changes a conflict (1 of 71): the planted
  versions reword one rule and plant no conflict.

**Limits.** One rule at a time: a finding that needs the other reading of two
rules is not seen. The wording prompt of stage 3 is unchanged; the title and
the *Proven* lines carry the mark, and the model is given those lines, but
whether its paragraph mentions the mark was not checked (no run with the LLM).

**Three measurements made on the way.** They were made with one-off scripts on
the saved runs, to see where the project could improve. The first two can be
read off the saved tables; the scripts are not in the repository.

- *Runs of one spec mostly agree.* The "By spec" tables of E5 and E7 to E12
  (default configuration) hold 60 planted conflicts, each with 3 runs: 46 were
  found in all 3 runs, 7 in 2, 1 in 1, 6 in none. So the unit that varies is
  the planted conflict, not the run: "13 of 18" is 6 conflicts, 3 runs each.
- *Every gap on `eval7/` is "nothing is happening".* 140 gaps in 72 runs
  (first symbol set), at least one in every run, and in none of them an event
  symbol is true. Asking for gaps in which an event happens gives a gap in 6
  of the 18 clean runs (for example in `skipass`: a pass used at a second gate
  five minutes or more after the first).
- *The solver stage grows fast with the number of rules.* On k independent
  copies of the order spec's formal model: 5 rules 0.1 s, 10 rules 0.4 s, 20
  rules 4.8 s, 30 rules 24 s, 40 rules 60 s. All specs so far have 5 to 8 rules.

**Raw data.** The tables of E7 to E12 in `experiments/results/` were written
again with today's `evaluate.py` and now hold the table above for their set
(`python -m experiments.evaluate --rescore experiments/results/E12_eval7.json`).
Their counts did not change; those of E7 and E8 also show the rows and labels
that were added to `evaluate.py` after they were first written.

---

## D8 — Decision: an eighth set with planted gaps, a long spec, and step 26 (2026-11-20)

All seven sets have been read, and T15 showed two things to change: the gaps
say nothing (all 140 on `eval7/` are "nothing is happening"), and the solver
stage slows down fast with the number of rules. The order of work:

**1. The sets were written first** (commit `70c9ce5`, before any code of step 26).

- `eval8/`: six new domains (recycling, tolls, laundry, clinic, donations,
  meters), each clean, with one planted conflict (7 in all), two planted
  ambiguities (12 in all, 3 of each kind), and, new, a *gap* version: one of
  two complementary requirements is removed ("... AND the barcode is not on
  the deposit list" goes, "... AND the barcode is on the deposit list" stays).
- `size/`: one spec of 30 requirements (campsite), clean, with a planted
  conflict of each kind and a gap version. It is not part of the `eval8/` numbers.

**2. Then step 26, frozen with this entry, before any run on the new sets.**

- *Gaps once for each event.* For every event some rule reacts to (its
  trigger, or an event in its condition): is there a situation in which this
  event happens, no other event does, and no rule applies? At most one gap
  for each event, then one gap in which no event happens, marked. Without
  events to go by, the search is as before (plan.md 5.4).
- *Conflicts only among rules that share symbols*, directly or through other
  rules and the facts (`checks._families`). Rules without a common symbol
  cannot contradict each other.
- *The read step may answer with 8192 tokens* instead of 4096: it copies every
  requirement, so its answer grows with the document.

No prompt was changed.

**3. How a planted gap is scored, fixed before the run** (`evaluate.gap_scores`).
A planted gap names the requirement whose other case was removed. It is found
in a run when a reported gap is a situation in which the event of that
requirement happens (the trigger the read step named, or an event in its
condition). The same test on a clean spec, for the requirements whose two
cases are both there, counts a false alarm. Both searches, the old one and the
new one, are scored on the same runs.

**Checks on development data** (no LLM):

- The conflicts did not change: 1054 conflicts in the saved models of E5 and
  E7 to E12 (each model checked three ways: as it is, without facts, with
  pairs of rules only) have the same rules, the same marks and the same order
  before and after. In 10 of them another, equally valid set of facts is
  named, in 1 another example situation: Z3 returns a different proof when the
  questions before it differ.
- Gaps on the clean specs of `eval7/` (18 runs): 29 before, none with an
  event; 24 after, 6 with an event.
- Solver stage on k unrelated copies of the order spec: 40 rules 60 s before,
  2.3 s after; 80 rules 12.5 s. A document about one subject is one family,
  so there nothing is saved: the `size/` spec will show what that costs.
- 42 tests, 3 of them new.

---

## E13 — The held-out set `eval8/`, and the 30-requirement spec (2026-11-20)

**Setup.** The design of step 26, frozen in D8 (commit `81f6100`). `eval8/`: 30
spec versions, 3 runs each, 1 symbol set: 90 runs, none failed. `size/`: 4
versions of one 30-requirement spec, 3 runs each: 12 runs, none failed. One
server job of 31 minutes (the 90 runs took 16 minutes, the 12 long ones
together with T16 below 13 minutes). No second reader in this session.

### `eval8/`

| Configuration | Planted conflicts found | direct | overlap | Clean runs with a false alarm | Unexpected conflicts | Planted ambiguities found | Flags on clean specs | Other flags |
|---|---|---|---|---|---|---|---|---|
| default | 18/21 | 6/9 | 12/12 | 4/18 | 37 | 20/36 | 3 | 11 |
| doubtful conflicts set aside | 18/21 | 6/9 | 12/12 | 0/18 | 0 | 20/36 | 3 | 11 |
| without step 6 | 18/21 | 6/9 | 12/12 | 8/18 | 56 | 13/36 | 4 | 20 |
| translation needs 7 of 8 answers | 18/21 | 6/9 | 12/12 | 4/18 | 37 | 23/36 | 9 | 40 |
| without assumed facts and links | 9/21 | 3/9 | 6/12 | 1/18 | 7 | 20/36 | 3 | 11 |

**Conflicts.** 18 of 21, and with doubtful conflicts set aside not one
unexpected conflict in 90 runs. All 37 unexpected conflicts were marked
doubtful (in `tolls`, "open the barrier" when a driver pays against "close the
barrier" when a vehicle leaves: two events). The one planted conflict that was
missed, in 3 of 3 runs, is the "remove" against "keep" of this set:

```
C3   "WHEN a patient cancels an appointment, ... SHALL delete the appointment and free the slot."
     appointment_cancelled => (and appointment_deleted slot_freed)              accepted
C6   "THE Clinic System SHALL keep every appointment in the patient's record for five years."
     (< years_since_appointment 5) => appointment_record_retained               run 1
     true => (and appointment_in_record (<= years_since_appointment 5))         run 2
     true => (=> (< years_since_appointment 5) appointment_in_record)           run 3
     rejected in all three runs: its 8 translations scatter over what "for five years" is
```

C6 is reported, as a rule that has to be rewritten, but it takes no part in
the conflict search. "Remove" against "keep" is now found in 10 of 21 runs
(E10 to E13).

**Ambiguities.** 20 of 36 with 3 flags on clean specs. By kind: "if" 8 of 9,
"only" 8 of 9, "and"/"or" 3 of 9, a boundary 1 of 9 ("is 90 percent full",
"one hour before the slot starts", "has been unpaid for 30 days": the model
reads all three one way).

| | and/or | boundary | if | only |
|---|---|---|---|---|
| default | 3/9 | 1/9 | 8/9 | 8/9 |
| without step 6 (sampling only) | 0/9 | 2/9 | 2/9 | 9/9 |
| translation needs 7 of 8 answers | 5/9 | 1/9 | 9/9 | 8/9 |

**Gaps: the first numbers.** Both searches were scored on the same 90 runs:

| Gap search | Planted gaps found | Clean runs with a gap on a covered event | Gaps on clean specs, with an event | Gaps on clean specs, all |
|---|---|---|---|---|
| over all situations (as before step 26) | 0/18 | 0/18 | 0 | 52 |
| once for each event | 18/18 | 4/18 | 25 | 43 |

- The search over all situations finds none of the planted gaps: its three
  gaps are variations of "nothing is happening". Asked once for each event,
  all 18 are found.
- The 4 false alarms have one cause, the one that also gives doubtful
  conflicts: two symbols for complementary conditions. In `laundry` (3 of 3
  runs) "the slot is free" and "the slot is taken" became `slot_is_free` and
  `slot_is_taken`, and the gap is "a resident books a slot that is neither
  free nor taken"; in `donations` (1 of 3) the same with "the payment
  succeeds" and "the payment fails".
- The other 21 gaps with an event on clean specs are cases the specs really
  leave open. 12 are counted events ("a card payment is declined, and it is
  not the third time"). 3 are "the first day of a month begins, and the
  supporter has no monthly donation". 6 are cases a reviewer would ask about,
  which we had left out without noticing: cancelling a booking one hour or
  less before the slot (`laundry`), and scanning a voucher that was already
  used (`recycling`).

**Ambiguity flags and the other reading** (T15's table on this set): of 20
flags with two readings, none changes a conflict, 11 a gap (10 of them on
planted rules), 9 nothing. More flags change a gap than in T15, because gaps
with an event exist now.

### `size/`: one spec of 30 requirements

| | Result |
|---|---|
| read step | all 12 runs list the right number of requirements (30, 31 or 29), with 66 to 69 symbols, 18 of them events |
| planted conflicts | 6 of 6: the direct one from the rules alone, the overlap with an assumed fact |
| clean spec | no conflict in 3 of 3 runs with doubtful ones set aside (one doubtful conflict in each run) |
| planted gap | 3 of 3 (0 of 3 with the search over all situations) |
| gaps on the clean spec | only the one with no event (9 gaps with the old search) |
| ambiguity flags on the clean spec | 7 in 3 runs, rejected rules included |
| solver stage, for one model | 26 to 34 s with the code before step 26, 0.4 to 0.9 s after |

The speed-up was not expected for one document about one subject. The 30
requirements fall into 16 to 18 families: booking, the barrier, the power
posts, the showers and the bill hardly share a symbol. One spec in one domain
is thin evidence; a document whose rules all meet in a few symbols would
still take the 30 seconds.

### T16: the development specs, 3 runs each

`order`: both conflicts in 3 of 3. `delete_property`: the blog's conflict in 3
of 3. `auth_openspec`: 3 of 3 and 2 of 3. No unexpected conflict with doubtful
ones set aside.

### The wording of the new marks

The three saved formal models in `specs/` were worded again with the current
checks (two server jobs of two minutes each), and the reports in `specs/` are
now these.

- *"No event happens."* The title says "Gap (no event happens)", and the model
  writes the gap as before ("... when no order has been submitted, canceled,
  or refunded").
- *"Depends on the reading of R3"*, first try. The fact sheet said only "R3 is
  ambiguous, and with its other reading a requirement applies". The model
  mentioned the dependence but made up what the two readings are ("whether
  the lock is a one-time event or a persistent state").
- *Second try.* The fact sheet now quotes the other reading
  (`depends_on_reading` holds it for each rule). The model then names both
  readings correctly ("exactly 5" and "at least 5"). But it wrote the gap as
  if it were the ambiguity: the title became "Ambiguous Locking Threshold"
  and the paragraph ends with "Which did you mean?", which the prompt allows
  for ambiguities only.

One report, one sample. The wording prompt was not changed; a sentence for
this case is the obvious next thing to try, on the development specs.

**Raw data.** [experiments/results/E13_eval8.json](experiments/results/E13_eval8.json),
[E13_size.json](experiments/results/E13_size.json),
[T16_specs.json](experiments/results/T16_specs.json), each with its table (`.md`).
`eval8/` and `size/` have now been read: they are development data. The tables
of E7 to E12 were written again and now hold the gap table for their set; in
all of `eval3/` to `eval7/` the search over all situations returned no gap
with an event. T15's table in them now counts the gaps of the new search, so
a few flags moved from "nothing" to "only a gap".

---

## E14 — One spec of 100 requirements, with a longer read answer (2026-11-22)

**Question.** The read step copies every requirement and lists every symbol,
so its answer grows with the document. For 30 requirements it was 4,000 to
5,000 tokens, against a limit of 8192. Does a document of 100 requirements fit
with a higher limit, and what happens to the findings and the time?

**Setup.** `size2/` was written first (commit `0704e3d`): a ferry line of 100
requirements in four versions, clean, direct, overlap and gap; 20 events have
both of their cases written ("covered"). Then the design of step 27 (commit
`859e523`): the read answer may have 24576 tokens instead of 8192, and the LLM
client waits up to 30 minutes instead of 10. Nothing else changed since E13.
3 runs per version, 1 symbol set: 12 runs, none failed. Two servers with the
same model, vLLM 0.31.0 and flags: a cluster job with 2 GPUs (clean, direct)
and the workstation's GPUs 0 and 1 (overlap, gap). A second cluster job stayed
pending with `QOSGrpGRES`: the account may hold 2 GPUs at a time. The two
halves took 29 and 40 minutes; T17 ran on the workstation server from minute 12.

**The read answer.** A probe asked the read step for `ferry_clean` at
temperature 0, once with each limit:

| Limit | Finished | Answer tokens | Characters | Time |
|---|---|---|---|---|
| 8192 | no: cut off at the limit | 8192 | 28,999 | 141 s |
| 24576 | yes | 16,799 | 58,906 | 1,501 s |

- The prompt is 3,765 tokens, so prompt and answer take 20,564 of the server's
  32,768. The answer is about 170 tokens per requirement, more than the 150
  estimated from 30 requirements: the limit of 24576 holds about 140
  requirements, and the window about 150.
- With the old limit, every run on this spec fails: the answer is not valid
  JSON. With the new one, all 12 runs listed the right number of requirements
  (100, 101 or 99), with 203 to 207 symbols, 66 of them events.
- The long call took 25 minutes because the server was busy (E14's other half
  and T17): about 11 tokens a second, against 58 for the first call. The old
  client timeout of 10 minutes would have cut it and sent it again.

**Results.**

| | Result |
|---|---|
| planted conflicts | 6 of 6 (direct 3 of 3, overlap 3 of 3); without assumed facts and links 3 of 6 (overlap 0 of 3) |
| clean spec | a false alarm in 1 of 3 runs, not marked doubtful; the same conflict in 1 run of `ferry_direct` |
| planted gap | 3 of 3 (0 of 3 with the search over all situations) |
| gaps on the 20 covered events of the clean spec | none in 3 runs |
| other gaps with an event on the clean spec | 12 in 3 runs, cases the spec does leave open |
| rejected rules | F21 in 12 of 12 runs; 0 to 1 other rule per run |
| ambiguity flags | 4 on the clean spec in 3 runs, 24 on the other versions |
| solver stage, one model of 101 rules | 35 s (under 1 s for 30 requirements) |
| one full CLI run with the wording (`ferry_direct`) | 620 s, on the busy cluster server |

- *The false alarm.* F1 "WHEN a passenger requests a crossing AND seats are
  available ... reserve a seat" against F4 "WHEN a reserved seat has been
  unpaid for more than 30 minutes ... release the seat", with the assumed fact
  that a seat is not reserved and released at once. F4 was read as a state,
  with no trigger, so the two-event mark did not apply. With one snapshot and
  one `seat_reserved` for every seat, a new booking and an old unpaid one are
  the same seat: an artefact of time and of identity, not a defect.
- *F21 is rejected in every run.* "WHEN a booked vehicle has not checked in 30
  minutes before departure" scattered over `(<= minutes_before_departure 30)`,
  `(= ... 30)` and `(>= ... 30)`. The sentence is unclear (we wrote it), and
  the tool asks for it to be rewritten.
- *Other gaps.* "A customer enters a wrong password for the fourth time", "a
  group booking of 10 or fewer is paid", "a passenger without assistance or
  priority boarding arrives at the terminal": cases we left open.

**What does not scale yet.**

- *The second reader.* A translation prompt with the 206 symbols has 4,234
  tokens. The second model's server allows 6,144 for prompt and answer, and
  the answer may take 4,096, so every request would be refused. The answers
  themselves are about 60 tokens (61 in the probe): a lower answer limit for
  translations would make room.
- *The report.* A gap lists every other event as FALSE: about 70 lines per gap
  at this size, which buries the few facts that matter.
- *The solver stage* grows from under 1 s to 35 s for one model, and scoring
  the 12 runs under all configurations of `evaluate.py` took more than 10
  minutes on the laptop.

**Raw data.** [experiments/results/E14_size2.json](experiments/results/E14_size2.json)
(both halves in one file; `servers` says which ran where) and its table,
[E14_read_probe.json](experiments/results/E14_read_probe.json), and the full
CLI run in [experiments/examples/size2_ferry_direct](experiments/examples/size2_ferry_direct).

---

## T17 — The temperature of the samples: 0.3, 0.5 and 0.7 (2026-11-22)

**Question.** Every sample of the pipeline is drawn at 0.7: the 8
translations of a rule, the 8 fact lists, the 8 restatements of a link, the 8
answers to each question. 0.7 was only ever compared with 1.0 (E1). Is a
lower value better?

**Setup.** `eval8/` (development data), 3 runs per version, 1 symbol set, 90
runs per temperature, none failed; `evaluate.py --temperature` (commit
`5ca90d1`). The read step stays at temperature 0, so the symbols are drawn as
before. 0.5 and then 0.7 ran on the workstation server, 0.3 on a new cluster
job, all on the same day and with the same model and flags. E13 (two days
earlier, the same design for specs of this size) is a second run at 0.7, which
shows how much two runs at the same temperature differ. During T17 the middle
retry temperature of the read step went from 0.5 to 0.3; a retry only happens
when the first read fails, which T18 found for 0 of 204 specs.

| Temperature | Planted conflicts | Clean runs with a false alarm (doubtful set aside) | Unexpected conflicts (all doubtful) | Planted ambiguities | Flags on clean specs | Other flags | Planted gaps | False gaps on covered events |
|---|---|---|---|---|---|---|---|---|
| 0.3 | 18/21 | 0/18 | 40 | 13/36 | 2 | 15 | 18/18 | 5/18 |
| 0.5 | 18/21 | 0/18 | 41 | 14/36 | 3 | 15 | 18/18 | 3/18 |
| 0.7 | 18/21 | 0/18 | 37 | 14/36 | 4 | 18 | 18/18 | 4/18 |
| 0.7 (E13) | 18/21 | 0/18 | 37 | 20/36 | 3 | 11 | 18/18 | 4/18 |

The ablations, planted ambiguities found (flags on clean specs, other flags):

| Temperature | default | sampling only (without step 6) | translation needs 7 of 8 answers | without assumed facts and links: conflicts |
|---|---|---|---|---|
| 0.3 | 13/36 (2, 15) | 11/36 (1, 10) | 18/36 (5, 31) | 9/21 |
| 0.5 | 14/36 (3, 15) | 13/36 (3, 16) | 19/36 (4, 29) | 9/21 |
| 0.7 | 14/36 (4, 18) | 15/36 (3, 21) | 25/36 (13, 42) | 9/21 |
| 0.7 (E13) | 20/36 (3, 11) | 13/36 (4, 20) | 23/36 (9, 40) | 9/21 |

Planted ambiguities by kind, default configuration:

| Temperature | and/or | boundary | if | only |
|---|---|---|---|---|
| 0.3 | 1/9 | 1/9 | 8/9 | 3/9 |
| 0.5 | 1/9 | 0/9 | 7/9 | 6/9 |
| 0.7 | 0/9 | 1/9 | 5/9 | 8/9 |
| 0.7 (E13) | 3/9 | 1/9 | 8/9 | 8/9 |

**What it shows.**

1. *Conflicts and gaps do not depend on the temperature* between 0.3 and 0.7:
   18 of 21 planted conflicts, 18 of 18 planted gaps and no false alarm with
   doubtful ones set aside, at every value. As in E1, the symbols decide the
   conflicts, and they come from the read step at temperature 0. The facts and
   links matter as much at 0.3 as at 0.7 (9 of 21 without them, everywhere).
2. *For ambiguities, two runs at 0.7 differ more than the temperatures do:* 14
   and 20 of 36. Only two trends are larger than that noise. Ambiguities of
   "only" fall from 8 of 9 (both runs at 0.7) to 6 at 0.5 and 3 at 0.3: these
   are found when the 8 translations split, and at a low temperature they
   split less. With "translation needs 7 of 8 answers" the finds are 23 and
   25 at 0.7, 19 at 0.5 and 18 at 0.3, with fewer flags elsewhere (40 and 42
   against 29 and 31): the same trade of finds for flags as always.
3. *Flags on clean specs* are 2, 3 and 4 in 18 runs: fewer at 0.3, but by one
   or two flags, within the noise.

**Decision.** The temperature stays 0.7. A lower one gains nothing measurable
for conflicts, gaps or false alarms, and loses the ambiguities of "only".
Nothing is adopted, so no held-out set is needed.

**Raw data.** [experiments/results/T17_eval8_t03.json](experiments/results/T17_eval8_t03.json),
[T17_eval8_t05.json](experiments/results/T17_eval8_t05.json),
[T17_eval8_t07.json](experiments/results/T17_eval8_t07.json), each with its table.

---

## T18 — How often is the first read answer unusable? (2026-11-22, probe)

**Question.** The read step asks at temperature 0 and, if the answer is
unusable, asks again at 0.5 and then 0.9. The values date from the first
commit and were never measured. Are they ever used?

**Setup.** Every version of `eval/` to `eval8/` and the three development
specs, 204 in all, read once at temperature 0 on the cluster server. For an
unusable answer (no valid JSON, or symbols that `Vocabulary` refuses), 8 more
answers at 0.2, 0.3, 0.5 and 0.9 would be counted.

**Result.** The first answer was usable for all 204 specs, so no retry was
needed and the retry temperatures change nothing measured so far. The middle
one was set to 0.3 afterwards (a little more variety first, then a lot); no
experiment can show a difference. The retry may still matter for the extra
symbol sets, whose read step runs at 0.7, and for answers cut off at the limit.

**Raw data.** [experiments/results/T18_read_retries.json](experiments/results/T18_read_retries.json).

---

## T19 — How often is a sampled fact dropped before the vote? (2026-11-22, probe)

**Question.** The facts question (step 4) sees only the symbol list. A fact
whose formula does not parse, for example because it names a symbol that is
not in the list, is dropped silently before the vote. How often does that
happen, and does it change which facts are kept?

**Setup.** Every saved run from E4 to E14 (1,827 formal models, all made with
today's facts prompt): each sampled fact was parsed again with
`Vocabulary.parse`, and the vote of `_agreed_facts` was redone with the
missing outer parentheses added back. No GPU.

**Result.** Of 31,646 sampled facts, 1,719 (5.4%) were dropped. Hardly any
were dropped for an invented symbol:

| Why it was dropped | Facts | Example |
|---|---|---|
| outer parentheses missing | 1,091 (3.4%) | `>= consecutive_failure_count 0` |
| type error | 366 (1.2%) | `=` with one argument; a term that is not true or false |
| operator that SMT-LIB does not have | 196 (0.6%) | `!=`, `/=`, `eq`, `&` |
| name not in the list | 49 (0.2%) | `null` (21), `TRUE`; only 2 look like a real fact: `reserve_price`, `exit_gate_closed` |
| other syntax | 17 | `[]`, `(⇒ a b)` |

No invented name was used by more than half of one run's answers, so the
vote never lost a fact for want of a symbol. With the parentheses repaired,
the vote keeps 2,434 facts instead of 2,319, in 65 of the 1,827 models and
never fewer: 89 are bounds ("the delivery failure count is never negative"),
20 implications and 6 exclusions ("a bid cannot be both accepted and
rejected"). Whether that changes any finding was not measured. Repairing the
formula would be a design change, so it would need `eval9/` first.

Apart from the facts themselves: 6,499 of the 14,591 answers were empty lists,
which the prompt allows; 25 answers were not valid JSON; and 21 answers were
dropped whole because their facts contradict each other.

**Raw data.** [experiments/results/T19_fact_drops.json](experiments/results/T19_fact_drops.json).

---

## E15 — Held-out `eval9/`, with the parentheses repair of the facts vote (2026-11-23)

**Question.** T19 found that the most common reason a sampled fact is dropped
is a formula without its outer parentheses (`>= count 0`). The facts vote now
adds them back. Does that change any finding, on the saved runs and on specs
it was not built on?

**Setup.** `eval9/` was written and committed first (6fd8a23): six new domains
(level crossing, research grants, animal shelter, swimming pool, phone
top-up, kindergarten pick-up), the same design as `eval8/`, 30 versions. Then
the repair was committed (dd80bb1), with a configuration of `evaluate.py`
that scores the same runs as if the vote had not repaired anything (it keeps
only the facts the old vote keeps; step 6 still ran with all of them). 90 runs
(3 per version, 1 symbol set, temperature 0.7) on one cluster job, 2 GPUs,
18 minutes.

**Dev check first, no GPU.** On every saved run of `eval/` to `eval8/` and the
two long specs, the facts that the repaired vote adds were put into the
models (unchecked by step 6), and the runs scored again. One run of about
1,800 changed: in `upload_overlap` (E4) the vote now keeps "a file cannot be
both stored and rejected" (5 of 8 answers, 2 of them without parentheses),
and the run finds its 3 planted conflicts. Nothing was lost, no false alarm
and no ambiguity flag appeared.

**Results on `eval9/`.**

| Configuration | Planted conflicts | Clean runs with a false alarm | Unexpected conflicts | Planted ambiguities | Flags on clean specs |
|---|---|---|---|---|---|
| default | 18/18 | 5/18 | 17 | 18/36 | 1 |
| doubtful conflicts set aside | 18/18 | 2/18 | 5 | 18/36 | 1 |
| facts vote without the repair | 18/18 | 5/18 | 17 | 18/36 | 1 |
| without assumed facts and links | 11/18 | 1/18 | 1 | 18/36 | 1 |
| without step 6 | 17/18 | 5/18 | 17 | 16/36 | 1 |

- **The repair changed nothing here.** 88 of 1,651 sampled facts (5.3%) had
  no outer parentheses. The repair made the vote keep 17 more facts in 9 of
  90 runs, and all of them are bounds ("the number of late arrivals is never
  negative"). No conflict needs a bound, so every row is the same with and
  without it.
- **All 18 planted conflicts were found**, 9 direct and 9 overlap, in every
  run. Without facts and links, 11 of 18.
- **The 2 clean runs with a false alarm are a real conflict** that we wrote
  into `shelter_clean` by mistake. R3: when the adoption fee is paid, the
  animal is removed from the website. R4: an animal in the shelter for more
  than 90 days is featured on the home page. An animal adopted after 90 days
  falls under both. It was found in 2 of 3 runs through a link ("when the fee
  is paid, the animal is not featured on the home page"). It is counted as a
  false alarm, because the expected file was not changed after reading the
  results.
- **The doubtful ones** are `crossing_clean` (and the same pair in
  `crossing_gap` and the ambiguity versions): "a train approaches" lowers the
  barriers, "a train has passed" raises them, which clash only if both events
  happen at once. All were marked.
- **Ambiguities** 18 of 36: "only" 9 of 9, "if" 6 of 9, boundary 2 of 9,
  "and/or" 1 of 9. One flag on the clean specs.
- **Gaps**: the 6 planted gaps in 18 of 18 runs; a gap on a covered event in
  3 of 18 clean runs (E13: 4 of 18).

**Decision.** The repair stays. It never lost anything; on the saved runs it
recovered one planted conflict (3 runs), on `eval9/` it changed nothing.
`eval9/` is development data from now on; the next design needs `eval10/`.

**Raw data.** [experiments/results/E15_eval9.json](experiments/results/E15_eval9.json)
(with its table, E15_eval9.md), and the dev check
[experiments/results/E15_dev_rescore.json](experiments/results/E15_dev_rescore.json).

---

## T20 — Facts that say "one of the two", and a doubtful mark on gaps (2026-11-23, development)

**Question.** The false gaps of E13 and E15 come from two symbols for two
complementary conditions, `slot_is_free` and `slot_is_taken`. To Z3 a slot can
then be neither, so "a resident books a slot" has a situation no rule covers.
A voted fact `(or slot_is_free slot_is_taken)` rules that situation out. Can
such facts mark these gaps as doubtful, the way conflicts are marked?

**Change** (`eval10/` was written and committed first, 3f7b939):
- The facts prompt (step 4) gets one more typical case: "one of two things is
  always the case, because each is the opposite of the other (a switch is
  either on or off)".
- `find_gaps` gets the voted facts. For each event it first looks for a gap
  that the facts allow. If there is none, but there is one without the facts,
  that gap is still reported, with `doubted_by` (the facts that rule it out),
  and its title says "doubtful: the assumed facts say this situation cannot
  happen". A fact still never removes a gap.

**Setup.** `eval8/` and `eval9/` (90 runs each) and the three development
specs (9 runs): 3 runs per version, 1 symbol set, temperature 0.7, one cluster
job.

**Results.**

| | `eval8/` | `eval9/` |
|---|---|---|
| clean runs with a gap on a covered event | 5 of 18 | 3 of 18 |
| the same, doubtful gaps set aside | 3 of 18 | 3 of 18 |
| planted gaps | 17 of 18 | 18 of 18 |
| planted conflicts | 18 of 21 | 18 of 18 |
| clean runs with a false alarm (doubtful conflicts set aside) | 0 of 18 | 1 of 18 |
| planted ambiguities | 16 of 36 | 16 of 36 |

- The "one of the two" fact was voted in 2 of the 3 `laundry_clean` runs, and
  those two gaps were marked. In all 180 runs a fact of the form `(or ...)`
  was voted in 4 (laundry and tolls, all in `eval8/`); before the change, in
  none (E13, E15).
- Not marked: `donations` ("the payment succeeds" / "fails", 2 runs) and
  `topup` ("the payment is accepted" / "refused", 3 runs). The model never
  says that one of the two always holds. A payment can also be pending, so it
  is right not to.
- The planted gap missed in `meters_gap` is unrelated: the translation put
  the condition into the consequent.
- Development specs: 13 of 15 conflicts, as before (`auth_openspec` [1, 4]
  2 of 3, `delete_property` 2 of 3).

**Raw data.** [experiments/results/T20_eval8.json](experiments/results/T20_eval8.json),
T20_eval9.json and T20_specs.json, each with its table.

---

## E16 — Held-out `eval10/`, with the doubtful mark on gaps (2026-11-24)

**Question.** Does the design of T20 hold on specs it was not built on?

**Setup.** `eval10/` was written first (3f7b939): six new domains (baggage
drop, allotment gardens, car inspection, hospital visitors, fuel station,
passport office), the same design as `eval9/`, 30 versions. Three of them
have a pair of complementary conditions in two words: "within the weight
limit" / "overweight", "passes" / "fails", "still valid" / "expired". Then
the design was frozen (defbdef). 90 runs (3 per version, 1 symbol set,
temperature 0.7) on one cluster job, 2 GPUs, 17 minutes.

**Results on `eval10/`.**

| Configuration | Planted conflicts | Clean runs with a false alarm | Unexpected conflicts | Planted ambiguities | Flags on clean specs |
|---|---|---|---|---|---|
| default | 18/18 | 0/18 | 0 | 7/36 | 1 |
| doubtful conflicts set aside | 18/18 | 0/18 | 0 | 7/36 | 1 |
| without assumed facts and links | 15/18 | 0/18 | 0 | 7/36 | 1 |
| without step 6 | 18/18 | 0/18 | 0 | 10/36 | 1 |

Gaps: the 6 planted gaps in 18 of 18 runs; a gap on a covered event in 5 of
18 clean runs, and still 5 with doubtful gaps set aside.

- **All 18 planted conflicts were found**, in every run, and no other
  conflict was reported on any version, even counting doubtful ones. This is
  the first held-out set without one.
- **The mark set aside none of the 5 false gaps.** In `baggage_clean` (2 of 3
  runs) the vote kept only "not both",
  `(=> bag_within_weight_limit (not bag_overweight))`. In `inspection_clean`
  (3 of 3 runs) no fact about `test_passed` and `test_failed` was voted at
  all. No `(or ...)` fact was voted in any of the 90 runs. `passports` gave no
  false gap.
- **Ambiguities 7 of 36, the fewest of any held-out set** (14 to 20 before):
  "if" 0 of 9, "and/or" 1 of 9, boundary 1 of 9, "only" 5 of 9. Sampling
  alone, which does not see the facts, found 10 of 36, with "if" also 0 of 9:
  the 8 translations agreed on those rules. So it is the set, not the change,
  which added no new kind of fact here.

**Decision.** The design stays: conflicts, false alarms and planted gaps are as
good as before or better. It does not solve the false gaps: of 54 clean runs
in T20 and E16, 13 had a false gap and 2 were marked. The model rarely says
that two conditions cover every case, and for some pairs (a payment can be
pending) it is right not to. This is recorded as a known limit and not tried
again. `eval10/` is development data from now on; the next design needs
`eval11/`.

**Raw data.** [experiments/results/E16_eval10.json](experiments/results/E16_eval10.json)
(with its table, E16_eval10.md).

---

## T21 — The check of an OpenSpec change, on development data (2026-11-24)

**Question.** Kiro, as documented, reads one requirements document. In an
OpenSpec project the specs say what the system does today
(`openspec/specs/<capability>/spec.md`), and new work arrives as a change that
holds only the difference (`openspec/changes/<name>/specs/.../spec.md`, with
`## ADDED`, `## MODIFIED`, `## REMOVED` and `## RENAMED Requirements`). Can
the pipeline say what a change breaks in the specs that exist, without being
changed itself?

**Design** (plan.md 5.10; the held-out set `eval11/` was written first,
f6d97ce):

1. Our code (`speccheck/change.py`) applies the change to the specs, matching
   requirements by name, and writes one document. In it every scenario header
   gets a label: `#### Scenario R4: Locked account`.
2. The merged document is formalized and checked like any spec. The prompts,
   `formalize.py` and `checks.py` are untouched. The read prompt already says
   "Use the document's own label as id", so the rules come back with the
   labels as ids, and our code knows which rules the change added or modified.
3. Our code keeps the findings that involve the change: a conflict, a
   scenario or an ambiguity with an added or modified rule, and a gap for an
   event that such a rule reacts to. If a label does not come back, the tool
   stops.

**Setup.** There were no specs with changes, so development data was made
from sets that had been read. `make_eval.py change_dev` turns the six
OpenSpec-format specs of `eval9/` and `eval10/` into projects: the clean spec
is what exists, and each planted version becomes a change (a MODIFIED
requirement). That gives 22 cases: 4 with a conflict, 12 with an ambiguity, 6
with a gap; two versions that add a requirement without a scenario were left
out. The login spec was laid out by hand as a project, `specs/auth_change`:
four scenarios exist, and the change adds "administrators are never locked
out". 3 runs each, 1 symbol set, temperature 0.7; with the three development
specs and one report, one cluster job of 19 minutes.

**Results.**

- **The labels came back in 69 of 69 runs**, and the read step made no rule
  without a label (the SHALL sentence under a requirement's header was never
  taken for a rule).
- **`change_dev/`:** planted conflicts 12 of 12 (3 of 12 without assumed facts
  and links), planted gaps 18 of 18, planted ambiguities 13 of 36.
- **`specs/auth_change`:** the conflict between R3 (lock at 5 failed
  attempts) and the added R5 in 3 of 3 runs. The conflict between R1 and R4,
  which the spec had before the change, was found in 3 of 3 and left out in 3
  of 3.
- **2 other conflicts about a change**, both in `shelter_gap`: the real
  conflict of `shelter_clean` (E15). One of its two scenarios belongs to the
  requirement that the change rewrites, so it counts as changed although its
  text is the same.
- **45 gaps about a change in 66 runs**, 18 of them planted. The others are
  cases that the rewritten requirement does leave open: a counted event ("for
  the second time") at another count, or a condition that a reworded scenario
  added.
- The three development specs gave 15 of 15 conflicts, as expected: no prompt
  changed.

**Decision.** Frozen as built (1e5a59d). Noted and not changed: every
scenario of a modified requirement counts as changed, also one whose text
stayed the same.

**Raw data.** [experiments/results/T21_change_dev.json](experiments/results/T21_change_dev.json)
and T21_specs.json, each with its table; the saved run of the example is in
`specs/auth_change/`.

---

## E17 — Held-out `eval11/`: the check of an OpenSpec change (2026-11-24)

**Question.** Does the change check of T21 hold on projects it was not built
on?

**Setup.** `eval11/` was written first (f6d97ce) and the design frozen in
1e5a59d. The set has six OpenSpec projects in new domains (museum, coworking
space, marina, cinema, conference, food bank). Each has two or three spec
files with six existing scenarios, in OpenSpec's own format: a SHALL sentence
under each requirement, and scenarios with WHEN / THEN bullets. Each project
comes with five changes:

| Version | The change | Must report |
|---|---|---|
| `clean` | adds a requirement with both of its cases (3 of the 6 also remove an unrelated requirement; 1 puts it into a new spec file) | nothing about the change |
| `direct` (3), `overlap` (3) | adds a requirement that clashes with an existing scenario | that conflict |
| `modified` | rewrites a requirement so that it clashes with a scenario in another spec file | that conflict |
| `gap` | adds a requirement that covers one of two cases | a gap for its event |
| `narrowed` | rewrites a requirement and drops one of its two complementary scenarios | a gap for its event |

The planted conflicts negate an existing outcome in its own words ("opens the
gate" / "does not open the gate"), on purpose: the set tests the merge and
the selection of findings, not the choice of symbols. 90 runs (3 per case, 1
symbol set, temperature 0.7) on one cluster job, 2 GPUs, 22 minutes.

**Results.** Only findings about the change count, as in the tool's report.

| Configuration | Planted conflicts | direct | overlap | modified | Clean changes with a conflict about the change | Other conflicts about the change |
|---|---|---|---|---|---|---|
| default | 36/36 | 9/9 | 9/9 | 18/18 | 0/18 | 0 |
| doubtful conflicts set aside | 33/36 | 9/9 | 9/9 | 15/18 | 0/18 | 0 |
| without assumed facts and links | 33/36 | 9/9 | 9/9 | 15/18 | 0/18 | 0 |

Planted gaps: 36 of 36 (`gap` 18 of 18, `narrowed` 18 of 18). Clean changes
with a gap on a covered event: 0 of 18.

- **The labels came back in 90 of 90 runs**, and no rule without a label was
  made.
- **Everything shown was planted.** The 90 reports would show 72 findings, 36
  conflicts and 36 gaps, and all 72 are the planted ones. 174 findings were
  left out: 90 gaps in which no event happens, 81 gaps on events of existing
  rules, and 3 ambiguities of existing rules. No conflict among existing
  rules was found.
- **3 planted conflicts are marked doubtful**, all in `cinema_modified`:
  "WHEN the projector of a hall is out of order" was read as an event,
  `projector_fault`, in 3 of 3 runs. The clash with "a customer asks for a
  seat" then seems to need two events at once. This is the limit seen in E10
  (a state read as an event). The same conflict is the only one that needs an
  assumed fact.
- **No ambiguity was flagged on a rule of a change.** None was planted.

**What this does not show.**
- The conflicts were worded to be found. What the earlier sets measure about
  the choice of symbols ("remove" against "keep") applies to changes as well.
- A gap opened by a REMOVED requirement is not attributed to the change. The
  set has no such case.
- The projects are small and written by us. No real OpenSpec project was
  tried.

**Decision.** The check stays as built. `eval11/` is development data from
now on; the next design needs `eval12/`.

**Raw data.** [experiments/results/E17_eval11.json](experiments/results/E17_eval11.json)
(with its table, E17_eval11.md).

---

## T22 — What the missed conflicts look like, and a question about pairs of outcomes (2026-11-24, development)

**Question.** Which planted conflicts are still missed, and why?

**The misses, from the saved runs (no GPU).** The eight held-out tests E8 to
E16 (`eval3/` to `eval10/`) planted 51 conflicts, 153 with their 3 runs each.
129 were found, 3 were found but marked doubtful, and 21 were missed:

| Cause | Runs | Where |
|---|---|---|
| The two rules demand opposite things with two different symbols, and no assumed fact connects them | 13 | `doors` 6 (`(not door_unlocked)` / `all_doors_unlocked`), `canteen` 3 (`payment_taken` / `payment_refused`), `messages` 3 (`message_removed` / `message_in_archive`), `oven` 1 (`heating_paused` / `heating_at_program_temp`) |
| "Keep for N years" became only a number | 5 | `auctions` 3, `photos` 2: `(= listing_retention_years 7)` against `listing_deleted` |
| The "keep" rule was rejected: its 8 translations disagreed | 3 | `clinic` |

In 13 of the 21 the same thing is missing: one piece of common sense, such as
"a payment cannot be taken and refused at once". The facts question of step 4
is open ("list the facts that connect these symbols") and often does not
mention the pair that matters; 45% of its answers are an empty list (T19).

**Design: probe check 4** (`probe.outcomes`; `eval12/` was written first,
19ecb49). The existing prompts do not change.

1. Our code and Z3 pick the pairs of rules to ask about: both rules can apply
   in one situation that the facts allow; they do not react to two different
   events; what they demand shares no symbol and is not already excluded by a
   fact; and what each demands is one definite state of its symbols.
2. The model is asked 8 times about the two outcomes alone, shown as facts
   with their descriptions, without the requirement texts: "Statement A:
   TRUE: payment_taken (...). Statement B: TRUE: payment_refused (...). Can A
   and B both hold in the same snapshot?" It answers possible, impossible or
   unclear.
3. If more than half of the answers say impossible, our code adds the assumed
   fact `(not (and payment_taken payment_refused))`, with the model's
   sentence and its support.
4. Z3 proves the conflict as before; the report says "if the assumed facts
   hold" and quotes the fact.

At most 40 pairs are asked about. The six-rule specs have 2 to 5; the specs
of 30 and 100 requirements have several hundred candidates, so there the
check covers only the first 40.

**Setup.** The check comes last in step 6 and needs only the formal model.
So it was run on the saved formal models of E8 to E16 (`evaluate.py --rescore
... --outcomes-base-url`), which gives a before and an after on the same 630
runs. Each `T22_<set>.json` holds only what the check added and names the
runs it belongs to. The development specs got a full run. One cluster job,
26 minutes.

**Results on `eval3/` to `eval10/`.** 1,434 pairs were asked about, 2.3 per
run, and 130 of them (9%) were called impossible by a majority.

| | Without the check | With it |
|---|---|---|
| planted conflicts found | 132 of 153 | 145 of 153 |
| the same, doubtful ones set aside | 129 of 153 | 142 of 153 |
| clean runs with a conflict that was not planted, doubtful ones set aside | 3 of 144 | 13 of 144 |
| conflicts that were not planted, all versions, doubtful ones set aside | 32 | 88 |

- **Recovered, 13 of the 21 misses:** `doors` 6 of 6, `canteen` 3 of 3,
  `photos` 2 of 2 ("the photo is erased" against "the retention period is 2
  years" was called impossible), `messages` 1 of 3, `oven` 1 of 1. Not
  recovered: `auctions` 3, `messages` 2, `clinic` 3.
- **The 56 added conflicts that were not planted**, by kind:

  | Kind | Conflicts | Example |
  |---|---|---|
  | the planted rule against a third rule | 20 | "refuse all payments" also clashes with "add the top-up to the balance" (`canteen`) |
  | two original rules, in a version with a planted defect | 14 | the same pairs as on the clean specs below |
  | two rules of a clean spec | 13 | "start the selected program" against "stop all brushes" when the emergency button is pressed (`carwash`, 6); "move to the calling floor" against "take the elevator out of service" (`elevator`, 3); `claims` 2, `irrigation` 1, `shelter` 1 |
  | involves the rule with the planted ambiguity | 9 | `claims`, `shelter` |

- **On the clean specs** the 10 new runs are 7 runs in which two rules really
  can apply together and nothing says which one wins (`carwash`, `elevator`,
  `irrigation`), 1 more run of the real conflict of `shelter_clean` (E15),
  and 2 runs of `claims_clean` that are an artefact: "reject the claim"
  (damage not covered) against "pay the claim" (a registered claim under
  1000 euros), where nothing says that a registered claim is a covered one.
  The scoring counts all 10 as false alarms.
- **The development specs** are unchanged: 15 of 15 conflicts, the conflict
  of `auth_change` in 3 of 3 runs, no other conflict.

**Raw data.** [experiments/results/T22_eval3.json](experiments/results/T22_eval3.json)
to T22_eval10.json (the answers to every question; each with its table,
which has rows with and without the check) and T22_specs.json.

---

## E18 — Held-out `eval12/`: the questions about pairs of outcomes (2026-11-24)

**Question.** Does check 4 of T22 find conflicts worded in other words, on
specs it was not built on, and what does it cost?

**Setup.** `eval12/` was written first (19ecb49) and the design frozen in
13f81a9. Six new domains (hospital beds, timesheets, aquarium, theatre
cloakroom, wind turbine, payroll), 36 versions: each spec has a clean, a
direct, an overlap, two ambiguity and a gap version. All 12 planted conflicts
say the opposite outcome in other words ("switch the heater on" / "cut the
power to the heater"); two are retention periods ("delete the payslips" /
"keep every payslip for ten years"). 108 runs (3 per version, 1 symbol set,
temperature 0.7) on one cluster job, 2 GPUs, 24 minutes. "Without the check"
is the same runs scored without the facts that check 4 added.

**Results on `eval12/`.**

| | Without the check | With it |
|---|---|---|
| planted conflicts found | 27 of 36 | 34 of 36 |
| direct (the same condition, the opposite outcome) | 9 of 18 | 16 of 18 |
| overlap (another condition, the opposite outcome) | 18 of 18 | 18 of 18 |
| clean runs with a conflict that was not planted | 0 of 18 | 3 of 18 |
| conflicts that were not planted, all versions | 1 | 28 |
| planted ambiguities found | 16 of 36 | 16 of 36 |
| planted gaps found | 17 of 18 | 17 of 18 |
| clean runs with a gap on a covered event | 0 of 18 | 0 of 18 |

410 pairs were asked about, 3.8 per run, and 58 (14%) were called impossible.

- **Gained, 7 of the 9 misses:** `beds_direct` 3 of 3 ("release the bed" /
  "hold the bed for 24 hours": `bed_released` and `bed_held`, 8 of 8 answers
  impossible), `cloakroom_direct` 3 of 3 (a retention period: "delete the
  token record" / "keep every token record for two years", which became
  `token_record_deleted` and `token_record_retained`), `payroll_direct` 1 of
  3.
- **Still missed, 2 runs of `payroll_direct`.** "Keep every payslip for ten
  years" became the number `(= payslip_retention_years 10)`: one run called
  it impossible together with "the payslips are deleted" (8 of 8, found),
  one split 4 to 4 (missed). In the third the rule became "a payslip younger
  than ten years is retained", which is not one definite state, so the pair
  was not asked about.
- **The overlap conflicts did not need the check**: 18 of 18 without it, 3 of
  18 without any assumed fact or link. The links of step 5 found them.
- **The 27 added conflicts that were not planted** are nearly all one pair. 24
  are in `cloakroom`, in all six versions: "WHEN a guest shows a token THEN
  the system releases the coat" against "WHEN a coat has been on its hook for
  more than 30 days THEN the system adds the coat to the list of unclaimed
  coats". A guest who collects a coat after more than 30 days falls under
  both, and 8 of 8 answers say that a coat cannot be released and on the
  unclaimed list at once. Over time there is no clash: the coat was listed
  before and is released now. So this is an artefact of the one-snapshot
  model, on a pair of rules that we wrote into the clean spec without seeing
  it. The other 3 are the planted rule of `timesheets_overlap` against a
  third rule ("withhold all timesheets from the managers" against "ask the
  manager for a comment").
- **The 3 clean runs with a conflict** are the 3 runs of `cloakroom_clean`.
- Ambiguities, gaps and false gaps are the same with and without the check.

**Decision.** The check stays, on by default. It finds most of the conflicts
that were missed (13 of 21 in T22, 7 of 9 here). The price is more conflicts
that nobody planted (clean runs with one: 3 to 13 of 144 in T22, 0 to 3 of 18
here); each of them says "if the assumed facts hold" and quotes the fact it
rests on. The gain was judged larger than the loss. The other two choices
were to make the check an option that is off by default, or to drop it. `eval12/` is development data from now on; the next design needs
`eval13/`.

**Raw data.** [experiments/results/E18_eval12.json](experiments/results/E18_eval12.json)
(with its table, E18_eval12.md).

---

## T23 — What a change removes: the gap it opens, on development data (2026-11-24)

**Question.** The change check of T21 had two limits. A gap opened by a
REMOVED requirement was found but not tied to the change, because the removed
rule was not in the merged document. And every scenario of a MODIFIED
requirement counted as changed, so an old conflict of a scenario whose words
had not changed was shown as the change's (2 runs in T21). Can both go,
without touching the prompts?

**Design** (plan.md 5.10; `eval13/` was written first, c0d6831):

1. Our code (`change.merge`) gives every scenario one of four states.
   Inside a MODIFIED requirement the scenarios are matched by name: the same
   words is "existing", other words is "modified", a new name is "added", and
   a name that the new text does not have is "removed". All scenarios of a
   REMOVED requirement are "removed".
2. The removed scenarios stay in the document that the LLM reads, with labels
   of their own (X1, X2, ...). So they get the same symbols as the rest.
3. Our code (`change.after_model`) takes the removed rules out of the formal
   model, with the links and outcome facts that came from them, and keeps
   them apart under `removed_rules`. The checks run on what is left.
4. Z3 gets one more question for each removed rule (`checks.find_gaps`): in
   the situation this rule was written for (its events happen and no others,
   its condition holds), does any remaining rule apply? If none does, that is
   a gap, reported as "opened by removing X1". A removed rule whose events no
   remaining rule reacts to gives no gap: that event was retired by decision.

**Setup.** `eval11/` and `change_dev/` again (both development data) and the
development specs, full runs: 90, 66 and 12 runs, 3 per case, 1 symbol set,
temperature 0.7, one cluster job of 41 minutes. These are also the first runs
of the change sets with the questions about pairs of outcomes on (T22).

**Results.**

| | `eval11/` | `change_dev/` |
|---|---|---|
| planted conflicts found | 36 of 36 | 12 of 12 |
| planted gaps found | 36 of 36 | 18 of 18 |
| quiet changes with a conflict or a gap about them | 0 of 18 | none in this set |
| other conflicts about the change | 0 | 3 |
| labels kept | 90 of 90 runs | 66 of 66 runs |

- **The X labels came back too**: 45 of the 156 runs had a removed scenario
  in their document, and every label was a rule id in all of them.
- **A flaw found and fixed before the freeze.** The first version of step 4
  asked, for each event alone, whether a removed rule had covered an
  uncovered situation. In `topup_gap` the model had read "the payment is
  refused" as an event of its own, so the removed rule `(and
  customer_buys_credit payment_refused)` needs two events at once and was
  never reached: its gap was missed in 3 of 3 runs. The question now takes
  the removed rule's own situation, with all of its events. Re-scored on the
  same runs (only the Z3 part changed): 15 → 18 of 18.
- **The old conflict of `shelter_gap` is no longer the change's.** Its
  scenario has the same words as before, so it is "existing" (T21: shown in 2
  of 3 runs; now found and not shown in 3 of 3). The 3 other conflicts are
  `shelter_ambiguity1`, where the change does reword one of the two scenarios
  of that conflict.
- **The questions about outcomes added nothing about a change** in `eval11/`
  (0 other conflicts, as in E17).
- The development specs: 14 of 15 conflicts (`delete_property` 2 of 3), the
  conflict of `auth_change` in 3 of 3.

Before the freeze the merge was also run on the files of `eval13/`, to see
that it does not fail there. No model saw them.

**Raw data.** [experiments/results/T23_eval11.json](experiments/results/T23_eval11.json),
T23_change_dev.json and T23_specs.json, each with its table (scored with the
fixed step 4). A report of a change with a removal is saved in
`experiments/examples/visitors_removed/`.

---

## E19 — Held-out `eval13/`: what a change removes (2026-11-24)

**Question.** Does the design of T23 hold on projects it was not built on:
is a gap that a removal opens tied to the change, and is an old conflict
left alone?

**Setup.** `eval13/` was written first (c0d6831) and the design frozen in
bac4295. Six OpenSpec projects in new domains (student dormitory, language
school, blood bank, building permits, newsroom, makerspace), each with two
spec files and nine existing scenarios. Each project has one conflict among
its existing scenarios ("unlock the room door" when a valid card is shown,
against "do not unlock any room door" over the winter break), and no change
touches the words of those two scenarios. Six changes for each project:

| Version | The change | Must report |
|---|---|---|
| `clean` | adds a requirement with both of its cases | nothing about the change |
| `modified` | rewrites a requirement so that it clashes with a scenario in the other spec file | that conflict |
| `removed` | REMOVES the requirement that held one of two complementary cases | a gap for their event, as the change's |
| `narrowed` | rewrites a requirement and drops one of its two complementary scenarios | the same kind of gap |
| `retired` | REMOVES the only requirement for an event | nothing |
| `sibling` | rewrites a requirement: one scenario gets a harmless addition, the other keeps its words and is part of the old conflict | nothing; the old conflict is not the change's |

108 runs (3 per case, 1 symbol set, temperature 0.7) on one cluster job, 2
GPUs, 40 minutes.

**Results.** Only findings about the change count.

| | Result |
|---|---|
| planted conflicts (`modified`) | 18 of 18 (15 with doubtful ones set aside) |
| planted gaps, a requirement removed (`removed`) | 18 of 18 |
| planted gaps, a scenario dropped (`narrowed`) | 17 of 18 |
| quiet changes (`clean`, `retired`, `sibling`) with a gap about them | 0 of 54 |
| quiet changes with a conflict about them | 2 of 54 |
| the old conflict, shown as the change's | 0 of 108 |
| the old conflict, found and not shown | 108 of 108 |
| labels kept (R and X) | 108 of 108 runs; 54 of them had a removed scenario |

- **Every gap shown is one that a removal opened.** The reports would show 35
  gaps, all with "opened by removing X1", and all planted. 124 other gaps
  were left out (108 in which no event happens, 16 on events of existing
  rules).
- **Removing the only rule for an event gave no gap**, in 18 of 18 runs of
  `retired`.
- **The old conflict was found in every run and never blamed on the change**,
  also not in `sibling`, where the change rewrites the requirement that one
  of its two scenarios belongs to.
- **The one gap missed** (`dorm_narrowed`, 1 of 3 runs) is a translation
  slip: the rule that stays lost its condition ("AND the student has guest
  nights left"), so it covers every registration and no gap is left.
- **The 2 conflicts on quiet changes** are `makerspace_sibling`, 2 of 3 runs.
  The reworded scenario ("asks the member to top up the account and puts the
  material back on the stock list") against "does not book anything to the
  account of any member": a question about the two outcomes (T22) was
  answered "impossible" by 7 and 8 of 8. The scenario is the change's, since
  its words changed, but its old words would have given the same conflict.
- **3 planted conflicts are marked doubtful**, all in `courses_modified`:
  "WHEN a teacher is ill" was read as an event (the limit of E10 and E17).

**Decision.** The design stays. It ties the gap of a removal to the change
(18 of 18), stops blaming old conflicts on a change that rewrites a
neighbouring scenario (0 of 108), and loses nothing on `eval11/` and
`change_dev/` (T23). `eval13/` is development data from now on; the next
design needs `eval14/`.

**Raw data.** [experiments/results/E19_eval13.json](experiments/results/E19_eval13.json)
(with its table, E19_eval13.md).

---

## T24 — A change on a saved model of the specs, on development data (2026-11-24)

**Question.** Every change costs a full run: the merged spec is formalized
again, so that old and new rules share their symbols. Can a change be checked
by formalizing only its new scenarios, on top of a formal model of the specs
that is made once, without losing findings?

**Design** (plan.md 5.10; `eval14/` was written first, 35d0a38):

1. **The base.** The specs that exist are formalized as today, as one
   labelled document (`change.base_document`). `speccheck --change
   --incremental` keeps that model in `openspec/.speccheck/base.json`, with a
   fingerprint of the specs, and makes it again only when the specs change.
2. **The new part.** Our code (`change.merge(on_base=True)`) writes a
   document with the added and reworded scenarios of the change only,
   labelled N1, N2, ... The scenarios that stay keep the labels they have in
   the base, and so do the removed ones. The old rule of a reworded scenario
   is "replaced" and dropped.
3. **Formalizing the new part** (`formalize(..., base=...)`). The read step
   is shown the symbols of the base before the document, and its prompt gets
   one addition (`READ_MORE`): "Use a listed symbol wherever it fits the
   meaning: a new rule about a fact that already has a symbol MUST use that
   symbol, also when the rule says it in other words, so that a clash with
   the rules written before can be seen. Add a symbol only for a fact that no
   listed symbol stands for." The new rules are translated 8 times as usual.
   The facts question is asked again only if a symbol was added. Links are
   made for the new rules, in the terms of all rules' outcomes. The questions
   of step 6 are asked for the new rules, and the question about two outcomes
   for the pairs with a new rule.
4. The rest is as in T23: removed rules set apart, the checks, the selection.

**Setup.** `eval11/` and `eval13/` (development data) the new way: for each
project and each of the 3 runs its specs were formalized once (18 bases for
each set), and each change on the base of its run. 90 and 108 runs, plus the
development specs in the usual way and the command line twice on
`specs/auth_change`. One cluster job, 29 minutes. `evaluate.py` now records
what each run asked of the LLM.

**Results.**

| | `eval11/`, full (T23) | `eval11/`, new way | `eval13/`, full (E19) | `eval13/`, new way |
|---|---|---|---|---|
| planted conflicts found | 36 of 36 | 35 of 36 | 18 of 18 | 18 of 18 |
| planted gaps found | 36 of 36 | 36 of 36 | 35 of 36 | 36 of 36 |
| quiet changes with a conflict about them | 0 of 18 | 0 of 18 | 2 of 54 | 2 of 54 |
| quiet changes with a gap about them | 0 of 18 | 0 of 18 | 0 of 54 | 0 of 54 |
| the old conflict, shown as the change's | | | 0 of 108 | 0 of 108 |
| labels kept | 90 of 90 runs | 90 of 90 | 108 of 108 | 108 of 108 |

| What the LLM was asked, on average | Requests | Tokens read | Tokens written |
|---|---|---|---|
| a change of `eval11/`, new way | 9 | 4,812 | 3,743 |
| the specs of an `eval11/` project (6 scenarios), once | 46 | 21,491 | 18,823 |
| a change of `eval13/`, new way | 7 | 3,500 | 3,077 |
| the specs of an `eval13/` project (9 scenarios), once | 79 | 36,634 | 32,308 |

The full runs of T23 and E19 did not record their cost; `eval14/` is run both
ways with it.

- **The one conflict missed** (`marina_direct`, 1 of 3 runs): the 8
  translations of the new rule scattered and it was rejected. Nothing about
  symbols: the translations that agreed used `berth_freed`, the symbol of the
  old rule.
- **The new rules got the old symbols.** Even without any assumed fact or
  link, 35 of the 36 conflicts of `eval11/` and 18 of 18 of `eval13/` are
  found: the new rule and the old one share a symbol. In the login example
  the added rule became `is_admin => (not account_locked)`, with one new
  symbol and the `account_locked` of the lockout rule.
- A change that only removes asked the LLM nothing (0 requests; 72 of the 198
  runs).
- The development specs, run the usual way: 15 of 15 conflicts, and the
  conflict of `auth_change` in 3 of 3.
- The command line: the second run on `specs/auth_change` found the saved
  base and formalized only the one new scenario
  (`experiments/examples/auth_incremental/`).

**Raw data.** [experiments/results/T24_eval11_incremental.json](experiments/results/T24_eval11_incremental.json),
T24_eval13_incremental.json and T24_specs.json, each with its table.

---

## E20 — Held-out `eval14/`: the same changes checked both ways (2026-11-24)

**Question.** Does a change checked on a saved model of the specs (T24) find
what the full run finds, on projects it was not built on, and what does it
save?

**Setup.** `eval14/` was written first (35d0a38) and the design frozen in
bfd8945. Six OpenSpec projects in new domains (tennis club, brewery, music
school, driving school, climbing hall, flower shop), each with two spec files
and seven existing scenarios, and six changes:

| Version | The change | Must report |
|---|---|---|
| `clean` | adds a requirement with both of its cases | nothing about the change |
| `direct` | adds a requirement for the trigger of an existing scenario, with the opposite outcome in other words ("switches the floodlights on" / "keeps the floodlights dark") | that conflict |
| `overlap` | adds a requirement for a state, which forbids in the same words what a scenario in the other spec file demands | that conflict |
| `modified` | rewrites a requirement so that it clashes with a scenario in the other spec file | that conflict |
| `gap` | adds a requirement that covers one of two cases | a gap for its event |
| `removed` | removes the requirement that held one of two complementary cases | a gap, as the change's |

The 36 changes were run both ways, 3 times each, in one cluster job (47
minutes): the full way, 108 runs in 32 minutes; and the new way, 18 bases
(each project's specs, for each run) and 108 changes on them, in 13 minutes.

**Results.**

| | The full run | On a saved model (`--incremental`) |
|---|---|---|
| planted conflicts found | 54 of 54 | 50 of 54 |
| `direct` | 18 of 18 | 17 of 18 |
| `overlap` | 18 of 18 | 15 of 18 |
| `modified` | 18 of 18 | 18 of 18 |
| planted conflicts, doubtful ones set aside | 51 of 54 | 45 of 54 |
| planted gaps found (`gap`, `removed`) | 36 of 36 | 36 of 36 |
| clean changes with a conflict or a gap about them | 0 of 18 | 0 of 18 |
| other conflicts about a change | 3 | 1 |
| labels kept | 108 of 108 runs | 108 of 108 |
| **what a change asked of the LLM, on average** | **68 requests** | **9 requests** |
| tokens read / written | 32,431 / 28,806 | 4,934 / 3,816 |
| the specs of a project, once | | 61 requests, 28,641 / 25,969 tokens |

- **A change costs about a seventh.** By kind of change, in requests: a
  removal 60 against 0, a rewritten scenario 60 against 9, one added scenario
  69 against 8 to 10, two added scenarios 79 against 20. The first change to
  a project also pays for its base, about one full run.
- **The 4 conflicts missed by the new way are two cases.**
  `drivingschool_overlap`, 0 of 3: the new rule is "WHEN a person is younger
  than 17 THEN the system does not create any learner file". Read on its own,
  with the symbols of the base in front of it, the read step gave it the
  trigger `registration_attempted`, an event of the base that the rule does
  not name. Its 8 translations then disagreed on where that event goes
  (`registration_attempted => (and (< person_age 17) (not ...))`, `(<
  person_age 17) => (not ...)`), and the rule was rejected in 2 runs and
  ambiguous in the third, with a first reading that cannot clash. In the full
  run the same rule was read as a state rule and found in 3 of 3.
  `brewery_direct`, 1 of 3: the translations of the new rule scattered.
- **The new rules did get the old symbols**: no miss came from a new symbol
  where an old one was meant, and 44 of 54 conflicts are found by the new way
  without any assumed fact (the full run: 37 of 54).
- **More planted conflicts are marked doubtful the new way** (5 against 3):
  `florist_modified` in both ("WHEN the flower truck is being unloaded" read
  as an event), `musicschool_modified` in 2 runs of the new way only.
- **The other conflicts about a change** are fair: in `drivingschool_modified`
  the rewritten rule "does not book any lesson" also clashes with "opens the
  booking of road lessons" (3 runs of the full way, 1 of the new way with
  another rule).

**Decision.** The new way stays an option, `--incremental`, and the full run
stays the default: it finds less (50 against 54 here, 35 against 36 and 18
against 18 on the development sets), which was the rule set before the test
(plan.md). Its use is cost: a change is checked with about 9 requests where
the full run needs 68, and its findings were never wrong where the full
run's were right. `eval14/` is development data from now on; the next design
needs `eval15/`.

**After the test** (the same day, no effect on the numbers above): the saved
model now also records the name of the LLM and is made again for another
one; a run says on the error stream whether it used the saved model or made
it; and the command line refuses `--incremental` together with
`--symbol-sets`, `--second-base-url` or `--review`. README.md has a section
on the two ways, "The two ways to check a change".

**Raw data.** [experiments/results/E20_eval14_full.json](experiments/results/E20_eval14_full.json)
and E20_eval14_incremental.json, each with its table.

---

## T25 — Development: the read step ties a new rule to a saved event (2026-11-25)

**Question.** Why did the saved-model way (`--incremental`) miss 4 planted
conflicts on `eval14/` that the full run found (E20), and can one change to
the read prompt addition `READ_MORE` avoid it?

**The cause, from the saved runs of E20.** Of the 108 new rules read the
saved-model way, 4 were not accepted (3 rejected, 1 ambiguous), and those are
the 4 misses. Three are one rule in its 3 runs, in `drivingschool_overlap`:
"WHEN a person is younger than 17 THEN the system does not create any learner
file". The read step was shown the saved symbols, among them the event
`registration_attempted`, and it tied the new rule to that event in two
places:

| | The full run | The saved-model way |
|---|---|---|
| trigger of the rule | none (3 of 3 runs) | `registration_attempted` (3 of 3) |
| description of the new symbol `person_age` | "The age of the person in years" | "The age of the person attempting to register" |
| the 8 translations | 6 to 8 say `(< person_age 17) => (not learner_file_created)` | split 3/2/1, 3/2/1 and 5/3: some add `registration_attempted` to the "when" part, some do not, some are no formulas |

The translations are not shown the trigger, but they are shown the
description of every symbol, and "the person attempting to register" invites
the event into the condition. The fourth miss (`brewery_direct`, 1 run of 3)
is a rule whose translations scattered 5/1/1/1 over the sign of the outcome;
there is no cause to act on. One more effect of the same kind does not lose a
conflict: in `musicschool_modified` the new state "a school concert is taking
place" was marked as an event in 2 of 3 runs (never in the full run), so the
planted conflict was found and marked doubtful.

**The change.** The last sentence of `READ_MORE`, "The trigger of a rule may
be a listed event.", is replaced by:

> Read each rule by its own words. The trigger of a rule may be a listed
> event, but only when the words of the rule name that happening; a rule
> whose words name no happening has an empty trigger, also when a listed
> event seems related. Describe a symbol you add by the fact alone, not by a
> listed event ("the brightness of the lamp", not "the brightness of the lamp
> that was switched on").

`eval15/` was written and committed before this change (beaafa8).

**Results on development data**, the saved-model way, 3 runs per change:

| | `eval14/` before (E20) | `eval14/` now | `eval11/` before (T24) | `eval11/` now |
|---|---|---|---|---|
| planted conflicts found | 50 of 54 | 54 of 54 | 35 of 36 | 36 of 36 |
| doubtful ones set aside | 45 of 54 | 49 of 54 | 32 of 36 | 33 of 36 |
| planted gaps found | 36 of 36 | 36 of 36 | 36 of 36 | 36 of 36 |
| clean changes with a conflict or a gap about them | 0 of 18 | 0 of 18 | 0 of 18 | 0 of 18 |
| new rules that were not accepted | 4 of 108 | 3 of 108 | 3 of 90 | 1 of 90 |
| added state rules that got a trigger (`overlap`) | 3 of 18 | 0 of 18 | 0 of 9 | 0 of 9 |
| other conflicts about a change | 1 | 3 | 0 | 0 |
| requests to the LLM for a change | 9.4 | 9.2 | 9.2 | 9.4 |

- The rule that was lost is now read as in the full run, `(< person_age 17) =>
  (not learner_file_created)`, in 3 of 3 runs, and its conflict is found.
- The rules for an event that the saved model has (`direct`, `gap`, `clean`)
  still get that event as trigger: 72 of 72 on `eval14/`.
- Not changed: a rewritten state rule marked as an event, 5 of 18 on
  `eval14/` before and now (`florist_modified` in 3 runs, as in the full run,
  and `musicschool_modified` in 2). Those planted conflicts are found and
  marked doubtful.
- Two of the three other conflicts about a change are there because the rule
  is no longer rejected: it now takes part in the questions about two
  outcomes (5.7), and one such question gave a fact that sets it against "the
  system charges the learner for the lesson" (1 run each, the kind of
  research.md 4.6).

**Two small things in the same session.**

- *The answer limit of a translation* is now 1,024 tokens, not the default
  4,096 (`TRANSLATE_MAX_TOKENS`); the longest of the 99,452 translation
  answers saved so far has 652 characters. The three development specs give
  the same table as before (T25_specs against T24_specs), and the two runs
  above were made with it. The second model, which needs the room, is tried
  in T26.
- *The wording of a finding that depends on a reading.* The wording prompt
  got a paragraph for it. The check that was planned, wording the saved login
  model again, showed nothing: with today's gap search the saved model has no
  such finding any more. Since T20 a gap that the assumed facts allow is
  looked for first, and with the fact `(>= failed_attempts_count 0)` Z3 now
  shows the gap at 0 failed attempts, which both readings of R3 leave open;
  the report saved in `specs/auth_openspec` showed it at 6. The check is
  moved to the next session, on saved models that do have such a finding.

**Frozen** with the commit of this entry: the new `READ_MORE`, the answer
limit, and the wording paragraph. Next: held-out `eval15/` three ways (E21).

**Raw data.** experiments/results/T25_eval14_incremental.json,
T25_eval11_incremental.json and T25_specs.json, each with its table.

---

## E21 — Held-out `eval15/`: the changed read prompt, and the two ways again (2026-11-25)

**Question.** Do the new sentences of `READ_MORE` (T25) help on projects they
were not written on, and does the saved-model way now find what the full run
finds?

**Setup.** `eval15/` was written first (beaafa8) and the design frozen in
42b6b1c. Six OpenSpec projects in new domains (bakery, observatory, bowling
alley, tailor, gliding club, escape room), each with two spec files and seven
existing scenarios, and six changes. `clean`, `direct`, `modified` and `gap`
are as in `eval14/`. The two new ones are aimed at the miss of E20:

| Version | The change | Must report |
|---|---|---|
| `property` | adds a rule about a quantity of the person or thing an existing event is about ("WHEN the bar tab of a player is above 60 euros THEN the system does not hand out any pair of shoes", next to "WHEN a player asks for shoes AND ...") | the conflict with the scenario for that event |
| `status` | the same with a yes/no property ("WHEN a game is a practice game THEN the system does not switch the lane screen on", next to "WHEN a player starts a game THEN the system switches the lane screen on") | that conflict |

The 36 changes were run three ways, 3 times each, in one cluster job (60
minutes): the saved-model way with the new sentences; the saved-model way
with the old sentence (the code of commit beaafa8, run from a git worktree);
and the full run.

**Results.**

| | The full run | Saved model, old sentence | Saved model, new sentences |
|---|---|---|---|
| planted conflicts found | 72 of 72 | 71 of 72 | 72 of 72 |
| `property` | 18 of 18 | 17 of 18 | 18 of 18 |
| `status`, `direct`, `modified` | 18 of 18 each | 18 of 18 each | 18 of 18 each |
| planted conflicts, doubtful ones set aside | 69 of 72 | 71 of 72 | 72 of 72 |
| planted gaps found | 18 of 18 | 18 of 18 | 18 of 18 |
| clean changes with a conflict or a gap about them | 0 of 18 | 0 of 18 | 0 of 18 |
| other conflicts about a change | 2 | 0 | 0 |
| new rules that were not accepted | 4 of 126 | 3 of 126 | 4 of 126 |
| requests to the LLM for a change | 68 | 11 | 11 |
| tokens read / written for a change | 31,516 / 27,972 | 5,666 / 4,520 | 5,791 / 4,604 |
| the specs of a project, once | | 62 requests | 60 requests, 27,274 / 24,030 tokens |

- **The new sentences lost nothing and gained one conflict**, 72 against 71.
  The one that the old sentence missed is a run of `bakery_property` in which
  the first of two readings was a mistranslation.
- **They did not change what they were written against.** On `eval15/` the
  read step ties a new rule to a saved event as often with them as without:
  - a saved event as trigger of a `status` rule: 6 of 18 before, 6 of 18
    now. "WHEN a batch of bread is baked for a wholesale customer THEN ..."
    got `bread_taken_out_of_oven`, and "WHEN an observing session is held in
    the lecture room THEN ..." got `guide_starts_observing_session`, in 3 of
    3 runs each, both ways;
  - a new symbol described through a saved event: in `bakery_property`,
    "The number of items in the order being collected", 3 of 3 runs before
    and 3 of 3 now (the full run: "The number of items in the order"). The
    translations then split on whether "an order is collected" belongs to
    the condition, and the rule was ambiguous in 3 of 3 runs both ways (the
    full run: 1 of 3). Its conflict was still found, because the reading
    with more translations was the right one.

  So the gain of T25 on `eval14/` (the rule about "younger than 17") is not
  seen as an effect on other rules.
- **Tying a rule to a saved event also helped once.** In `bakery_status` the
  full run made an event of its own from "is baked" (`bread_baked`), next to
  the saved "a baker takes a batch out of the oven". The planted conflict
  then needs two events at once and was marked doubtful, 3 of 3 runs. The
  saved-model way used the saved event, and the conflict is not doubtful.
- **The saved-model way found what the full run found**: 72 of 72 conflicts,
  18 of 18 gaps, nothing about the clean changes, for 11 requests against 68.
  A change costs more here than on `eval14/` (9) because no change of
  `eval15/` only removes. By kind, in requests: one added scenario 6 to 12
  against 65 to 71, two added scenarios 22 against 80.

**The wording of a finding that depends on a reading** was checked in the same
session, on three saved models that have such a finding with today's code: a
gap with an event (`topup_gap` of E15, worded 3 times), a conflict
(`fuel_direct` of E16) and a gap in which no event happens (a run of
`auth_openspec` from T25). In 5 of 5 the title and the text are about the gap
or the conflict, one sentence says that it exists only with the first
reading and names the other one, and none asks "Which did you mean?". The
first one, as saved in `experiments/examples/topup_reading`:

> **4. Gap (depends on the reading of R4): Unclear PIN lock trigger**
>
> The requirements do not specify what the system must do when a customer
> enters a wrong PIN for the fourth time. This gap exists only if R4 is read
> to mean the account locks strictly when the count reaches three; the other
> reading is that the account locks whenever a wrong PIN is entered and the
> count of consecutive wrong entries is at least three.

**Decision.** The new sentences stay: by the rule set before the test
(plan.md) they had to find at least as many planted conflicts as the old
one, with no fewer gaps and nothing more about clean changes. What they do
not do is written down as a limit (research.md 4.5): the read step still
ties some new rules to saved events, and such a rule comes out ambiguous
more often. The wording paragraph stays. Whether `--incremental` becomes the
default is not decided here: on `eval15/` it found as much as the full run,
on `eval14/` (E20, old sentence) it found 50 against 54. `eval15/` is
development data from now on; the next design needs `eval16/`.

**Raw data.** experiments/results/E21_eval15_full.json,
E21_eval15_incremental_before.json and E21_eval15_incremental.json, each with
its table; experiments/examples/topup_reading.

---

## T26 — The second model on the spec of 100 requirements (2026-11-25)

**Question.** In E14 the second model (step 7) could not run on the spec of
100 requirements: its server takes 6,144 tokens for prompt and answer, a
translation prompt with the 206 symbols of that spec has 4,234, and every
request reserved 4,096 for the answer. With the answer limit of a translation
at 1,024 tokens (T25), does it run, and what does it report?

**Setup.** The first saved run of each of the four versions of
`experiments/sets/size2` (E14), so 4 formal models and 400 rules. The second
model translates every rule 8 times (`--rescore ... --second-base-url`). One
cluster job with the second model.

**Results.**

- **It runs.** No request failed. 396 of the 400 rules got 7 or 8 answers
  (the other 4 had been rejected in step 3 and are not asked about). The four
  models took 9 minutes.
- **It flags many more rules, as on the small specs.** None of the 100
  requirements has a planted ambiguity, so every flag is on a rule we wrote
  to be clear:

  | | Without the second model | With it |
  |---|---|---|
  | planted conflicts found (2 versions) | 2 of 2 | 2 of 2 |
  | ambiguity flags on the clean version (100 rules, 1 run) | 2 | 9 |
  | ambiguity flags on the other three versions | 10 | 46 |

  That is about 14 flags for 100 rules, against 3. On the small specs the
  second model also raised about twice as many flags as the main model alone
  (E9, E12); here it is four times as many, on one run.

**What it means.** The second model can now be used on a long spec. Whether
it should be is another matter: a report with a dozen questions about clear
rules is a lot to read. One run of one document, so a first sign.

**Raw data.** experiments/results/T26_size2_second.json and its table.

---

## E22 — A larger project, and one change that does everything at once (2026-11-25)

**Question.** Every change of `eval11/` to `eval15/` does one thing to a
project of 7 to 9 scenarios. Does the check still work when the project is
larger and one change adds, rewrites, removes and renames at the same time?

**Setup.** `mixed/` was written and committed before it was run (90a7ad7); no
design change goes with it. One invented project, a city marathon: four spec
files (`registration`, `race-day`, `results`, `volunteers`), 28 requirements,
39 scenarios. The specs have one conflict from before the change ("publishes
the finish time" against "does not publish any finish time" while a protest
is open). One change, `rules-for-next-season`, touches three of the four
files:

| The change... | Planted about it |
|---|---|
| adds "Charity places", with both of its cases | nothing |
| adds "No refunds": "WHEN a runner withdraws from the race THEN the system keeps the entry fee", next to "... refunds the entry fee" | conflict |
| adds "Unpaid fees": "WHEN the entry fee of a runner is unpaid THEN the system does not hand out any bib", against a scenario of the other spec file | conflict |
| adds "Pacers", with one of two cases | gap |
| rewrites "Heat warning": "... and does not open any start gate" | conflict |
| rewrites "Certificates": one scenario gets a harmless addition, the other is word for word the same | nothing |
| rewrites "Payment": the scenario "payment not accepted" is gone | gap |
| removes "Registration when full", one of two cases | gap |
| removes "Transfers", the only requirement for its event | nothing |
| renames "Corrections" to "Time corrections" | nothing |

Both ways, 3 runs each, and the tool itself once each way, in one cluster job
(26 minutes).

**Results.**

| | The full run | On a saved model (`--incremental`) |
|---|---|---|
| planted conflicts found (3 in each of 3 runs) | 9 of 9 | 9 of 9 |
| planted gaps found | 9 of 9 | 9 of 9 |
| gaps about the change, all | 9 | 9 |
| other conflicts about the change | 0 | 0 |
| the old conflict: found / shown as the change's | 3 of 3 / 0 of 3 | 3 of 3 / 0 of 3 |
| ambiguity flags on rules of the change | 0 | 0 |
| labels kept | 3 of 3 runs | 3 of 3 |
| planted conflicts found without assumed facts and links | 6 of 9 | 6 of 9 |
| requests to the LLM for the change | 346 | 83 |
| tokens read / written | 294,295 / 143,584 | 57,434 / 38,823 |
| the specs of the project, once | | 336 requests, 263,239 / 134,682 tokens |

- **Everything planted was found, and nothing else was reported about the
  change**, both ways. The gaps about the change are exactly the three
  planted ones in every run: the removed event, the addition with both
  cases, the harmless rewording and the rename gave no gap and no conflict.
- **The two gaps that come from a removal say so** ("opened by removing X1",
  "opened by removing X2"), also the one whose scenario was dropped inside a
  rewritten requirement.
- **"Refunds" against "keeps the entry fee" needs an assumed fact** in all
  runs (3 of the 9 conflicts); the other two are proven from the rules alone.
- **Cost.** One run of 41 rules takes 346 requests, about 2.5 minutes for
  each of three runs in parallel. The saved-model way takes 83 requests for
  the change, a quarter. That is more for each new rule than on the small
  projects (9 to 11 for one rule), because every new rule is asked about
  together with many old ones (5.7).
- **The tool's own run, the full way** (`experiments/examples/marathon_mixed`)
  shows one more conflict: "assigns a bib number" (registration) against
  "does not hand out any bib" (the new rule), marked "if the assumed facts
  hold". It rests on a link that restates "assigns a bib number" as "hands
  out the bib", which is wrong, and which the report quotes. So an unplanted
  conflict about the change appeared in 1 of the 4 full runs made.

One project, 3 runs each way: it shows that the pieces work together, not how
often.

**Raw data.** experiments/results/E22_mixed_full.json and
E22_mixed_incremental.json, each with its table;
experiments/examples/marathon_mixed and marathon_mixed_incremental (the
reports).

---

## E23 — A real OpenSpec project, first batch (2026-11-25)

**Question.** Every number so far is on specs we wrote. What does the change
check do on a real project?

**The project.** The OpenSpec tool keeps its own specs in its own format
(github.com/Fission-AI/OpenSpec, MIT licence, cloned at f1cd852 without
checking its files out; only its Markdown specs were read). It has 44 spec
files with 395 KB of text, and 108 archived changes from 2025-08 to 2026-10,
98 of them with spec deltas.

**Setup** (experiments/real/). The project is far too large to formalize as
one document, so each change is checked against the spec files it touches,
as they were in the commit before the change was archived:

1. `history.py` finds, for each archived change, the commit that archived it,
   and writes the change next to the touched spec files of the commit before.
2. `merge_check.py` applies each change with our merge, no LLM.
3. `batch.py` takes the pool (our merge accepts the change; at least 5
   scenarios before it; at least one scenario added or reworded; at most 60
   scenarios after), 48 changes, and of those every third in date order: 16.
4. The 16 were run the full way, once each (21 minutes). There is no planted
   answer; the findings were read by hand.

**What the merge does on real files** (no LLM).

- 93 of the 98 changes merge. 5 are refused: a MODIFIED or ADDED section
  names a requirement that the spec does not have, or already has.
- 39 commits archive the 108 changes, up to 23 at once. For the 24 changes
  that were archived alone and can be compared, our merge gives the same
  scenarios as the project's own result in 17. Two of the other 7 were
  looked at: in one the final spec does not match the archived delta (it was
  edited by hand), in the other our parser puts scenarios under the wrong
  requirement in a file with an unusual layout.

**What the run did.**

| | |
|---|---|
| runs that stopped | 5 of 16 |
| rules in the 11 runs that finished | 366 |
| of them accepted / ambiguous / rejected | 219 / 79 / 68 |
| rules of the changes: accepted / ambiguous / rejected | 43 / 17 / 25 |
| conflicts about the change | 29, in 3 of the 11 changes |
| of them proven from the rules alone | 3 |
| of them resting on a fact from a question about two outcomes | 26 |
| gaps about the change | 10, in 6 changes |
| changes with an ambiguity about them | 7 of 11 |
| changes with nothing reported about them | 3 of 11 |
| conflicts among the existing rules alone, not shown | 39 |
| requests to the LLM for a change | 140 (188,311 tokens read, 94,283 written) |

- **Five runs stopped.** Three stopped on a missing label. The spec shows its
  own format in a code block ("#### Scenario: Short name", "- **WHEN** ..."),
  our parser took that header for a scenario, the model rightly left it out,
  and the run refuses a missing label. This is fixed (`change._marked`:
  headers in a code block are text). Two stopped because the model made a
  symbol or a value with a name that is not a word (".claude", "add-auth"),
  three times in a row.
- **40% of the rules did not get an agreed translation**, against about 3% on
  our sets (4 of 126 new rules in E21). A real scenario has several outcomes
  ("THEN ... AND ... AND ..."), quoted commands and file names, and the eight
  translations differ in what they keep. Not looked into further.
- **Nearly all conflicts come from the questions about two outcomes.** A real
  spec has a general rule and its special cases side by side: "WHEN using the
  legacy list command THEN continue to work as before ..." and "WHEN no
  active changes exist THEN display: 'No active changes found.'". Asked
  whether both outcomes can hold, the model says no ("a list cannot be
  displayed if no active changes are found"), and that fact makes a conflict
  of every such pair: 12 in one change, 14 in another. Four of the 26 were
  read; all four are of this kind. Each says "if the assumed facts hold" and
  quotes the fact.
- **The three conflicts from the rules alone look real.** One requirement
  says "WHEN `$SHELL` contains `bash` in the path THEN detect shell as
  `bash`", the next "WHEN `$PSModulePath` environment variable is present
  THEN detect shell as `powershell`". Nothing says which wins when both hold
  (PowerShell started from a bash login). The third pair, bash against fish,
  is the same form and far-fetched.
- **The gaps were not judged.** Each lists every other event as FALSE, 20 to
  40 lines here, which makes them hard to read (the limit of E14).

**What it means.** On a real project the check, as it is, does not hold up:
a third of the runs stop, two rules in five have no agreed translation, and
most of what is reported is the known weakness of one step (research.md
4.6), much stronger here than on our sets. One finding is the kind the tool
is for. This is 16 changes of one project, read once.

**Raw data.** experiments/results/E23_real_batch1.json and its table; the 16
cases are in experiments/sets/real1. The scripts are in experiments/real/.

---

## T27 — Why two real rules in five get no agreed translation (2026-11-25)

**Question.** In E23, 147 of 366 rules were ambiguous or rejected, against
about 3% on our sets. Why?

**Method.** No LLM: `experiments/real/translations.py` reads the eight saved
translations of every rule of E23 and compares their parts with Z3. The same
script on two of our own runs, for contrast.

**The short answer.** The eight translations must use the symbols that the
read step listed once, for the whole document. On our specs a rule demands
one thing and the list has one symbol for it. On the real specs the list
does not fit the rules: for some outcomes it has no symbol, for others it has
several that overlap. Both come from the read step, not from the translation.

**In what the translations of the 147 rules differ** (the first that fits):

| | Rules | |
|---|---|---|
| different symbols for what is demanded | 73 | the list has several symbols for one outcome, and the eight pick different ones |
| no symbol for what is demanded | 50 | some translations then demand nothing: `... => true` |
| only the condition differs | 16 | |
| the same symbols, combined differently | 7 | "and" against "or", a condition inside the outcome |
| too few usable answers | 1 | |

So for 131 of the 147 the disagreement is about what the rule demands, and
for 123 it is about which symbols to use.

- **Several symbols for one outcome.** "WHEN shell path indicates an
  unsupported shell THEN throw error: \"Shell '<name>' is not supported. ...\""
  has `error_thrown` and `unsupported_shell_error_displayed`: 6 translations
  use the first, 2 use both. "... THEN authors SHALL use `### Requirement: ...`
  followed by at least one `#### Scenario: ...` section" has a symbol for each
  heading and one for the whole (`uses_structured_spec_format`): 4 use the
  two parts, 2 all three, 1 the whole alone. The same happens to conditions:
  `executing_install_zsh_no_omz` next to `executing_install_zsh` and
  `oh_my_zsh_installed`.
- **No symbol for the outcome.** "WHEN user runs `openspec templates --schema
  tdd` THEN the system displays template paths for the specified schema"
  came out as `templates_command_run => true` in 8 of 8, and was accepted.
  The model understood the rule; its reading says "the system must display
  the template paths for the specified schema". There is no symbol for that,
  and the translation may use listed symbols only.
- **The read step lists too few symbols for a real spec.** A real rule
  demands 2.2 things on average ("THEN a AND b AND c"), ours 1. The read step
  listed 2.6 symbols for each real rule and 2.1 for each of ours. Counting
  the symbols that are not events against the outcomes:

  | | Symbols per outcome | Rules whose chosen translation demands nothing |
  |---|---|---|
  | our long spec (100 requirements, E14) | 1.4 | 0 of 1,203 |
  | our mixed project (E22) | 1.6 | 0 of 132 |
  | the 7 real specs with 0.9 or more | 0.9 to 1.25 | 7 of 222 |
  | the 4 real specs with fewer | 0.4 to 0.7 | 68 of 144 |

  In two real specs it listed 33 and 25 such symbols for 82 and 41 outcomes,
  and 43 of 51 and 20 of 33 of their rules demand nothing.
- **Empty rules are counted as accepted.** 75 of the 366 rules have a chosen
  translation that demands nothing, and 45 of those were accepted, because
  the eight agree on `true`. With the 147, that makes 192 of 366 rules, about
  half, that give the checks nothing to work with.
- **More answers are not formulas**: 142 of 2,920 (4.9%), in 77 rules, mostly
  `and a b` without the outer parentheses. On our sets it is 0.1 to 0.9%.
  The facts vote repairs this slip (T19); the translations are not repaired.

**What it is not.** Not the number of outcomes by itself: of the 136 real
rules with one outcome, 34% have no agreed translation. Not the quoted
commands and file names: rules with them agree more often (64%) than rules
without (50%). Not the length of the symbol list: our mixed project has as
many symbols as a real spec, and 1 rule in 132 without agreement.

**What follows** (nothing is built; each needs a held-out set first):

1. A rule whose chosen translation demands nothing should not be accepted.
   It should be reported as a rule that could not be expressed. This needs no
   LLM and changes nothing on our sets, where there is no such rule.
2. The symbols should be made next to the rule that needs them: read a spec
   one requirement at a time, each time with the symbols so far, as
   `--incremental` already does for a change. That also lifts the limit of
   about 140 scenarios.
3. For overlapping symbols: either ask, after reading, which symbols say the
   same thing or include one another, or tell the translation to state
   everything the rule demands.
4. Repair the parentheses of a translation as for a fact.

**Raw data.** The saved run of E23; the script is
experiments/real/translations.py.

---

## T28 — Development: a rule that demands nothing, and reading in pieces (2026-11-25)

**Question.** T27 found that the symbols of the read step do not fit real
rules. Two remedies are built (plan.md 2.1). Do they do what they are meant
to, and what do they cost on our own documents?

**The two changes.** `eval16/` was written and committed first (4f4c897).

1. *A rule that demands nothing is rejected.* In step 3, if the "then" part
   of the chosen translation is always true, the rule gets the status
   "rejected" and the mark `empty`, whatever the agreement of its
   translations. The report lists it as "Not checked", and counts it apart
   from the ambiguities.
2. *A long document is read in pieces.* A document of more than 2,500
   characters is cut at its headings into pieces of about that size
   (`formalize._pieces`): a section stays whole if it fits and is cut at its
   sub-headings if not, parts that follow each other are put together again
   while they fit, and a part of a few lines goes with its neighbour. The
   first piece is read as before. Every later piece is read with the symbols
   so far, by the read of `--incremental` (`READ_MORE`). Our specs up to
   `eval15/` are shorter and are read in one piece, as before.

**The first real batch** (the 16 changes of E23, one run each):

| | Before (E23) | Now |
|---|---|---|
| runs that finished | 11 of 16 | 12 of 16 |
| pieces for a document | 1 | 3 to 13 |
| symbols that are not events, for each outcome | 0.40 to 1.25 | 0.78 to 1.93 |
| rules | 366 | 411 |
| accepted / ambiguous / rejected | 219 / 79 / 68 | 242 / 86 / 83 |
| chosen translation demands nothing | 75, of them 45 accepted | 7, none accepted |
| **rules of no use to the checks** (no agreed translation, or one that demands nothing) | **192 of 366 (52%)** | **169 of 411 (41%)** |
| without agreement because there is no symbol for the outcome | 50 | 12 |
| ... because the translations use different symbols | 73 | 106 |
| ... because only the condition differs | 16 | 43 |
| conflicts / gaps about a change | 29 / 10 | 25 / 5 |
| requests to the LLM for a change | 140 | 179 |

- **Reading in pieces gives the rules their symbols.** The spec that had 33
  symbols for 82 outcomes now has 158, and the rules that demand nothing fell
  from 75 to 7.
- **It does not make the translations agree.** As many rules are accepted as
  before (59%, 60%). What was lost to a missing symbol is now lost to a
  choice among symbols: with more symbols there are more that overlap (106
  rules, 73 before), and more conditions differ (43, 16 before).
- **Four runs stopped, with other causes than before.** Three of the five
  stops of E23 were our parser's (fixed since). Now three runs stop because
  one of the read answers has an unusable symbol list (a name declared
  twice, an enum with one value, a name that is not a word), and one because
  a label came back changed ("R5b"). With one read answer for each piece
  there are more answers that can go wrong.

**Our own longer documents.**

| | Before | Now |
|---|---|---|
| `mixed/` (3 runs): planted conflicts, planted gaps | 9 of 9, 9 of 9 (E22) | 9 of 9, 9 of 9 |
| other conflicts about the change | 0 | 4 |
| the old conflict marked doubtful | 0 of 3 | 3 of 3 |
| the spec of 100 requirements: planted conflicts, planted gap | 6 of 6, 3 of 3 in 12 runs (E14) | 2 of 2, 1 of 1 in 4 runs |
| unexpected conflicts | 2 in 12 runs | 4 in 4 runs |

- Everything planted is still found.
- **A state is read as an event in a later piece.** "WHEN a protest against a
  result is open THEN ..." got the trigger `protest_open` in 3 of 3 runs. The
  old conflict of `mixed/` then needs two events at once and is marked
  doubtful. This is the weakness of the read of `--incremental` (research.md
  4.5), which now reads every piece but the first.
- **More conflicts that nobody planted.** In `mixed/`, 3 of the 4 are one
  pair, set against each other by a question about two outcomes ("a runner
  cannot be cleared to start if the start gate is not opened"), in 3 of 3
  runs; it was not there in E22.

**The three development specs** are read in one piece, and no rule of theirs
was marked empty. 13 of 15 planted conflicts were found, 15 of 15 in T25:
`delete_property` and a rejected rule of the login spec, the variation
between runs that these specs have always had.

**The wording of a rule that demands nothing** was read for two real ones:
"Not checked: ...", the reason, no question, and a proposal to state one
observable outcome.

**Also in this session.** The server did not start twice: another account's
process held 15 GiB on one of the two GPUs. `serve.sbatch` can now be asked
for a smaller share of the memory (`GPU_MEMORY=0.75`).

**Frozen** with the commit of this entry: the two changes as described.
Development shows a gain on real specs and a cost on our own long ones; the
held-out runs (E24) decide by the rule of plan.md 2.1.

**Raw data.** experiments/results/T28_mixed.json, T28_size2.json,
T28_specs.json and T28_real_batch1.json, each with its table.

---

## E24 — Held-out: rules that demand nothing, and reading in pieces (2026-11-25)

**Question.** Do the two changes of T28 help on specs they were not built on?

**Setup.** `eval16/` was written first (4f4c897) and the design frozen in
97a74af. Two held-out sets, each run with the design before the two changes
(the code of 4f4c897, from a git worktree) and after them:

- `eval16/`: six specs written like real tool specs (a backup tool, a
  package registry, a log shipping agent, a thumbnail service, a build
  runner, a file sync client), 14 scenarios each, most with two or three
  outcomes, in a clean, a direct, an overlap and a gap version. 2 runs each.
- `real2/`: the second batch of the real project, 16 archived changes that
  had not been run. 1 run each. Its "before" arm was run twice, because the
  first result was overwritten by a mistake in the session script; the
  numbers that the first run printed are given too.

**The real batch** (`real2/`):

| | Before, first run | Before, second run | After |
|---|---|---|---|
| runs that finished | 15 of 16 | 14 of 16 | 13 of 16 |
| rules | 437 | 414 | 369 |
| accepted | 201 (46%) | 223 (54%) | 205 (56%) |
| chosen translation demands nothing | 47, of them 13 accepted | 23, of them 3 accepted | 12, none accepted |
| **rules of no use to the checks** | **249 (57%)** | **194 (47%)** | **164 (44%)** |
| rules the checks can use | 188 | 220 | 205 |
| without agreement: no symbol for the outcome | 68 | 43 | 19 |
| ... different symbols | 108 | 110 | 92 |
| ... only the condition | 54 | 30 | 38 |
| conflicts about a change | 9 | 10 | 31 |
| gaps about a change | 9 | 6 | 5 |
| requests to the LLM for a change | 126 | 133 | 155 |

- **The rejection of empty rules does what it should.** No rule that demands
  nothing is accepted any more (13 and 3 before).
- **Reading in pieces makes the symbols** (19 rules without a symbol for
  their outcome, 68 and 43 before) **but the gain in usable rules is within
  the difference between two runs of the old design**: 44% of no use, against
  57% and 47%. In rules that the checks can use it is between the two (205;
  188 and 220), because one more run stopped.
- **More runs stop**: 3, against 1 and 2. Every stop, in all three runs, is a
  read answer with an unusable symbol list: a name or a value that is not a
  word (`.claude`, `spec-driven`, `change:apply`), a name declared twice, an
  enum with one value. With one read answer for each piece there are more of
  them.
- **Three times as many conflicts about a change** (31; 9 and 10). All but one
  rest on an assumed fact.

**`eval16/`** (24 spec versions, 2 runs each):

| | Before | After |
|---|---|---|
| runs that finished | 42 of 48 | 40 of 48 |
| planted conflicts found | 19 of 22 | 19 of 20 |
| ... doubtful ones set aside | 16 of 22 | 15 of 20 |
| planted gaps found | 10 of 10 | 10 of 10 |
| clean runs with a conflict | 8 of 10 | 7 of 10 |
| ... doubtful ones set aside | 4 of 10 | 3 of 10 |
| conflicts that were not planted, for one run | 5.0 | 2.1 |
| ambiguity flags on clean specs | 7 | 2 |
| rules accepted | 577 of 600 (96%) | 550 of 570 (96%) |
| rules whose chosen translation demands nothing | 1 | 6, all rejected |

- **What was planted is found either way**, and the gaps too.
- **Every run that stopped did so for a value that is not a word**: the
  status `timed out` of the build runner (its spec finished 3 of 8 runs
  before and none after), and the status 201 of the registry. That is 6 and 8
  of 48 runs.
- **`eval16/` does not show the translation problem of the real specs.** 96%
  of its rules are accepted, both ways. Two or three outcomes in a scenario
  are not what makes a real spec hard; ours are still too regular.
- **Its clean versions are not clean, by our own fault.** We wrote rules that
  cut across the others ("more than 100 requests in a minute: status 429",
  "an upload grows beyond 50 megabytes: status 413", "a job passes 60 minutes:
  `timed out`"), and each clashes with the ordinary case it overlaps. The
  registry alone has 36 such conflicts in its 2 clean runs before. So "clean
  runs with a conflict" on this set counts fair findings and artefacts
  together, and only the comparison of the two columns means something.
- **The conflicts that were not planted fall with reading in pieces** on this
  set (5.0 to 2.1 for a run), mostly in the registry, where the statuses got
  symbols of their own in the pieces. On `mixed/` and on the real batch they
  rise (T28, above). No clear direction.

**Decision**, by the rule of plan.md 2.1.

- *A rule that demands nothing is rejected*: **stays.** It changes nothing
  where there is no such rule, and on real specs it stops calling an empty
  rule accepted.
- *A long document is read in pieces*: **taken out.** The rule asked for
  fewer rules without a usable translation and no more runs that stop. More
  runs stop (3 of 16 against 1 and 2; 8 of 48 against 6), and the gain in
  usable rules on the held-out batch is no larger than the difference
  between two runs of the old design. It also costs on our own long
  documents (T28: conflicts that nobody planted, a state read as an event).
  The code is in commit 97a74af.

What reading in pieces showed is kept as a finding: the read step can be
made to give a real rule its symbols (0.8 to 2.3 for each outcome, 0.2 to
1.25 in one answer), and that is not enough, because the translations then
disagree over which of the symbols to use.

**What stops a run on such specs** is now the first thing in the way: a name
or a value that is not a word. It stopped 6 to 19% of the runs here, in both
designs.

`eval16/` and `real2/` are development data from now on; the next design
needs `eval17/`.

**The machines.** The login `fmi0` on the GPU node sees three GPUs that the
queue does not manage. The "before" arm of the real batch ran there, on a
server started with `experiments/slurm/serve_direct.sh`, next to the cluster
job.

**Raw data.** experiments/results/E24_eval16.json, E24_eval16_before.json,
E24_real_batch2.json and E24_real_batch2_before.json (its second run), each
with its table. The real cases are in the repository now:
experiments/sets/real1 (the batch of E23 and T28) and real2, with the
licence of the project they come from; the raw data of E23 and T28 too.

---

## T29 — Development: a symbol list with a name that is not a word (2026-11-25)

**Question.** On specs written like real ones a run often stops in the read
step: the symbol list cannot be used, three times in a row. Can our code
repair the list?

**What stops a run.** In the 179 runs of E23, T28 and E24, 28 stopped: 4 for
a label that the read step did not keep (3 of them our parser's fault, fixed
in E23), and 24 for the symbol list:

| What is wrong with the list | Runs | Examples |
|---|---|---|
| a name or a value that is not a word | 20 | `timed out` (13 times), `change:apply`, `.claude`, `add-auth`, 201, `spec-driven`, `Asia/Shanghai` |
| a name declared twice | 2 | the value `zsh` of one symbol and a symbol `zsh` |
| an enum with fewer than two values | 2 | |

All 20 are values of an enum that the document gives in quotes: the model
keeps the spelling of the document.

**The change** (`formalize._usable`, no prompt changes). `eval17/` was written
and committed first (190111a). Before the list is checked:

1. a name or a value that is not a word is made one: every character that is
   not a letter, a digit or "_" becomes "_" (`timed out` to `timed_out`); one
   that would start with a digit gets the name of its symbol in front (201 to
   `answer_status_201`);
2. a value that is also the name of a symbol, or a value of an earlier
   symbol, gets the name of its symbol in front; of two symbols with one name
   the first stays;
3. an enum with fewer than two values becomes a yes/no symbol;
4. a trigger that names a renamed symbol is renamed with it.

The repair leaves all 3,897 symbol lists of the saved runs, examples and
development specs as they are, so no earlier result can move.

**Results on development data.**

| | Before | With the repair |
|---|---|---|
| `eval16/` (2 runs of 24 specs): runs that finished | 42 of 48 (E24) | 48 of 48 |
| planted conflicts found | 19 of 22 | 24 of 24 |
| planted gaps found | 10 of 10 | 12 of 12 |
| clean runs with a conflict, doubtful ones set aside | 4 of 10 | 3 of 12 |
| the second real batch: runs that finished | 14 and 15 of 16 (E24) | 16 of 16 |
| its rules of no use to the checks | 47% and 57% | 60% |

- **Every run finishes.** The build runner of `eval16/`, which finished 3 of
  8 runs, now has `status_reported: Enum {queued, skipped, failed, passed,
  timed_out, cancelled}` and finishes 8 of 8, with its two planted conflicts
  found in 4 of 4 runs.
- **More conflicts are counted on `eval16/`** (403 that were not planted, 211
  before), because that spec now runs: every pair of its rules that report a
  status clashes when the two events happen at once. They are marked
  doubtful, and with those set aside 24 are left (48 before).
- **The real specs that used to stop are hard ones.** With them in, 60% of
  the rules of the batch are of no use to the checks. The repair lets a run
  finish; it does not make its rules translatable (research.md 4.8).

**Frozen** with the commit of this entry. Next: held-out `eval17/` with the
code before and after (E25).

**Raw data.** experiments/results/T29_eval16.json and T29_real2.json, each
with its table.

---

## E25 — Held-out `eval17/`: the repair of the symbol list (2026-11-25)

**Question.** Does the repair of T29 let specs run that it was not built on,
and is what we planted in them found?

**Setup.** `eval17/` was written first (190111a) and the design frozen in
8862ab5. Six specs of 10 scenarios (a deployment tool, an issue tracker, a
DNS service, a payment gateway, a mail queue, a feature-flag service), each
with states, codes, regions or labels in quotes that are not words
(`rolled back`, `in review`, `pending-sync`, `auth-only`, `50-50`,
`kind:bug`, 402), in a clean, a direct, an overlap and a gap version. 2 runs
each, with the code before the repair (commit 190111a, from a git worktree,
on the workstation login) and after it (on the cluster), at the same time.

**Results.**

| | Before | With the repair |
|---|---|---|
| **runs that finished** | **7 of 48** | **48 of 48** |
| planted conflicts found | 4 (of the 4 in the runs that finished) | 22 of 24 |
| planted gaps found | 2 (of 2) | 10 of 12 |
| clean runs with a conflict, doubtful ones set aside | 0 of 1 | 0 of 12 |
| conflicts that were not planted and not marked doubtful | 0 | 3 |
| rules accepted | 72 of 72 | 462 of 492 (94%) |

- **Without the repair five of the six specs never run.** All 41 stops are a
  value that is not a word: `rolled back` and `eu-west` (deployment),
  `pending-sync` (DNS), `rule-match` (flags), `in review` and `kind:bug`
  (issues), `auth-only` (payments), `spam-quarantine` (2 of the 8 runs of
  the mail queue, the only spec that mostly ran).
- **With it every run finishes**, and 22 of the 24 planted conflicts and 10
  of the 12 planted gaps are found. On the mail queue, which ran both ways,
  the result is the same (4 of 4 conflicts).
- **What is missed is the usual translation trouble, not the names**: "starts
  the transfer AND sets the domain state to `transfer-out`" was rejected in
  one run (its translations scattered), and "returns the amount to the card"
  was written as an amount in some translations and as a yes or no in
  others (one conflict missed, and the gap of that spec in 2 of 2 runs).
- **The clean specs are clean this time**: with the doubtful conflicts set
  aside, none of the 12 clean runs reports a conflict. Counted with them
  there are 163 conflicts that were not planted: rules for different
  commands that set the same state ("sets the release state to ...") clash
  when two commands are run at the same moment. All but 3 are marked
  doubtful.

**Decision.** The repair stays: the rule of plan.md 2.1 asked for fewer runs
that stop, and for what is planted to be found no less often in the runs
that finish. `eval17/` is development data from now on; the next design
needs `eval18/`.

**Raw data.** experiments/results/E25_eval17.json and E25_eval17_before.json,
each with its table.

---

## T30 — Development: the translations of a rule vote (2026-11-26)

**Question.** On real specs about half of the rules without an agreed
translation are lost to the choice of symbols (T27): the read step lists a
general and a specific symbol for one outcome, and the eight translations use
different ones. Can the rule be kept with what the translations share?

**The change** (`formalize._try_symbol_vote`, in step 3; no prompt changes). `eval18/`
and `real3/` were written and committed first (050cf17).

```
"WHEN move succeeds THEN display success message with archived name and list of updated specs"
3 x  move_succeeds => success_message_displayed
2 x  move_succeeds => (and success_message_displayed spec_summary_displayed)
1 x  move_succeeds => (and success_message_displayed specs_updated)
1 x  move_succeeds => (and success_message_displayed updated_specs_tracked spec_summary_displayed)
```

1. The vote is taken for a rule whose translations do not agree (ambiguous
   or rejected), and only if no two translations that use the same symbols
   differ in meaning. Two translations with the same symbols and two
   meanings ("= 5" and ">= 5") are two readings of the words: the rule stays
   a question to the author.
2. Our code asks Z3, for each translation, which of the others entail it.
   The strongest translation that more than half of the usable ones entail
   is chosen, and the rule is accepted with it (`"voted": "7/7"` above, for
   the first line). With no such majority the rule stays as it was.
3. A chosen translation that demands nothing rejects the rule as empty
   (T28).

**First on the saved runs** (no LLM; step 3 judged again on the translations
that are in the result files):

| Saved run | Rules accepted before | With the vote | Planted ambiguities that step 3 flags | Accepted by the vote |
|---|---|---|---|---|
| second real batch (T29) | 197 of 487 (40%) | 330 (67%) | | |
| first real batch (E23, before empty rules were rejected) | 219 of 366 (59%) | 246 (67%) | | |
| `eval16/`, `eval17/` | 95%, 93% | 97%, 94% | | |
| `eval7/` to `eval10/`, `eval12/` | 91 to 96% | 92 to 96% | 72 | 5 (3 in `eval7/`, 2 in `eval12/`) |

Without the condition of point 1 the vote would accept 30 of those 72: a
rule that splits 5 to 3 between "= 5" and ">= 5" has a majority too.

**Results on development data** (new runs with the vote):

| | Before | With the vote |
|---|---|---|
| second real batch: rules of no use to the checks | 60% (T29); 47% and 57% (E24) | 110 of 487 (23%) |
| the same translations, judged by the step 3 of before | 255 accepted (52%) | 377 accepted (77%) |
| its conflicts about a change | 13, in 6 of 16 changes | 20, in 8 of 16 |
| `eval17/` (2 runs of 24 specs): planted conflicts, planted gaps | 22 of 24, 10 of 12 (E25) | 22 of 24, 11 of 12 |
| `eval8/` (3 runs of 30 specs): planted conflicts, planted gaps | | 18 of 21, 17 of 18 |
| `eval7/` (3 runs of 24 specs): planted conflicts | | 17 of 18 |
| planted ambiguities of `eval8/` and `eval7/` that the step 3 of before flags on the same translations | 12 and 21 | 11 and 20 |
| the three development specs: expected conflicts | | 14 of 15 |

- **On the real batch three rules in four are now of use to the checks.**
  134 rules were voted on (79 were ambiguous, 55 rejected); 122 are accepted
  and 12 demand nothing. Of the 122, 28 have every usable translation behind
  them and 24 have five of eight.
- **What the vote picks is the common core.** "WHEN user specifies an
  unknown schema THEN the system displays an error listing available
  schemas" split 4 to 4 between `available_schemas_listed` and `(and
  error_displayed available_schemas_listed)`; it is accepted with the first,
  which all eight entail. So a voted rule can say less than its words.
- **More rules give more findings**: 20 conflicts about a change where there
  were 13. We did not read them all. The first two are of a kind we know,
  two rules that can apply at once ("WHEN target archive already exists THEN
  fail" against "`archive --skip-specs` ... proceed directly to moving the
  change"), and both are marked doubtful.
- **Two planted ambiguities are lost**, one in each set. "WHEN a bill has
  been unpaid for 30 days" was flagged before only because one translation
  of seven used another symbol; all seven read it as "30 or more". "A car is
  free ... or the employee is a manager and the trip is longer than 100 km"
  split 5 to 2, and the two used other symbols. Both were then asked about
  in step 6, and the answers sided with the translation.
- **On our own sets little moves**: 2 rules voted on in `eval8/`, 10 in
  `eval7/`, 5 in `eval17/`.

**Frozen** with the commit of this entry (3b691fc). Next: held-out `eval18/`
and `real3/` with the code before and after (E26).

**Raw data.** experiments/results/T30_real2.json, T30_eval17.json,
T30_eval8.json, T30_eval7.json and T30_specs.json, each with its table.

---

## E26 — Held-out `eval18/` and a third real batch: the vote (2026-11-26)

**Question.** Does the vote of T30 make more rules usable on real changes it
was not built on, and what does it cost in planted ambiguities?

**Setup.** `eval18/` and `real3/` were written first (050cf17) and the design
frozen in 3b691fc. The code before the vote (commit 23b977a, from a git
worktree, on the cluster) and after it (on the workstation login) ran at the
same time.

- `eval18/`: six specs of 7 scenarios written like tool specs (a secrets
  tool, a job scheduler, a webhook service, a linter, a migration tool, a
  paging service). Each is clean, has a planted conflict, a planted gap, and
  two planted ambiguities: a limit ("reaches 90 days"), and one of "only
  if", an "if" after two outcomes, or "and ... or ... and". 3 runs each.
- `real3/`: the 16 changes of the real project's pool that were not run yet,
  526 rules. 2 runs each, to see how much two runs differ.

**Results on `real3/`** (the two runs of each arm side by side).

| | Before | With the vote |
|---|---|---|
| runs that finished | 32 of 32 | 32 of 32 |
| rules accepted | 45% and 37% | 71% and 63% (155 and 148 of them by the vote) |
| **rules of no use to the checks** | **54% and 62%** | **28% and 36%** |
| conflicts about a change | 22 and 18 | 34 and 44 |
| of them not marked doubtful | 12 and 11 | 12 and 18 |
| changes with such a conflict | 3 and 4 of 16 | 4 and 6 of 16 |
| gaps about a change | 15 and 20 | 15 and 11 |
| questions about an ambiguous rule of a change | 43 and 40 | 21 and 24 |
| rules of a change reported as not checked | 7 and 11 | 10 and 13 |

- **A quarter more of the real rules take part in the checks.** The two runs
  of one arm differ by 8 points, the two arms by 26.
- **What is left** (341 of the 1,052 rules of both runs, 617 before): for 179
  there is no symbol for what the rule demands (220 before); for 127 the
  translations use different symbols and the vote did not settle it (272);
  for 23 the same symbols are combined differently, which is not voted on
  (13); for 11 only the condition differs (111).
- **The author is asked half as often** about a rule of the change (45
  questions in two runs, 83 before).
- **More rules give more conflicts**: 30 that are not doubtful in the two
  runs, 23 before. 24 of the 30 involve a voted rule. The five we read set a
  rule for the normal case against a rule for a failure that can happen at
  the same time ("WHEN ... the user runs `openspec schemas --json` ... list
  schemas from the store" against "WHEN ... store resolution fails THEN ...
  report the diagnostic and exit"), as the conflicts before did (E23).
  Whether such a pair is a finding or an artefact is the author's call; we
  have no known answer for real specs.

**Results on `eval18/`** (90 runs each arm, all finish).

| | Before | With the vote |
|---|---|---|
| planted conflicts found | 18 of 18 | 18 of 18 |
| planted gaps found | 18 of 18 | 18 of 18 |
| **planted ambiguities found** | **11 of 36** | **11 of 36** |
| a limit ("reaches 90 days") | 0 of 18 | 0 of 18 |
| "only if" | 5 of 9 | 9 of 9 |
| "if" after two outcomes | 5 of 6 | 2 of 6 |
| "and ... or ... and" | 1 of 3 | 0 of 3 |
| rules accepted in step 3 | 595 of 630 | 621 of 630 (23 by the vote) |
| ambiguity flags on rules we did not make ambiguous | 15 | 9 |
| clean runs with a conflict, doubtful ones set aside | 9 of 18 | 10 of 18 |

- **Nothing planted is found less often.** The two arms are separate runs,
  so the kinds move by chance as well; the sum is the same.
- **What the vote did to planted ambiguities.** It took 5 of the 36 planted
  rules (two "and/or", one "if", one "only if", one limit). One was still
  reported, by the question of step 6; four were not. Without the vote such
  a rule (ambiguous in step 3) was reported 4 times in 12, because step 6
  then asks about the two groups and the answers often side with the
  translation. So the vote costs about one planted ambiguity in this set,
  within the rule set beforehand (at most one in ten of those found).
- **A limit worded "reaches N" is never found**, with or without the vote:
  all eight translations read it as "N or more", and the answers of step 6
  agree.
- **Three of the six clean specs are not clean**, as in `eval16/`. Each has
  one rule about a state that cuts across the commands: "WHEN the
  configuration names a rule that does not exist THEN ... exits with code
  2" next to "`lnt check` AND no file has a finding ... exits with code 0";
  "WHEN an applied change was edited afterwards ... exits with code 6" next
  to "`mig up` AND no change is pending ... exits with code 0"; "WHEN a job
  runs for more than 60 minutes THEN the service stops the job" next to
  "starts the job". These three report a conflict in 9 of their 9 clean
  runs, in both arms; the other three in 0 and 1 of 9. A fair finding, and
  our mistake in writing the set.

**Decision.** The vote stays. The rule of plan.md 2.1 asked for fewer rules
of no use on `real3/` (28% and 36% against 54% and 62%), for planted
conflicts and gaps found no less often on `eval18/` (18 of 18 both), and for
at most one planted ambiguity in ten lost (11 of 36 both ways). Written down
as limits: a voted rule can say less than its words, a split that the vote
settles is no longer asked about, and more rules in the checks give more
conflicts between a rule and its special case. `eval18/` and `real3/` are
development data from now on. The next design needs `eval19/`, and a test on
real changes needs changes outside this pool of 48.

**Raw data.** experiments/results/E26_eval18.json, E26_eval18_before.json,
E26_real3.json and E26_real3_before.json, each with its table.

---

## T31 — Development: a second read for the rules that got no symbol (2026-11-26)

**Question.** After the vote one real rule in three is still of no use to the
checks, and for half of those a translation says that the rule demands
nothing (E26): the read step listed no symbol for its outcome. Can those
rules get their symbols afterwards?

**How often it happens** (no LLM; the saved runs, counted with the trigger
below): 172 of the 1,052 rules of the third real batch (E26, with the vote),
30 of 487 of the second (T30). In our own sets: 0 of 630 (`eval18/`), 0 of
492 (`eval17/`), 2 of 450 (`eval8/`), 2 of 378 (`eval7/`), 0 in the larger
project and the development specs, 2 of 1,203 in the 100-requirement spec.

**The change** (`formalize._read_again`, between steps 3 and 4). `real4/` was
written and committed first (118f423).

```
"WHEN file write fails THEN let the error bubble up naturally with file path"
first round    file_write_failed => true                    (and: file_write_failed => (> exit_code 0))
second read    adds  error_bubbles_up_with_path: "The file write error is propagated ... including the file path"
second round   file_write_failed => error_bubbles_up_with_path        8 of 8
```

1. Our code takes the rules that are not accepted after step 3 and have at
   least one translation that demands nothing (`_judge` counts them:
   `demand_nothing`).
2. One more call of the read step, in the form it has for an addition to a
   saved model (`READ_MORE`): the model sees the symbols so far and only
   those rules. One paragraph more (`READ_AGAIN`) tells it that something
   these rules demand has no symbol in the list, and to add a symbol for
   every such fact. Only the symbols it adds are used; the rules keep their
   text and trigger. An answer that cannot be used three times: no second
   read, and the run goes on.
3. Those rules are translated eight more times with the longer list and
   judged again, vote included. A rule takes its new translation only if it
   is accepted now.
4. An added symbol stays only if a translation that was taken uses it. If
   any stays, the question for the assumed facts is asked again with the
   list as it is now.

Point 4 was tightened after the first development runs. In the first
version every added symbol stayed. Told that a symbol is missing, the model
also adds one where none was: for "WHEN a booked vehicle has not checked in
30 minutes before departure ..." in the 100-requirement spec, whose
translations scatter over "=", "<=" and ">=" and two of them demand nothing,
it added `vehicle_not_checked_in` next to `vehicle_checked_in`. No rule took
a translation with it. On the third real batch 24 of the 167 added symbols
were of that kind. With point 4 as it is now, a second read that helps no
rule leaves the run exactly as it was.

**Results on development data.** "Before the second read" is the same run,
counted before step 2 above.

| | Before the second read | After |
|---|---|---|
| third real batch, 526 rules: of no use to the checks | 156 (30%) | 97 (18%) |
| second real batch, 487 rules | 185 (38%) | 107 (21%) |
| second real batch again, with point 4 as it is now (T31b) | 142 (29%) | 117 (24%) |
| for comparison, runs without a second read | third batch 28% and 36% (E26), second batch 23% (T30) | |

| | third batch | second batch | second batch, T31b |
|---|---|---|---|
| runs with a second read | 10 of 16 | 9 of 16 | 10 of 16 |
| rules read again | 71 | 107 | 56 |
| of them, took the new translation | 59 | 78 | 25 |
| symbols added | 167 (24 used by no translation that was taken) | 220 | 98 kept |

- **Within a run the second read brings back 5 to 17 points.** Across runs
  the picture is less clear on the second batch: 23% of no use in one run
  without it, 21% and 24% in two runs with it. The first read differs a lot
  from run to run (29% and 38% of no use before the second read here), and
  the second read repairs most where the first was worst.
- **The added symbols are about one rule.** `openspec_dir_created` was added
  next to `openspec_dir_exists`, `skills_generated_for_specified_tools_only`
  next to `skills_generated`. Such a rule can be written now, but it clashes
  with another rule only through the facts, links and questions of steps 4
  to 6. Whether what is planted is found more often is what `real4/` is for.
- **All 48 runs finish.**
- **Our own specs do not move** (first version of point 4): no second read
  in the 60 runs of `eval18/` (12 of 12 planted conflicts, 12 of 12 gaps, 5
  of 24 ambiguities), the 12 of the development specs (14 of 15 expected
  conflicts) and the 2 of the larger project (6 of 6 and 6 of 6).
- **The 100-requirement spec**, one run of each version: a second read for
  the one rule above in two of the four runs, no translation taken. Its
  planted gap and one planted conflict are found. The other planted
  conflict is missed: the fact "a gate cannot be open and closed" has 4 of
  8 votes. That fact has no majority in two of the three other runs either
  (1 and 4 of 8), in which no symbol was added, so the miss is not the
  second read's; in E14 it had 6 to 8 of 8.

**Frozen** in d5c7685, after T31b. Next: held-out `real4/`, twice, with the
code before and after (E27).

**Raw data.** experiments/results/T31_real3.json, T31_real2.json,
T31b_real2.json, T31_eval18.json, T31_specs.json, T31_mixed.json and
T31_size2.json, each with its table.

---

## E27 — Held-out `real4/`: the second read, and conflicts planted in real specs (2026-11-26)

**Question.** Does the second read of T31 leave fewer rules of no use on real
changes it was not built on, and is a conflict planted in a real spec found?

**Setup.** `real4/` was written first (118f423) and the design frozen in
d5c7685. `real4/`: the 13 changes of the real project that create a new spec
of 14 to 31 scenarios, which the pool of the three batches had left out
because nothing existed before them. Each is there twice: as it is, and with
one scenario of ours that repeats the condition of one of its scenarios and
demands the opposite ("... with a key that does not exist THEN print nothing
AND exit with code 1" against "... THEN print `undefined` AND exit with code
0"). 26 cases, 553 rules, 2 runs each, with the code before the second read
(commit 118f423, from a git worktree, on the cluster) and after it (on the
workstation login).

**Results** (the two runs of each arm side by side).

| | Before | With the second read |
|---|---|---|
| runs that finished | 52 of 52 | 52 of 52 |
| **rules of no use to the checks** | **95 and 91 (17% and 16%)** | **94 and 80 (16% and 14%)** |
| the same two runs, counted before their second read | | 111 and 90 (20% and 16%) |
| rules whose translation demands nothing, both runs | 29 | 8 |
| rules with no symbol for what they demand, both runs | 58 | 17 |
| **planted conflicts found** | **24 of 26** | **22 of 26** |
| the same without assumed facts and links | 15 of 26 | 14 of 26 |
| other conflicts, not doubtful, both runs | 148 | 156 |
| questions about an ambiguous rule, both runs | 176 | 167 |
| rules reported as not checked, both runs | 26 | 7 |
| requests to the LLM for a change | 116 | 121 |

- **The second read does what it was built for, and that is little here.**
  It ran in 19 of the 52 runs, for 39 rules; 27 of them took their new
  translation, and 71 symbols stayed. The rules without a symbol for what
  they demand fall from 58 to 17. But on these specs only one rule in
  twenty lacked a symbol to begin with: they have 14 to 31 scenarios, where
  the cases of the three batches have 30 to 60, and the first read is good
  enough. The share of rules of no use moves by one point, and two runs of
  one arm differ by as much.
- **Conflicts planted in real specs are found**: 46 of 52 over both arms,
  and 29 of 52 without the assumed facts and links. One case is missed in
  all four runs: its planted scenario ("validate all changes and all specs
  AND exit with code 0") was rejected each time, its translations scattered.
- **Two fewer are found with the second read, and it is not the second
  read's doing.** Both are the same case, and neither of its two rules was
  read again. In one run the first read had made the output a number, and
  "print `undefined`" got no usable translation at all. In the other both
  rules were translated and clash, but a third rule ("... with a valid
  top-level key ... exit with code 0") had lost its condition, and the
  solver reports that situation as a conflict of that rule.
- **A rule with no usable translation at all is not read again**: the
  trigger looks for a translation that demands nothing, and here there was
  none to look at. A limit of the trigger.

**Decision.** By the rule of plan.md 2.1 the second read would go: it asked
for fewer rules of no use by more than two runs differ (94 and 80 against 95
and 91 is not that), and for planted conflicts found no less often (22
against 24). It stays all the same, on by default, by the user's rule for
such cases (a version that gains more than it loses is kept, and the loss is
written down): within a run it gains (2 and 3 points here, 5 to 17 on the
longer documents of T31), no loss could be traced to it, it costs 5 requests
in 116, and a second read that helps no rule leaves the run exactly as it
was. What the held-out test shows is no harm and a small gain; the larger
gain is measured only on the data it was developed on. `real4/` is
development data from now on.

**Raw data.** experiments/results/E27_real4.json and E27_real4_before.json,
each with its table.

---

## T32 — What are the conflicts that nobody planted? A reading of 20 (2026-11-26)

**Question.** The plain cases of `real4/` have no planted conflict, and the
runs of E27 report 148 and 156 conflicts on them and their planted twins
that are not marked doubtful. Are they findings?

**Method.** No LLM in the pipeline; a reading. From the first run of each of
the 13 plain cases with the code before the second read, the conflicts that
are not doubtful: 40, in 11 cases. Up to two of each case were drawn, 20 in
all, and read with the two requirements, their formulas, the situation and
the facts each rests on. The reading was done by the assistant that wrote
this entry, not by a person, and nobody has checked it yet.

| | Case | Rules | What it is |
|---|---|---|---|
| 1 | bulk-validation | R7, R18 | a general rule against its exception: "`validate <item-name>` ... validate the specified item" against "GIVEN `<item-name>` exists both as a change and as a spec ... exit with code 1 without performing validation" |
| 2 | bulk-validation | R5, R6 | a general rule against its exception (prompt the user; do not prompt when stdin is not a TTY) |
| 3 | view-dashboard | R4, R11 | artefact, a wrong assumed fact: "Colors cannot be used for items that do not exist in the display" |
| 4 | view-dashboard | R4, R10 | artefact, a situation that cannot happen: no specs exist, and a spec file cannot be parsed |
| 5 | config-command | R9, R12 | artefact, a mistranslation: both rules store the value as a string |
| 6 | artifact-graph | R10, R11 | artefact, a situation that cannot happen: one artifact that generates a single file and a set of files |
| 7 | artifact-graph | R1, R5 | artefact, a situation that cannot happen: a valid schema with two artifacts of the same id |
| 8 | change-manager | R1, R2 | a general rule against its exception (create the directory; throw when it already exists) |
| 9 | change-manager | R2, R4 | two failures at once, and nothing says which error is thrown: the directory already exists, and the name is invalid |
| 10 | artifact-workflow | R2, R27 | artefact, no time: a spinner during loading against the summary after it |
| 11 | artifact-workflow | R6, R7 | a general rule against its exception (list the ready artifacts; say that none is ready) |
| 12 | opsx-archive | R5, R7 | artefact, a situation that cannot happen: tasks.md is read, and tasks.md does not exist |
| 13 | feedback | R1, R4 | a general rule against its exception (create the issue; `gh` is not installed) |
| 14 | feedback | R1, R7 | a general rule against its exception (create the issue; `gh` is not authenticated) |
| 15 | verify-skill | R20, R23 | artefact, a wrong assumed fact: "An agent cannot provide specific, actionable recommendations ... if it is ..." displaying warnings only |
| 16 | verify-skill | R14, R15 | artefact, a situation that cannot happen: no design.md exists, and the implementation follows a design decision |
| 17 | update-workflow | R19, R20 | artefact, a situation that cannot happen: artifacts are still missing, and the artifacts are complete |
| 18 | update-workflow | R3, R17 | artefact, a situation that cannot happen: the artifacts are coherent, and coherence needs an artifact that is missing |
| 19 | version-command | R6, R8 | artefact, a situation that cannot happen: the registry cannot be reached, and it "reports no version newer" |
| 20 | version-command | R1, R3 | a general rule against its exception; the words "when they can be determined" of the general rule are not in its formula |

**Results.**

| What the 20 are | Count |
|---|---|
| a contradiction in the spec that its author would not have meant | 0 |
| a general rule against its own exception | 7 |
| two failure cases at once, with no order between them | 1 |
| an artefact | 12 |
| of them: a situation that cannot happen | 8 |
| of them: a wrong assumed fact | 2 |
| of them: no time in the logic | 1 |
| of them: a mistranslation | 1 |

- **None of the 20 is a real contradiction.** A reader of such a report
  wades through artefacts to find one question worth asking (number 9).
- **The largest group is a situation that cannot happen** (8 of 20). The
  solver lets two conditions hold together that exclude each other by what
  they mean, because nothing in the formulas says so: a file is read and
  does not exist. Most of these conflicts are then made by a question about
  two outcomes (3.13), which is asked for every pair of rules that Z3 thinks
  can apply together.
- **A general rule and its exception** (7 of 20) is how these specs are
  written: the scenario for the normal case does not say "unless".
- **What the solver can tell without the model** (all 40): in 4 the
  condition of one rule is a special case of the other's; in 33 the two
  conditions are two different definite states, so the model could be asked
  whether they can hold together; in 3 a condition is not one definite
  state.

**What follows.** Step 42: before a conflict between two rules with
different conditions is reported as it is, the model is asked whether the
two conditions can hold together (plan.md 2.1). After that, a mark for a
rule against a special case of it.

---

## T33 — Development: can the conditions of two rules that clash both hold? (2026-11-26)

**Question.** Most conflicts that nobody planted in real specs are in a
situation that cannot happen (T32). Can the model say so when it is asked
about the two conditions, without calling a real conflict impossible?

**The change** (`probe.conditions`, check 5 of step 6, after the other four).
`eval19/` and `real5/` were written and committed first (6f1363e).

```
R5   "WHEN agent reads tasks.md AND incomplete tasks are found THEN display warning ..."
R7   "WHEN tasks.md does not exist THEN proceed without task-related warning"
asked     A: TRUE tasks_md_read, FALSE all_tasks_complete     B: FALSE tasks_md_exists     can both be the case?
answers   6 of 8 "impossible" (7 of 8 in round 1 below): "A file cannot be read if it does not exist."
fact      (not (and <condition of R5> <condition of R7>))      between R5 and R7, about: conditions
```

1. Our code takes the pairs of rules that can apply together by the facts so
   far, cannot both be obeyed there, and do not react to two different
   events: the pairs that would be reported as a conflict that is not
   doubtful. Of those it keeps the ones whose conditions are two definite
   states, each saying something the other does not (`_clashing_pairs`).
2. The model is asked eight times whether the two conditions can both be
   the case. It sees what only one condition says and what only the other
   says, as facts with their descriptions, and no requirement.
3. More than half "impossible": an assumed fact. `checks.py` then marks a
   conflict proven from the rules alone as doubtful, and does not find one
   that needs an assumed fact.

The new facts are marked (`about: conditions`), so every run is scored with
and without them, and the question can be asked on saved runs
(`evaluate --rescore FILE --conditions-base-url URL`).

**Round 1: the question asked with the prompt of check 4** (saved runs;
"found" is with doubtful conflicts set aside).

| | Planted conflicts found, without and with | Planted pairs asked about, called impossible | Conflicts nobody planted, not doubtful, without and with |
|---|---|---|---|
| `real4/` (E27, 52 runs) | 22 and 22 of 26 | 0 (the planted ones have one condition) | 156 and 125 |
| third real batch (E26, 32 runs) | | | 30 and 26 about a change |
| `eval8/` | 18 and 15 of 21 | 12, 3 | 0 and 0 |
| `eval17/` | 20 and 18 of 24 | 6, 2 | 2 and 2 |
| `eval7/`, `eval12/`, `eval16/`, the larger project | 17 of 18, 34 of 36, 20 of 24, 6 of 6, each both ways | 36, 0 | no change |
| the development specs, a full run | 14 and 11 of 15 | 12, 3 | |

- **On the real specs it marks what it should.** 209 pairs were asked about
  in the 52 runs of `real4/`, and 65 called impossible. The 14 we read are
  all excluded by the meaning of the words: "A file cannot be read if it
  does not exist", "Artifacts cannot be both incomplete and complete at the
  same time".
- **It also marks real conflicts**, all of one kind: something happens while
  the system is in a special mode. "A server in maintenance mode does not
  allow clients to submit messages", for the planted rule "WHEN the server
  is in maintenance mode THEN the server does not put any message in the
  queue"; "An out-of-service machine cannot accept a container insertion";
  and, in the order example of the Kiro blog, "An order cannot be both
  submitted and canceled and refunded at the same time", for R1 against R5.
  The model assumes a system that behaves.

**Round 2: a prompt of its own** (`CONDITIONS_SYSTEM`). It says that
"impossible" means excluded by the meaning of the words alone, and that a
state in which something should not happen, is not allowed or would be
unusual does not make it impossible: "Do not assume that the system or its
users prevent anything, or that anything succeeds." Its examples (a candle,
a jar, a lawn) are in no evaluation set.

| | Planted conflicts found, without and with | Planted pairs asked about, called impossible | Conflicts nobody planted, not doubtful, without and with |
|---|---|---|---|
| `real4/` | 22 and 22 of 26 | 0 | 156 and 129 |
| `eval8/` | 18 and 18 of 21 | 12, 0 | 0 and 0 |
| `eval17/` | 20 and 20 of 24 | 6, 0 | 2 and 2 |
| `eval7/`, `eval12/`, `eval16/` | as in round 1 | 32, 0 | no change |
| the development specs, a full run | 14 and 11 of 15 | 12, 3 | |

- **The planted conflicts of our own sets are left alone**: 50 pairs asked
  about, and not one of the 400 answers says "impossible".
- **Most of the gain stays**: 54 of the 209 real pairs are called impossible
  (65 in round 1), and 27 conflicts fewer are reported as they are.
- **The order example of the Kiro blog is still marked**, in 3 of 3 runs,
  with 7, 7 and 8 answers of 8: "An order that has been canceled and
  refunded cannot currently be an active submitted order with available
  inventory." The conflict of R1 and R5 stays in the report, as doubtful.
  This is the known loss of the frozen design.

**Frozen** after round 2, with the commit of this entry. Next: held-out
`eval19/` and `real5/`, each run scored with and without the new facts (E28).

**Raw data.** experiments/results/T33_*.json (round 1) and T34_*.json (round
2). Those of the saved runs are small files that name the runs they belong
to; T33_specs, T33_size and T34_specs are full runs. Each has its table.

---

## E28 — Held-out `eval19/` and `real5/`: can the conditions of two rules that clash both hold? (2026-11-26)

**Question.** Does the question of T33 mark the conflicts in a situation that
cannot happen, on specs it was not built on, and does it leave the conflicts
alone that we planted between rules whose conditions can hold together?

**Setup.** `eval19/` and `real5/` were written first (6f1363e) and the design
frozen in 9309554. One arm: the new facts are marked, so each run is scored
with them and without them, and "without" is the pipeline before the step.

- `eval19/`: six specs of 8 scenarios (a playlist service, a greenhouse
  controller, a library hold shelf, a stadium gate, a photo archive, a
  freezer monitor). The clean version holds two scenarios whose conditions
  exclude each other by their meaning, and that set one thing to two values
  ("WHEN a playlist has no tracks THEN ... sets the cover ... to `blank`",
  "WHEN the first track of a playlist has an album image THEN ... to
  `album`"). The other versions add a direct conflict, a conflict under a
  mode of the system ("WHEN the stadium is being evacuated THEN the gate
  issues no re-entry pass"), a conflict under a state of the same thing
  ("WHEN the account of the reader is blocked for unpaid fines THEN ..."),
  or remove one of two complementary scenarios. 3 runs each, on the cluster.
- `real5/`: the last 8 unused real changes that create a new spec (seven of
  11 to 13 scenarios, one of 45), each as it is and with one scenario of
  ours whose condition is a mode or a flag of its own ("WHEN a pull request
  carries the label `docs-only` THEN the CI SHALL NOT prevent merging").
  2 runs each, on the workstation login.

**Results on `eval19/`** (90 runs, all finish; "found" is with doubtful
conflicts set aside).

| | Without the question | With it |
|---|---|---|
| planted conflicts found | 48 of 54 | 48 of 54 |
| direct | 18 of 18 | 18 of 18 |
| under a mode, under a state of the same thing | 15 and 15 of 18 | 15 and 15 of 18 |
| **clean runs with a conflict** | **11 of 18** | **0 of 18** |
| **conflicts that nobody planted** | **97** | **19** |
| the two scenarios made for it, reported as a conflict that is not doubtful | 58 of 90 runs | 2 of 90 |
| planted gaps found | 18 of 18 | 18 of 18 |

- **The pair it was made for is marked**: asked about it 58 times, the model
  called it impossible 56 times ("A playlist with zero tracks cannot have a
  first track.", in the words of one answer).
- **No planted conflict is touched.** The 30 planted pairs it was asked
  about were all called possible. The 6 planted conflicts that are doubtful
  either way are those of the greenhouse: "the price of electricity is at
  its daily peak" and "the heater is in its yearly service" were read as
  events, and a conflict between two events is doubtful (the limit of 3.7).
- **It calls 27 other pairs impossible**, and 22 conflicts fewer of that
  kind are reported as they are. 15 of the 27 are one pair of the hold shelf
  that we had not seen: "a reader places a hold" against "a reader has no
  holds". The model says that whoever places a hold has one; by the clock
  that is the moment after.

**Results on `real5/`** (32 runs, all finish).

| | Without the question | With it |
|---|---|---|
| planted conflicts found, doubtful ones counted | 10 of 16 | 10 of 16 |
| planted conflicts found, doubtful ones set aside | 6 of 16 | 6 of 16 |
| **conflicts that nobody planted, not doubtful** | **63** | **56** |
| the same, doubtful ones counted | 87 | 80 |

- **It asks about 66 pairs and calls 10 impossible**, 5 different ones. Read:
  - right, by the meaning of the words (7 of the 10): "all artifacts are
    completed" with "an artifact is blocked" (4 times); "config.json ...
    contains invalid JSON" with "config.json contains fields not in the
    current schema" (3 times);
  - wrong (3 of the 10): two flags or modes of one command that a user can
    give together. "The --default and --no-default flags are mutually
    exclusive and cannot both be provided in the same command"; `--force`
    with interactive mode; `--no-default` with a user who confirms the
    default. What the tool does then is a fair question, and it is now
    marked doubtful. The prompt says not to assume that users prevent
    anything; here the model did.
- **The planted conflicts are left alone**: 6 pairs asked about, 48 answers
  "possible".
- **A conflict planted under a condition of its own is harder to find in
  real text than one with a copied condition** (10 of 16 here, 46 of 52 in
  E27), and not because of this step:
  - 4 of the 10 are marked doubtful: the planted condition, a mode ("the
    loader runs in lenient mode"), was read as an event, and a conflict
    between two events is doubtful;
  - 4 of the 6 misses are a rule without an agreed translation (in one case
    the returned path is a number in some answers and a name in others);
  - 2 are two symbols for one thing: `build_output_displayed` and
    `no_build_output_displayed`, with no fact between them.

**Decision.** The question stays, on by default: the rule of plan.md 2.1
asked for fewer conflicts that nobody planted on both sets (19 against 97,
56 against 63) and for at most one planted conflict in ten lost (none is).
Written down as limits: in the order example of the Kiro blog it marks R1
against R5 as doubtful (T33); it calls two flags of one command impossible
(3 of its 10 marks on `real5/`); and it costs one question for each pair of
rules that clash, about 2 for a real change and 1.5 for a spec of ours.
`eval19/` and `real5/` are development data from now on.

**Raw data.** experiments/results/E28_eval19.json and E28_real5.json, each
with its table.

---

## T35 — A conflict between a rule and a special case of it says so (2026-11-26)

**Question.** A third of the conflicts that nobody planted in real specs set
a general rule against its own exception (T32). The solver can prove that
form. How many conflicts have it?

**The change** (`checks._mark_special_cases`, `explain.py`; no LLM, no
prompt). For a conflict between two rules, Z3 is asked whether the condition
of one entails the condition of the other. If it does, and not the other way
round, and the general rule has a condition at all, the finding gets
`special_case: {general, special}`, a remark in its title and one sentence
in what was proven:

```
## 6. Conflict (if the assumed facts hold, R2 is a special case of R1)
R1  "WHEN createChange(projectRoot, 'add-auth') is called THEN the system creates openspec/changes/add-auth/ directory"
R2  "WHEN createChange(projectRoot, 'add-auth') is called and openspec/changes/add-auth/ already exists THEN the system throws an error ..."
"R2 applies only where R1 applies: its condition is a special case of the condition of R1.
 If R2 is meant as an exception, R1 does not say so."
```

It is a remark, not a doubt: the conflict is counted as before. A rule that
always applies ("THE system SHALL NOT ...") is left out, because every rule
is a special case of it; so the two examples of the Kiro blog keep their
titles. Two rules with the same condition get no remark.

**How often** (saved runs, scored again; nothing was tuned on them).

| Runs | Conflicts that nobody planted, not doubtful | With the remark | Planted conflicts with the remark |
|---|---|---|---|
| `real5/` (E28, with the question of step 42) | 56 | 22 | 0 of 10 |
| `real4/` (E27, the code before the second read) | 148 | 26 | 1 of 24 |
| `eval19/`, `eval17/`, `eval12/`, `eval8/`, the larger project, the development specs | 51 | 0 | 0 of 151 |

- **On real specs one conflict in three to six has the form**: mostly a
  command and its fallback ("WHEN executing `openspec show` without
  arguments THEN prompt user ..." against "GIVEN stdin is not a TTY ...
  WHEN executing `openspec show` without arguments THEN do not prompt ...").
- **None of ours has it.** Our planted conflicts repeat a condition or set
  two unrelated conditions against each other. The one planted conflict
  with the remark is a translation in which the copied condition lost a
  part.
- **With steps 42 and 43**, of the 63 conflicts that `real5/` reported as
  they were, 7 are doubtful now, 22 carry this remark, and 34 are left as
  they were.

No new set was written for this: the remark changes no count and has no
setting, and the runs it was measured on were made before it existed.

---

## T36 — A first trial on the specs of an agent system (2026-11-26)

**Question.** The tool is meant for the specs of an agent system: an
orchestrator and specialist agents that call tools. What does it report on
such a project as it is?

**The project.** TestingTheAgents (https://github.com/unibuc-cs/TestingTheAgents,
folder `trace-eval/openspec`, commit f6cb12b): 33 spec files in the OpenSpec
format with 465 scenarios, and four open changes that each add a workflow. Its authors say which can be
built: three can, and one cannot, for four reasons that they list. One is a
plain contradiction between two rules of the change (two contracts for one
function). Two set the change against rules of other spec files (an approval
that an existing rule demands, a hand-over that existing rules forbid). The
fourth is arithmetic over a whole run (a batch of 60 against step budgets of
12 and 40). The project is a repository of its own, and the runs on it are
not kept in this one; `experiments/agents/` says how to make them again.

**How it was run.** The project is too large for one document, so each
change was put next to one existing spec file at a time, and once alone: 79
small projects, run with the code as it was (`experiments.evaluate`, the
change that cannot be built twice, the others once).

| Change | Runs | Conflicts about it, not doubtful | Runs with one |
|---|---|---|---|
| cannot be built | 40 | 51 | 34 |
| can be built, first | 20 | 16 | 11 |
| can be built, second | 19 | 25 | 11 |
| can be built, third | 20 | 10 | 8 |

- **The contradiction between two rules was found in 27 of 40 runs.**
- **A conflict that is not there was found in 23 of 40**: two step budgets
  with names that differ by one word. The link step restated the rule about
  one as a rule about the other, 8 answers of 8, and the check of the link
  confirmed it, because its question does not show the rule's own symbol.
- **The approval conflict was found once, and marked doubtful**: its two
  rules react to two different calls, "two events at the same moment". The
  rules of such a spec are about a whole run.
- **The changes that can be built got as many conflicts.** Almost all are
  between two examples: scenarios that describe one request under two
  fixtures, read as two general rules.
- **The questions about pairs of outcomes stopped at their limit** of 40
  pairs in 19 of the 40 runs, with up to 290 pairs left.
- The hand-over and the arithmetic were not found.

**What followed.** The plan of step 44 (plan.md 2.1), written before any
code, and `eval20/`, a set of our own with the same properties in other
domains.

---

## T37 — Development: the same trial with the code of step 44 (2026-11-26)

**Question.** Do a whole run as the situation, the mark for examples and
the second question for links do on the project what they were planned for?

**How it was run.** The same 79 small projects, with `--whole-run` and
`--examples` (the pattern of the project's own mark for an example). The
code was the plan of 2.1, before its one refinement.

**What the plan gave, and the refinement.** The wrong conflict between the
two budgets went from 23 runs to 1: in the 40 runs of the change that cannot
be built, 106 of 232 links were asked about with both symbols, and 99 of
those were rejected. The contradiction between two rules was found in 32 of
40 runs. But that change now had 73 conflicts, not 51: 34 set an example
against a rule, almost all an example of an existing spec against a rule of
the change. In each, the questions about two outcomes (asked of such pairs
now, since both can be in one run) had called the outcome of the example
and the outcome of the rule impossible together, and the situation mixed
the two: the concrete case of the example, taken to be also a run of the
new workflow. The plan had marked a conflict between examples only. The
mark became: a conflict with an example is doubtful unless the example's own
case, its condition and what it demands, entails the conditions of the other
rules (`checks._mark_examples`; Z3, no question). Scored again on the same
runs:

| Change | Runs | Conflicts about it, not doubtful: before step 44 (T36) | With step 44 | Doubtful with step 44, all marked for an example |
|---|---|---|---|---|
| cannot be built | 40 | 51 (in 34 runs) | 39 (in 34 runs) | 51 |
| can be built, first | 20 | 16 (in 11 runs) | 4 (in 4 runs) | 22 |
| can be built, second | 19, then 18 | 25 (in 11 runs) | 5 (in 5 runs) | 23 |
| can be built, third | 20 | 10 (in 8 runs) | 1 (in 1 run) | 19 |

- **Of the 39, 32 are the contradiction between two rules**, and one more is
  the missing approval in another form (a tool that stays guarded against an
  example in which it runs with no approval). The other six are artefacts:
  three give one attribute to every call of a run ("the agent that made the
  call", "the token it carried"), where two rules speak of two different
  calls.
- **The approval conflict itself is found in one run of two, and is now
  doubtful.** It sets a rule of another spec against an example of the
  change, and nothing in the example's formulas says that its run has a
  plan and a successful call of the kind the rule is about. The report
  shows it with that reason.
- **The limit of 40 pairs is reached in 39 of 40 runs** (93 of 98 in all):
  with a whole run as the situation, a document of about 30 rules has some
  175 pairs. The pairs with a rule of the change come first, so the limit
  now cuts among them.
- The hand-over and the arithmetic are still not found.

One run of 99 stopped: the model declared one name twice.

---

## E29 — Held-out `eval20/`: specs about the runs of an agent system (2026-11-26)

**Question.** Three parts of step 44 act on a project of any size: a whole
run as the situation, the mark for examples, and the second question about
a link. Do they do on specs they were not built on what they did on the
project of T37?

**The set** (`eval20/`, written and committed before any code). Four
projects about an assistant that calls tools: a dispatcher of parcels, a
travel assistant, a lab assistant, a bank's support assistant. Each has a
setting, rules about calls ("WHEN a call of `ship_parcel` succeeds in a run
with a plan THEN an earlier call of `request_signoff` in the run was
approved") and examples, whose names start with "Example:". Each has four
changes:

| Change | What it adds | Expected |
|---|---|---|
| clean | three examples of one request under three conditions, and a rule about a call | nothing |
| cross | a rule about one kind of run ("WHEN an express request is handled in a run THEN `request_signoff` is not called in the run"), which forbids what an existing rule demands when another call succeeds in such a run | that conflict |
| direct | two rules about one function that cannot both hold | that conflict |
| twins | a setting whose name differs from an existing one by a word (`shipping.max_parcels`, `shipping.max_batch_parcels`), with another value | nothing |

**The rule, set before the build** (plan.md 2.1). With doubtful conflicts
set aside and the two options given: the "cross" conflicts are found more
often than without, the "clean" and "twins" changes get fewer conflicts, and
the "direct" conflicts are found no less often. And with the options not
given, `eval12/` gives what it gave.

**Result.** 16 changes, 3 runs each: once with the code before step 44, once
with the frozen code and `--whole-run --examples "^Example:"`. Doubtful
conflicts are set aside. The last three columns are the runs of step 44
scored again with one part switched off (`E29_eval20_before`, `E29_eval20`).

| | Before step 44 | Step 44 | a run read as one moment | examples read as rules | links not asked about twice |
|---|---|---|---|---|---|
| "cross" conflicts found | 0/12 | 12/12 | 0/12 | 12/12 | 12/12 |
| "direct" conflicts found | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 |
| "clean" changes with a conflict about them (conflicts) | 6/12 (6) | 0/12 | 0/12 | 11/12 (21) | 0/12 |
| "twins" changes with a conflict about them (conflicts) | 11/12 (11) | 0/12 | 0/12 | 0/12 | 9/12 (9) |
| other conflicts about a change with a planted one | 0 | 0 | 0 | 12 | 0 |

- **The rule is met on every point**, and each part does one thing. Read as
  one moment, all 12 "cross" conflicts are doubtful, as they were before.
  With the examples read as rules, 11 of the 12 clean changes have a
  conflict about them. Without the second question, 9 of the 12 changes
  that only add a setting have one.
- **The examples.** In the default configuration 34 conflicts about the
  changes are doubtful, and every one is marked because its situation says
  more than an example does: 22 on the clean changes and 12 on the cross
  ones. The 12 are the example of the cross change ("WHEN dana sends an
  express request for the parcels k1, k2 and k3 THEN the plan is written
  once AND `ship_parcel` succeeds three times") against an existing example
  or rule. No planted conflict got the mark.
- **The second question.** 51 of 131 links moved a rule's demand to another
  symbol and were asked about twice. On the "twins" changes that is 26
  links: the first question had confirmed 15 of them, and the second
  rejected all 26. On the "cross" changes it confirmed 17 of 18, among them
  the link that the planted conflict needs ("an earlier call was approved"
  means that there was a call).
- **The price.** With a whole run as the situation, the pairs of two
  happenings are asked about too: 1,530 pairs of outcomes against 74, and
  55 assumed facts from them against 9. A change costs 87 requests and
  51,065 tokens written, against 55 and 27,691. The wrong ones among those
  facts are what the examples' conflicts rest on ("A parcel's state must
  change when a return is booked and subsequently cancelled", for an
  example against the rule that a lookup changes nothing).
- **Gaps are as before**: 23 about the changes, 21 before, and 8 and 9 of
  the 24 changes that should give nothing have one.
- **`eval12/`, with no option** (`E29_eval12`): 34 of 36 planted conflicts,
  as in E18, and 4 of 18 clean runs with a false alarm, where E18 had 3. No
  part of step 44 caused the difference: the only part that acts without an
  option is the second question, and the row without it is the same in
  every column.

**Decision.** Step 44 stays as it was frozen. All twenty sets are
development data now.

---

## T38 — The tool itself on the project: four changes, each in parts (2026-11-26 and 27)

**Question.** T36 and T37 put each change next to one spec file by hand.
What does `speccheck --change` report on the project's own folder?

**How it was run.** `speccheck --change <the change> --whole-run --examples
"^use: scenario$"` (the project's mark for an example), with the frozen code
of step 44, once for each change; the commands are in README.md and in
`experiments/agents/`. With a change applied the project has 474 to 479
scenarios, so each was checked in 32 or 33 parts, formalized at the same
time on two GPUs: 31 to 55 minutes for a change. 4 of the 131 parts could
not be formalized: the read step returned the rules of the change alone,
twice. All four are specs of the project's test harness. The report names
them.

**What the first reports showed** led to step 45 (E30): the contradiction
that the authors name was there, "found in 18 of 32 parts", and a change
that can be built had a conflict found in 21 of 32, an existing example
against a new variant of it.

**The reports with the code of step 45.** The saved parts were checked
again (the model is asked only for the wording): against all 33 spec files,
and against the 24 of the application alone (`--against`), without the 9
that describe the test harness.

| Change | Against | Parts | Conflicts, not doubtful | Among the rules of the change (parts that found each) | With a rule of another spec file | Doubtful, all marked for an example |
|---|---|---|---|---|---|---|
| cannot be built | the application | 24 | 6 | 3 (16, 2 and 1 of 24) | 3 | 18 |
| can be built, first | the application | 24 | 5 | 2 (1 and 1 of 24) | 3 | 33 |
| can be built, second | the application | 23 | 3 | 1 (1 of 23) | 2 | 43 |
| can be built, third | the application | 24 | 1 | 0 | 1 | 16 |
| cannot be built | all spec files | 32 | 10 | 4 (18, 2, 1 and 1 of 32) | 6 | 18 |
| can be built, first | all spec files | 33 | 14 | 2 (2 and 1 of 33) | 12 | 35 |
| can be built, second | all spec files | 32 | 4 | 2 (1 and 1 of 32) | 2 | 45 |
| can be built, third | all spec files | 30 | 1 | 0 | 1 | 18 |

- **The contradiction between two rules is found in 16 of 24 parts** (18 of
  32), with the remark that one rule is a special case of the other, and an
  explanation that says the system cannot be built as written. Nothing
  else among the rules of any change is found in more than 2 parts. That
  count is what tells the four changes apart; the number of conflicts does
  not.
- **The conflicts with a rule of another spec file are artefacts**, those
  we read. Each is found in one part. Most rest on one assumed fact from
  the question about two outcomes, between two rules about two unrelated
  happenings of one run ("A run cannot have a maximum tool call count of 40
  if no tools were called"). The others give one attribute to a whole run
  that belongs to one call or one function: the token a call carried, the
  file a function is defined in. The specs of the test harness add 3 and 9
  of them, which is why `--against` exists.
- **Of the four reasons that the authors give, one is found.** The missing
  approval, which T37 found in one run of two and marked doubtful, is not in
  these reports. It is a chain of three rules: a run of the new workflow
  takes a page down in a plan, the existing rule then demands an approved
  request, and the change says that such a run asks nobody. No two of the
  three clash by themselves, and nothing in the formulas says that an
  approved request is a request. The hand-over and the arithmetic are not
  found either. The rule that carries the batch size has no agreed
  translation in 15 of 24 parts.
- **16 to 45 conflicts for a change are doubtful**, every one because its
  situation says more than an example does. They are in the report, after
  the others.
- 5 to 8 rules of a change are reported as ambiguous, and up to 3 as not
  checked, each with the number of parts. No report has a gap: a gap about
  the change must be in every part.

---

## E30 — Held-out `eval21/`: every example of a conflict must describe its situation (2026-11-27)

**Question.** The tool itself was run on the four changes of the project of
T36, each in 32 or 33 parts (T38). A change that can be built got a
conflict "found in 21 of 32 parts": an existing example against an example
that the change adds, of the same test case, the second "while" one more
thing is true. Read as rules the second is a special case of the first. The
mark of step 44 was not given, because one of the two examples, the second,
describes the whole situation. Should every example of a conflict have to?

**The change** (step 45, `checks._mark_examples`; Z3, no question). A
conflict with examples counts as it is only when every example among its
rules describes its situation: its condition and what it demands, with the
assumed facts, entail the conditions of the other rules. The existing
example does not say what its variant adds, so the two are two cases. The
finding names the examples that fall short (`beyond_example`).

**The set** (`eval21/`, written and committed before the change). Four more
projects about an assistant that calls tools: a library, a garage, a
pharmacy, an irrigation system. Each has a rule about a call ("WHEN a call
of `lend_book` succeeds THEN an earlier call of `check_card` in the run
succeeded") and one example with no condition of its own ("Example: a book
is lent: WHEN mira asks to borrow book b12 THEN `lend_book` is called once
AND the answer gives the due date"). Three changes each, all of which add
examples:

| Change | What it adds | Expected |
|---|---|---|
| variant | two more cases of the request of the existing example, each under a condition of its own ("WHEN the same request runs while b12 is reserved for another reader THEN `lend_book` is never called ...") | nothing |
| same | an example with the words of the existing one in its WHEN part and the opposite outcome ("WHEN mira asks to borrow book b12 THEN `lend_book` is never called ...") | that conflict |
| breaks | an example that breaks the rule about the call by what it demands itself ("WHEN mira sends a quick request for book b12 THEN `lend_book` succeeds once AND `check_card` is never called") | that conflict |

**The rule, set before the change** (plan.md 2.2). With doubtful conflicts
set aside and the same runs scored both ways: the "variant" changes have a
conflict about them less often than when one example is enough, and the
conflicts of the "same" and the "breaks" changes are found no less often.
And the saved runs of `eval20/` (E29), scored again, give what they gave.

**Result.** 12 changes, 3 runs each, with `--whole-run --examples
"^Example:"` (`E30_eval21`). Doubtful conflicts are set aside.

| | Every example (step 45) | One example is enough (step 44) | Examples read as rules |
|---|---|---|---|
| "variant" changes with a conflict about them (conflicts) | 0/12 | 3/12 (3) | 11/12 (20) |
| "same" conflicts found | 5/12 | 5/12 | 5/12 |
| "breaks" conflicts found | 4/12 | 4/12 | 10/12 |
| other conflicts about a change with a planted one | 0 | 0 | 3 |

- **The rule is met.** The three conflicts that step 44 left on the
  "variant" changes are the existing example against its new variant, in
  the three runs of one project. The runs of `eval20/`, scored again, give
  the numbers of E29 in every row.
- **What the set shows besides, which the rule did not ask.** A conflict
  between an example and a rule is found in 10 of 12 runs, and in 6 of the
  10 it is marked doubtful, with either step. The example says "`start_repair`
  succeeds once", the model wrote that as a count, `(= start_repair_called_count 1)`,
  and the rule is about `start_repair_succeeded`: nothing in the formulas says
  that the first means the second, so the example does not make the rule
  apply. The mark for examples costs these.
- **Two examples of one case are found in 5 of 12 runs**, with or without
  the mark. In all 7 misses the two have the same condition, and "called
  once" and "never called" became two symbols: a count that is 1, and "the
  call did not succeed", a symbol that the model took over from the rule
  about the call. Asked whether the two can hold together, 7 or 8 of 8
  answers say that they can: a call can be made and fail.
- Read as rules, the examples give a conflict on 11 of the 12 changes that
  only add cases.
- A change of these projects costs 43 requests.

**Decision.** Step 45 stays. An example that breaks a rule by its own words
is the open point: it is found, and marked doubtful more often than not.

---

## T39 — Development: does what one rule demands make another rule apply? Four forms of one question (2026-11-27)

**Question.** One reason why a change of TestingTheAgents cannot be built is
a chain of three rules (T38): a run of the new workflow takes a page down in
a plan; an existing rule then demands that an earlier request for approval
was approved; the change says that no such request is made in such a run. No
two of them clash by themselves. The checks connect what two rules demand
(links, the question about two outcomes) or their two conditions, never what
one demands with the condition of another. Step 46 asks that (plan.md 2.3).
In which form?

**How it was tried.** The pairs are chosen by Z3: a pair (a, b) is asked
about when, where a applies, b cannot apply as well without a clash between
the two. For each part of the condition of b that a does not settle, the
model is asked 8 times. The check was added to saved runs, so that only the
form of the question differs: the runs of `eval20/` (E29) and `eval21/`
(E30) with `--rescore ... --applies-base-url` (files `T39`, `T39b`, `T39c`,
`T39d`), and the saved parts of the four changes of the project (T38).

| Form of the question | `eval20/`: runs on changes that should give nothing, with a conflict | `eval21/`: examples that break a rule, found and not doubtful | The project: the step from "approved" to "requested" | The project: steps said yes to with a rule of the change, for its four changes |
|---|---|---|---|---|
| 1. the question of check 4 on the symbols: "A: what a demands. B: the part is not the case. Can both hold?" | 1 of 24 | 4 of 12 | 6 of 8 answers | 3, 19, 24, 3 |
| 2. a prompt of its own on the symbols: "Does A say that B is the case?", and what a system would merely need is a "no" | 0 of 24 | 4 of 12 | 4 of 8: not taken | 0, 2, 5, 0 |
| 3. the question of check 2: the words of a, and a situation with the condition of a and the part not the case | 0 of 24 | 10 of 12 | 8 of 8 | 17, 21, 29, 1 |
| 4. the words of a, the prompt of its own, and the part alone as fact B | 0 of 24 | 10 of 12 | 8 of 8 | 2, 6, 15, 3 |

- **Form 1 takes what a system needs for what the words say.** "(the answer
  gives the return label) → `find_parcel` succeeded", 8 of 8: "For the
  system to provide a specific return label in the answer, it must have
  successfully identified the parcel". On `eval20/` it gave a conflict to a
  change that should have none, and 8 conflicts among the existing rules.
- **Form 2 is clean and gains nothing.** The symbols of a demand can say
  less than the requirement. "`start_repair` succeeds once" had become a
  count of calls, and the model is right that a call can be made and fail.
  On the project, the demand that an earlier request for approval in the
  run was approved had become a symbol about an approval that was granted,
  and half of the answers said that an approval can come from an earlier
  request or in another way.
- **Form 3 reads the requirement, and then judges too much.** With the
  words, the examples of `eval21/` are found: "The requirement explicitly
  states that 'start_repair succeeds once'" (8 of 8, in 6 runs). But shown
  the condition of a as a situation, the model also called situations
  impossible for those facts (a list that is empty in the situation, where
  the requirement names what the list must hold). On the project it said
  yes to 17, 21 and 29 steps for three of the changes.
- **Form 4 keeps what each round taught**: the words of the requirement, the
  prompt that says what does not count, and the one fact alone. On
  `eval20/` and `eval21/` every step it says yes to is right (4 and 6, all
  8 of 8), and no change that should give nothing gets a conflict.
- **On the project**, with form 4, the four changes have 7, 5, 4 and 1
  conflicts that are not doubtful, against 6, 5, 3 and 1 without the check.
  The one more of the change that cannot be built is the missing approval,
  between the rule of another spec file and the rule of the change. The one
  more of a change that can be built sets a rule of the change against an
  example of it.
- **The limit of 40 questions is reached often on the project.** With only
  the pairs that have a rule of the change, 2,008 of 5,004 questions were
  left out.

**Decision.** Form 4 is frozen for the held-out test (`eval22/`). When a
change is checked, only the pairs with one of its rules are asked about.

---

## E31 — Held-out `eval22/`: does what one rule demands make another rule apply? (2026-11-27)

**Question.** Does check 6, in the form that T39 froze, find a contradiction
that is a chain of three rules, on specs it was not built on, without saying
yes where the words do not?

**The set** (`eval22/`, written and committed before the check). Four more
projects about an assistant that calls tools: a hotel's front desk, a box
office, a car rental, a clinic. Each has two rules about calls. One demands
an earlier approved call in the same run ("WHEN a call of `check_in_guest`
succeeds in a run with a plan THEN an earlier call of `ask_manager` in the
run was approved"), the other a state from before the run ("WHEN a call of
`refund_stay` succeeds THEN the guest's card was verified at check-in").
Three changes each:

| Change | What it adds | Expected |
|---|---|---|
| chain | "WHEN a call of `ask_manager` is made THEN the run is not a late-arrival run", and a rule about a check-in in such a run. In a late-arrival run with a plan in which a guest is checked in, the first rule demands an approved call and this one forbids the call. No two rules clash by themselves | the conflict between the existing rule and the first rule of the change |
| breaks | an example that breaks the existing rule by what it demands itself: "... THEN the plan is written once AND `check_in_guest` succeeds once AND `ask_manager` is never called" | that conflict, not doubtful |
| near | the form of the chain for the second rule: "WHEN a call of `verify_card` is made THEN the run is not a refund run". The card "was verified at check-in", which does not say that `verify_card` is called in this run | nothing |

**The rule, set before the build** (plan.md 2.3). With doubtful conflicts set
aside and the same runs scored with and without the facts of check 6: the
"chain" conflicts are found more often, the "breaks" conflicts no less
often, the "near" changes have a conflict about them no more often. And
asked on the saved runs of `eval20/` and `eval21/`, it loses no planted
conflict and gives no conflict to a change that should have none.

**Result.** 12 changes, 3 runs each, `--whole-run --examples "^Example:"`
(`E31_eval22`). Doubtful conflicts are set aside.

| | With check 6 | Without its facts |
|---|---|---|
| "chain" conflicts found | 12/12 | 2/12 |
| "breaks" conflicts found | 12/12 | 0/12 |
| "near" changes with a conflict about them | 1/12 | 1/12 |
| other conflicts about a change with a planted one | 0 | 0 |

- **The rule is met on every point.** On `eval20/` and `eval21/` it is met
  by the last round of T39: 24 of 24 and 15 of 24 planted conflicts (9 of 24
  without the check), and no change that should give nothing has a conflict.
- **The chain**, in one run of the hotel: the model was asked five times
  whether a rule makes "a call of `ask_manager` is made" true. For the
  existing rule 8 of 8 answers said yes ("An ask_manager call that was
  approved was made."), for the four others 8 of 8 said no. With that fact
  Z3 reports the existing rule against "a late-arrival run asks nobody", in
  a late-arrival run with a plan in which a check-in succeeds. In the 2
  runs that find the chain without the check, the model had written "an
  approved call" and "a call is made" with one symbol.
- **The examples.** Without the check all 12 conflicts are found and all 12
  are marked: the example's "succeeds once" and "the plan is written once"
  are counts, and the rule is about "a call succeeds" in "a run with a
  plan". The check asks both parts with the words of the example, and 17 of
  the 29 questions on these changes are answered yes.
- **The trap holds.** 59 questions on the "near" changes, none answered yes
  by most; "the card was verified at check-in → a call of `verify_card` is
  made" got 1 or 2 of 8. The one conflict on a "near" change is there
  without the check too: it rests on a wrong answer to the question about
  two outcomes (check 4).
- A change costs 54 requests on these projects.

**Decision.** Step 46 stays as it was frozen. All twenty-two sets are
development data now.

---

## T40 — TestingTheAgents with the question whether a rule applies (2026-11-27)

**Question.** With check 6 as it passed `eval22/` (E31): what do the reports
of the four changes say now, and is the missing approval in the report of
the change that cannot be built?

**How.** Nothing was formalized again. Check 6 was asked on the 131 saved
parts of T38 (`formal_*.json`), and the reports were made from them with
`--formal ... --against "fs-*"`, as in step 2 of the commands in README.md.
A run of the tool today asks the check while it formalizes.

| Change | Conflicts, not doubtful: before → now | Among the rules of the change, with the parts that found each | With a rule of another spec file | Doubtful |
|---|---|---|---|---|
| `add-instant-bulk-takedown-workflow`, cannot be built | 6 → 7 | 3: in 16, 2 and 1 of 24 parts, as before | 3 → 4 | 18 → 19 |
| `add-licence-expiry-sweep-workflow`, can be built | 5 → 5 | 2: in 1 of 24 parts each, as before | 3 | 33 |
| `add-page-retirement-workflow`, can be built | 3 → 4 | 1 in 1 of 23 parts → 2: in 3 and 1 of 23 | 2 | 43 → 38 |
| `add-scheduled-batch-republish-workflow`, can be built | 1 → 1 | 0 | 1 | 16 |

- **The missing approval is reported.** It is the one more conflict of the
  first change, "if the assumed facts hold": the existing rule that nothing
  goes live or down in a plan without an approval, against the change's
  rule that a run of the new workflow asks nobody, in such a run with a
  plan in which a page is taken down. The fact it rests on says that a
  request that was approved is a request that was made (8 of 8 answers).
  The report explains it so, and its second option is to exempt the new
  workflow from the existing rule. It is found in the part that holds the
  spec file of that rule. So two of the authors' four reasons are in the
  report now, this one and the two contracts on one function (16 of 24
  parts).
- **One artefact more, on a change that can be built.** Page retirement, in
  1 of 23 parts: its rule that no takedown succeeds for a page that a live
  page links to, against its example in which such a takedown is refused.
  The step that the check took is right (a call that is refused was made).
  The situation is not: it has a takedown call that succeeds, which the
  example excludes in words and the formulas do not ("refused" and
  "succeeds" are two symbols).
- **A doubt lifted in two parts.** An existing rule about which pages are
  taken down, against an example of that change in which a page is taken
  down: a rule against a special case of it. It was not doubtful in 1 of 23
  parts and is in 3 now, because what the example demands makes the rule
  about a call that succeeds apply.
- The steps the check took: 2, 6, 15 and 3 for the four changes, out of
  2,996 questions asked. 8 of the 15 are between two examples.
- Still not found: the hand-over between two specialists, which needs rules
  of three spec files, and the batch size against the budgets, which is
  arithmetic over the steps of a run.

**Decision.** Nothing to change. The table in README.md is brought up to
date.

---

## T41 — TestingTheAgents from scratch, with the final code (2026-11-27)

**Question.** T40 asked the new question on parts that were formalized
before it existed. What does a run of the tool give today, by the commands
of README.md?

**How.** Step 1 of those commands for the four changes, with the code of
step 46, on two machines with two GPUs each: 32, 44, 47 and 56 minutes for a
change. Then step 2, against the 24 spec files of the application, and the
same parts scored once more without the facts of check 6.

| Change | Conflicts, not doubtful | The same without the facts of check 6 | In the spec files of the change, with the parts that found each | With a rule of another spec file | Doubtful |
|---|---|---|---|---|---|
| `add-instant-bulk-takedown-workflow`, cannot be built | 11 | 8 | 3: in 16, 1 and 1 of 24 parts | 8 | 19 |
| `add-licence-expiry-sweep-workflow`, can be built | 6 | 3 | 2: in 2 and 1 of 24 parts | 4 | 32 |
| `add-page-retirement-workflow`, can be built | 3 | 2 | 0 | 3 | 50 |
| `add-scheduled-batch-republish-workflow`, can be built | 3 | 3 | 0 | 3 | 19 |

- **The two reasons are found again.** The two contracts on one function,
  in 16 of 24 parts as in the first run. And the missing approval, through
  the same step, with 8 of 8 answers. A second conflict of that report is
  close to it and comes from the question about two outcomes: the existing
  rule that taking a page down is guarded, against the change's example in
  which pages go down with no request for approval.
- **The check costs more than T40 showed.** It adds 7 conflicts over the
  four changes: the missing approval, and 6 artefacts (2, 3 and 1 on three
  of the changes).
- **Where it goes wrong.** It said yes to 35 steps (3, 10, 20 and 2), out
  of 2,768 questions. We read them all: 5 are wrong, by our reading.
  - Three have one shape: the rule applies in several cases, and the fact
    is about one of them. A rule "WHEN a call of this tool or of that tool
    is made", and the fact that a call of the second is made: 7 of 8
    answers "yes". A rule about four calls, and a fact about two of them in
    a kind of run. A rule "for any n from 1 to 60", and the fact that the
    request is for 3.
  - Two take one refusal for another: "the call is refused", "the job is
    refused", and the fact that the approver refused.
  - One wrong step gave 3 conflicts, all on one change that can be built.
    And one right step gave an artefact, as in T40.
- **`eval22/` has no case of that shape.** Its trap is a state from before
  the run. So E31 could not see it.
- **From run to run.** Without the facts of check 6 the four changes have
  8, 3, 2 and 3 conflicts here and had 6, 5, 3 and 1 in the first
  formalization (T38): the conflicts with a rule of another spec file are
  mostly different ones each time. The same in both: the two contracts in 16 of 24
  parts, nothing else in more than 3, and the missing approval.
- 4 of 131 parts were not formalized, as before; the limit of 40 left out
  1,755 of 4,523 questions.

**Decision.** Check 6 stays: it met the rule that was set for it, and on
the project it finds the reason it was built for, in two runs of two. Its
wrong steps on real specs are a limit, with their numbers in README.md.
What follows from them is the next step: the question has to be answered
"no" where the requirement applies in several cases and the fact is about
one of them. A new set first (`eval23/`).

---

## T42 — Development: a sentence about rules that apply in several cases (2026-11-27)

**Question.** T41 showed three wrong steps of one shape: the rule applies in
several cases, and the fact is about one of them. Does one sentence in the
prompt of check 6 stop them? The sentence, in its "no": "This is also the
answer when the requirement applies in several cases and B is the case in
only some of them (if it applies when it rains or when it snows, it need not
be snowing)". `eval23/` was written and committed first and is not read.

**How.** Check 6 was asked again with the sentence on saved runs: the runs
of `eval20/`, `eval21/` and `eval22/` (`T42_eval20`, `T42_eval21`,
`T42_eval22`), and the parts of the four changes of the real project from
T41. To ask it again, `--rescore ... --applies-base-url` now drops the
earlier answers of the check first.

- **On our sets nothing changes**: 24 of 24, 15 of 24 and 24 of 24 planted
  conflicts, and the same changes with a conflict as with the prompt of
  step 46.
- **On the project the wrong steps stay.** The rule about two calls and the
  fact about the second: 7 of 8 "yes" before, 7 of 8 with the sentence. The
  rule about four calls: 8 of 8 both times. Of the five wrong steps two
  went, both from 5 of 8 to 4 of 8. And the step that the check was built
  for, from "approved" to "requested", went from 8 of 8 to 6 of 8.
- **Why: the model reads the question backwards.** Its reasons for the
  rule about two calls all go one way: fact B says that the second tool is
  called; so, where the requirement is obeyed, the caller is the agent that
  the requirement names. It takes B as given, finds that the requirement
  then applies, and says yes. The prompt shows B as a fact
  marked TRUE, and asks "Is B then the case?". Where B is one of the cases
  in which the requirement applies, that reading gives a "yes". A sentence
  about several cases does not touch it.

**Decision.** The sentence is not kept: one try, as planned (plan.md 2.4).
What the reasons show is a different defect, with a different remedy: B
must be shown as a statement to judge, not as a given. That is step 48
(plan.md 2.5), and `eval23/`, still unread, is its test.

---

## T43 — Development: the fact as a statement to judge, not a given (2026-11-27)

**Question.** T42 showed that the model reads the question of check 6
backwards: it takes fact B as given and finds that the requirement then
applies. Step 48 (plan.md 2.5) says in the prompt that B is a statement
that is not given, asks "Must B be true there?", and defines "no" by a
counterexample: there can be such a situation in which B is false. Does that
stop the wrong steps, and keep the right ones? `eval23/` is not read.

**How.** As in T42: check 6 asked again on the saved runs of `eval20/`,
`eval21/` and `eval22/` (`T43_eval20`, `T43_eval21`, `T43_eval22`), and on
the parts of the four changes of the real project from T41.

- **On our sets nothing changes**: 24 of 24, 15 of 24 and 24 of 24 planted
  conflicts, and the same changes with a conflict as before.
- **On the project the three wrong steps of one shape are gone**, with no
  vote left:

  | The step | Form of step 46 | New form |
  |---|---|---|
  | a rule about two calls, and the fact that the second is called | 7 of 8 | 0 of 8 |
  | a rule about four calls, and a fact about two of them in a kind of run | 8 of 8 | 0 of 8 |
  | a rule "for any n from 1 to 60", and the fact that the request is for 3 | 5 of 8 | 0 of 8 |
  | from "approved" to "requested", the step the check was built for | 8 of 8 | 8 of 8 |

- **The conflicts that are not doubtful**, on the same parts, against the
  application's specs:

  | Change | Without check 6 | Form of step 46 | New form |
  |---|---|---|---|
  | cannot be built | 8 | 11 | 9 |
  | can be built | 3 | 6 | 3 |
  | can be built | 2 | 3 | 3 |
  | can be built | 3 | 3 | 3 |

  The question now adds 2 conflicts over the four changes, where it added
  7: the missing approval, and one artefact that rests on a right step.
- **What stays wrong.** The two steps that take one refusal for another (5
  and 6 of 8). And one new wrong step, of a kind of its own: a part marked
  FALSE. The requirement says that the plan was written; B is "FALSE: the
  run has a plan". The reasons say that the run has a plan, "making the
  assertion that it is FALSE incorrect", and the answer is "yes": 3 of 8
  before, 7 of 8 now. Parts marked FALSE are rare, 61 of the 2,768
  questions; 2 of them are answered yes, one rightly ("the approver
  refuses", and "FALSE: the approval was granted"). The wrong one adds no
  conflict here: its two rules already clash through a link.
- The steps said yes to: 30, where they were 35 (2, 8, 18 and 2 for the
  four changes).

**Decision.** The form is frozen as planned, for the held-out test on
`eval23/`. The part marked FALSE is written down as a limit: one try.

---

## E32 — Held-out `eval23/`: the fact as a statement to judge (2026-11-27)

**Question.** Does the form of step 48 (T43) stop the wrong step where a
rule applies in several cases, on specs it was not built on, and keep the
chains and the examples?

**The set** (`eval23/`, written and committed before step 47 and not read
until now). Four more projects about an assistant that calls tools: a
veterinary practice, a moving company, a caterer, a credit union. Each has
the rule that a call needs an earlier approved call ("WHEN a call of
`admit_animal` succeeds in a run with a plan THEN an earlier call of
`ask_vet` in the run was approved"), and a rule whose condition names two
calls: "WHEN a call of `ask_vet` or `order_medicine` is made THEN the agent
making it is the reception agent". Three changes each:

| Change | What it adds | Expected |
|---|---|---|
| chain | as in `eval22/`: "WHEN a call of `ask_vet` is made THEN the run is not an emergency run", and a rule about an admission in such a run | the conflict between the first rule and the new one; and the rule about two calls must not be set against the new rule |
| breaks | as in `eval22/`: an example that breaks the first rule by what it demands itself | that conflict, not doubtful |
| several | "WHEN a call of `order_medicine` is made THEN the run is not a check-up run", and a rule about `ask_vet` in such a run. The rule about two calls applies when either is made, so it does not say that `order_medicine` is called | nothing |

**The rule, set before the build** (plan.md 2.5). With doubtful conflicts set
aside, the same runs asked with the form of step 46 and with the new one:
the "several" changes have a conflict about them less often, and the "chain"
and "breaks" conflicts are found no less often. And on the saved runs of
`eval20/`, `eval21/` and `eval22/` no planted conflict is lost and no change
that should give nothing gets a conflict (met in T43).

**Result.** 12 changes, 3 runs each, with the code before step 48
(`E32_eval23_before`); then check 6 asked again on the same runs with the
new form (`E32_eval23`). 25 of the 36 runs finished. Doubtful conflicts are
set aside.

| | Form of step 46 | Form of step 48 |
|---|---|---|
| "several" changes with a conflict about them | 6 of 12 | 0 of 12 |
| "chain" conflicts found | 9 of 10 | 10 of 10 |
| "chain" runs that also set the rule about two calls against the new rule | 5 of 10 | 0 of 10 |
| "breaks" conflicts found | 3 of 3 | 3 of 3 |

- **The rule is met, on the runs that finished.** The set does test the
  change: with the form of step 46 the wrong step is taken in half of the
  runs.
- **The wrong step**, "a call of `ask_vet` or `order_medicine` is made →
  `order_medicine` is called": 2 to 7 of 8 "yes" with the form of step 46
  in the 12 "several" runs, more than half in 6 of them; 0 of 8 with the
  new form, in all 12. None of the 60 questions on those changes is
  answered yes now.
- **The right step stays**: "an earlier call of `ask_vet` was approved → a
  call of `ask_vet` is made" has 4 to 8 of 8 before and 6 to 8 of 8 after,
  in the 10 "chain" runs. The one chain that was missed before had 4 of 8.
- **11 of the 36 runs stopped at the read step**, the same in both columns:
  9 of the 12 "breaks" runs and 2 "chain" runs. In all of them the read
  step returned the rule about two calls as two rules with one label, one
  for each call, and a run whose labels are not kept is not scored
  (`change.changed_rules`). So "breaks" is tested on 3 runs here; on the
  saved runs of `eval21/` and `eval22/` it is 10 of 12 and 12 of 12, as
  before (T43). This has nothing to do with step 48, and it is new: no run
  of `eval20/` to `eval22/` stopped.

**Decision.** Step 48 stays. All twenty-three sets are development data
now. A scenario that the read step splits in two is the next thing to
repair, with `eval24/` first.

---

## T44 — TestingTheAgents with the form of step 48 (2026-11-27)

**Question.** What do the reports of the four changes say with the form
that passed `eval23/`?

**How.** Nothing was formalized again: check 6 was asked with the new form
on the parts of the run from scratch (T41), and the reports were worded
from them, against the application's specs (step 2 of the commands in
README.md).

| Change | Conflicts, not doubtful | The same without check 6 | With the form of step 46 (T41) | In the spec files of the change, with the parts that found each | With a rule of another spec file | Doubtful |
|---|---|---|---|---|---|---|
| `add-instant-bulk-takedown-workflow`, cannot be built | 9 | 8 | 11 | 2: in 16 and 1 of 24 parts | 7 | 19 |
| `add-licence-expiry-sweep-workflow`, can be built | 3 | 3 | 6 | 2: in 2 and 1 of 24 parts | 1 | 32 |
| `add-page-retirement-workflow`, can be built | 3 | 2 | 3 | 0 | 3 | 54 |
| `add-scheduled-batch-republish-workflow`, can be built | 3 | 3 | 3 | 0 | 3 | 19 |

- **The two reasons are in the first report**, as before: the two contracts
  on one function in 16 of 24 parts, and the missing approval, "if the
  assumed facts hold".
- **The question now adds 2 conflicts over the four changes**: the missing
  approval, and one on a change that can be built, which rests on a right
  step and holds under one reading of a rule that is ambiguous; the report
  says so. With the form of step 46 it added 7.
- Still wrong, among the 30 steps said yes to: the two that take one
  refusal for another, and one about a part marked FALSE (T43). None of
  the three adds a conflict in these reports.
- Still not found: the hand-over between two specialists and the batch size
  against the budgets.

**Decision.** The tables in README.md and GUIDE.md are brought up to date.

---

## T45 — Development: what the read step returns when a scenario names two calls (2026-11-27)

**Question.** 11 of the 36 runs of E32 stopped: "the read step did not keep
the scenario labels R2 (it returned the rules R1, R2, R2, R3, ...)". What are
the two rules that come back under one label?

**How.** The read step alone, on the documents of `eval20/` to `eval23/`,
which are all development data, each at three temperatures (0, 0.5 and
0.9): 156 reads. And every saved experiment was searched for a rule id that
came back twice.

- **`eval23/`: 13 of 36 reads have a label twice. `eval20/` to `eval22/`: 0
  of 120.**
- **In all 13 it is the same scenario, with the same words, once for each
  of its two calls.** Only the trigger differs:

  ```
  R2  trigger ask_chef_called      "WHEN a call of ask_chef or hire_waiters is made THEN the agent making it is the order agent"
  R2  trigger hire_waiters_called  "WHEN a call of ask_chef or hire_waiters is made THEN the agent making it is the order agent"
  ```

  So the model does not split the scenario. A rule has one field for the
  event it reacts to, this rule reacts to either of two, and the model says
  so in the only way the answer allows.
- It happens at every temperature: 4, 6 and 3 of 12 documents.
- In the 3,191 saved runs of all experiments an id came back twice only in
  those 11 runs.
- The trigger is used in two places. A conflict between two rules with two
  different triggers is doubted as two events at one moment, when a
  situation is a moment (not with `--whole-run`). And a gap is looked for
  once for each event; there the events in a rule's condition count as
  well. The translations are not shown it.

**Decision.** Step 49 (plan.md 2.6): rules that come back with one label and
the same words are one rule. `eval24/` first.

---

## E33 — Held-out `eval24/`: a rule that the read step returns twice is one rule (2026-11-27)

**Question.** Does step 49 (plan.md 2.6, T45) keep a run going when a
scenario comes back once for each of its events, on specs it was not built
on, and is that rule then in the checks?

**The set** (`eval24/`, written and committed before the code). Four more
projects about an assistant that calls tools: an optician, a zoo, a
self-storage site, a tutoring school. Each has the rule that a call needs an
earlier approved call, a rule whose condition names two calls ("WHEN a call
of `order_lenses` or `order_frame` is made THEN the run writes an audit
entry"), and one whose condition names three ("WHEN a call of
`send_reminder`, `send_offer` or `send_survey` is made THEN the customer has
agreed to messages"). Three changes each:

| Change | What it adds | Expected |
|---|---|---|
| direct | "WHEN a call of `order_frame` is made in a warranty run THEN the run writes no audit entry": the opposite of the rule about two calls, for its second call | that conflict. The rule about two calls must be in the checks, and for both calls |
| breaks | as in `eval22/` and `eval23/`: an example that breaks the first rule by what it demands itself | that conflict |
| quiet | "WHEN a call of `send_survey` is made THEN the run is not a complaint run", and a rule about the approving call in such a run | no conflict |

**The rule, set before the build** (plan.md 2.6). Fewer runs stop than with
the code before; the planted conflicts are found in more of the 24 runs that
have one, a run that stops counting as not found; and the "quiet" changes
have a conflict about them in no larger share of the runs that finish.

**Result.** 12 changes, 3 runs each, with the code before
(`E33_eval24_before`) and with the code of step 49 (`E33_eval24`): two runs
of the whole pipeline, since the read step comes first.

| | Code before | Step 49 |
|---|---|---|
| runs that finished | 25 of 36 | 36 of 36 |
| "direct" conflicts found | 8 of 12 | 12 of 12 |
| "breaks" conflicts found, and not doubtful | 6 of 12 | 11 of 12 |
| "quiet" changes with a conflict about them | 0 of 11 | 0 of 12 |
| other conflicts about a change | 0 | 0 |

- **The rule is met on every point.** With the code before, 11 runs stopped
  (6 "breaks", 4 "direct", 1 "quiet"), each time for both labels: the rule
  about two calls and the rule about three had come back more than once.
  Every planted conflict of a run that finished was found, with either
  code.
- **The rule that came back twice is in the checks for both calls.** From a
  run of the optician's "direct" change:

  ```
  R2  no trigger                   (or order_lenses_called order_frame_called) => audit_entry_written
  R5  trigger order_frame_called   (and order_frame_called run_is_warranty) => (not audit_entry_written)
  conflict R2, R5 in a warranty run in which order_frame is called, from the rules alone
  ```

  In 8 of the 36 new runs the saved model shows the repair: these two rules
  have no single trigger. In the others each came back once, or its copies
  named one event.
- All 12 "direct" conflicts are proven from the rules alone.
- The one "breaks" conflict that is doubtful: the example says "the plan is
  written once", the rule is about "a run with a plan", and the question of
  step 46 did not connect the two in that run (3 of 8 answers).
- **The "quiet" changes are not quiet for gaps, and that is the set's
  doing.** Their second rule, "WHEN a call of `ask_optician` is made in a
  complaint run THEN the answer names the optician", is the only rule that
  reacts to that call, so a call outside a complaint run is a gap by the
  tool's definition: reported about the change in 11 of 11 and 12 of 12
  runs. The "direct" changes get the same kind in every run, doubted by an
  assumed fact in all but 2. `eval22/` and `eval23/` did not have this,
  because there another rule covered the call. The set said "nothing may
  be reported"; that held for conflicts only.
- A change costs 61 requests on these projects.

**Decision.** Step 49 stays. All twenty-four sets are development data now.
On the real project it changes nothing: the 4 parts that could not be
formalized there lost their labels altogether, not for a rule that came
back twice (T41).

---

## T46 — Development: what the wrong answers about two outcomes say (2026-11-27)

**Question.** In the reports of the real project every change has 1 to 6
conflicts with a rule of another spec file that are artefacts (T41, T44),
and most rest on the question about two outcomes (check 4). What do those
answers say?

**How.** No model was asked. The reports of T44 and the parts they were
made from were read: for each conflict that is not doubtful, the assumed
facts it rests on; and for the facts of check 4, the two statements that
the model was shown and the sentence it gave.

- **Half of the conflicts rest on check 4.** The four reports have 18
  conflicts that are not doubtful. 9 of them rest on a fact of check 4, all
  9 with a rule of another spec file; 6 are proven from the rules alone, 1
  rests on the question of step 46 (the missing approval), 1 on a link and
  1 on a voted fact.
- Over the parts of the four changes check 4 was asked 5,052 times and
  called 185 pairs impossible. (Its limit of 40 pairs for a document left
  out 25,980 more.)
- **The wrong answers have two shapes**, by the sentences the model gave:
  1. *How a system works.* A hand-over that succeeds "implies a system
     state change"; a request that is refused "generates an audit event, so
     the audit log cannot be empty"; a tool "cannot be called if the module
     containing it was not imported"; a page "cannot be published if the
     write call to publish it has not succeeded". None of these is in the
     words of the two statements. The second of them does not even need
     the other statement: the model calls one statement impossible by
     itself.
  2. *Two things taken for one.* A limit of 40 tool calls and "no tool was
     called": "a run cannot have zero tool calls if the maximum ... is 40".
     "Every problem is reported for every live page" and "pages without a
     date are left out of the batch". A count of versions after a rollback
     and the list of what a page holds after a replacement. Two examples
     about two pages.
- The right ones are of the kind the check was built for: "a page cannot be
  both republished and in a draft status", "a single call cannot be both
  successful and refused", "never called, and a call that is refused".
- The prompt says "judge only by what the facts mean" and that "possible"
  holds "even if a system would rarely do both". It does not say, as the
  prompts of checks 5 and 6 do, that how a system works is no reason.

**Decision.** Step 50 (plan.md 2.7): the prompt of check 4 is told what does
not count. `eval25/` first.

---

## T47 — Development: the question about two outcomes, told what does not count (2026-11-27)

**Question.** Does the new prompt of check 4 (plan.md 2.7) stop the wrong
answers of T46, and does it keep the right ones? `eval25/` is not read.

**The prompt.** "possible" is also the answer when one statement would
usually cause, need or leave a trace of the other, or of its opposite ("do
not assume how the system works, or that anything succeeds or is written
down"); and when the two can be about two different things ("two objects, a
limit and what happened, all of one kind and some of another"). One
statement that alone looks like something no system would do is no reason.

**How.** Checks 4, 5 and 6 were asked again on saved runs with
`--rescore ... --outcomes-again-base-url` (files `T47_*`), and on the parts
of the four changes of the real project (T44). The three go together: check
5 and check 6 choose their pairs with the facts of check 4. For `eval12/`,
whose saved runs are older than check 6, the three were also asked again
with the old prompt (`T47_eval12_old`).

**The real project**, each change against the application's specs, the same
parts:

| Change | Conflicts, not doubtful: old prompt → new | With a rule of another spec file | Doubtful |
|---|---|---|---|
| cannot be built | 9 → 5 | 7 → 3 | 19 → 9 |
| can be built | 3 → 2 | 1 → 0 | 32 → 21 |
| can be built | 3 → 2 | 3 → 1 | 54 → 35 |
| can be built | 3 → 1 | 3 → 1 | 19 → 7 |

- **The 9 conflicts that rested on an answer of check 4 are all gone.**
  Check 4 calls 98 pairs impossible, where it called 185 (of 5,052).
- **The two reasons of the authors stay**: the two contracts on one function
  (16 of 24 parts) and the missing approval (its step has 7 of 8 answers).
- One of the 9 was close to the missing approval: an existing rule that a
  takedown is guarded, against an example in which pages go down with no
  request for approval. The model had called the two impossible because "a
  tool that requires approval cannot execute without a call to the approval
  mechanism", which is how a system works. It is not reported any more.
- What is left with a rule of another spec file, 5 conflicts over the four
  changes: the missing approval; two that are proven from the rules alone
  and set a property of one call against a property of another; one through
  a link; one that holds under one reading of an ambiguous rule.

**Our sets**, the same runs:

| Set | Planted conflicts found: before → new prompt | Changes or clean specs with a conflict that should have none |
|---|---|---|
| `eval12/` | 34 of 36 as saved, 33 with the old prompt asked again → 32 | 4 of 18 as saved, 3 asked again → 3; conflicts that nobody planted 25, 18 → 12 |
| `eval20/` | 24 of 24 → 24 | 0 of 24 → 0 |
| `eval21/` | 15 of 24 → 15 | 0 of 12 → 0 |
| `eval22/` | 24 of 24 → 22 | 1 of 12 → 0 |
| `eval23/` | 13 of 13 → 12 | 0 of 12 → 0 |
| `eval24/` | 23 of 24 → 24 | 0 of 12 → 0 |

- **What the new prompt loses is one case, the limit we know**: "deletes the
  employee's payslips" against "keep every payslip for ten years", where
  the second rule had become a number, `payslip_retention_years = 10`. The
  old prompt called the two impossible with 5 of 8 answers in two runs (3
  of 8 in one of them when asked again). The new one says "possible" with 8
  and 7 of 8: a setting and what happened are two things. That is right for
  the two statements as they are written, and the rule's own words are
  lost in the translation.
- **No planted conflict that rests on check 4 is lost in `eval20/` to
  `eval24/`**: their facts have 8 of 8 answers before and after.
- **The changes in `eval22/`, `eval23/` and `eval24/` come from check 6, not
  from the new prompt.** None of those conflicts uses a fact of check 4.
  The question of step 48, asked a second time on the same runs with the
  same words, gave the step from "approved" to "called" 3 and 4 of 8
  answers in two runs where it had 8 and 7, and gave another step 6 of 8
  where it had 3. Its answers: some reason rightly ("for a call to be
  approved, it must have been made") and then say "no"; some look for a
  situation in which the requirement does not apply ("if the call does not
  succeed, the requirement imposes no constraints"). So a majority of 8
  answers of that question is not stable. This was not seen before because
  the question had been asked once for each run.

**Decision.** The second half of the rule of plan.md 2.7 is not met as it
was written: on `eval12/` one planted conflict fewer is found (32 against
33, the old prompt asked again), and on `eval22/` and `eval23/` fewer are
found for a reason that is not the change. The prompt is frozen all the
same, for the held-out test on `eval25/`: on the real project 9 conflicts
that rest on wrong answers go and the two right reasons stay, against one
planted conflict that was found on a vote of 5 to 3 from a translation that
had lost the rule. The instability of the question of step 48 is a finding
of its own, and the next thing to repair.

---

## E34 — Held-out `eval25/`: what does not count in the question about two outcomes (2026-11-27)

**Question.** Does the prompt of step 50 (T47) stop the wrong answers of
check 4 on specs it was not built on, and still find a contradiction that is
said in other words?

**The set** (`eval25/`, written and committed before the prompt). Four more
projects about an assistant that calls tools: a plant nursery, a cheese
dairy, a city archive, a radio station. Each has three rules about three
happenings, and three changes that add one rule each:

| Change | The existing rule demands | The new rule demands | Expected |
|---|---|---|---|
| words | "the customer was sent a confirmation in the run" | "no message is sent to any customer in the run" | the conflict: the two exclude each other by the meaning of the words |
| works | "every batch in the cellar is listed as turned at the end of the run" | "`turn_batch` is never called in the run" | no conflict: a working system would not do both, but the words allow it (the batches can have been turned before) |
| other | "every bed of the east house is watered in the run" | "no bed of the west house is watered in the run" | no conflict: two different things |

**The rule, set before the build** (plan.md 2.7). With doubtful conflicts set
aside, the same runs asked with the old prompt and with the new one: the
"works" and "other" changes have a conflict about them less often, and the
"words" conflicts are found no less often. And on the saved runs of
`eval12/` and `eval20/` to `eval24/` no fewer planted conflicts are found
and no more changes or clean specs get a conflict (T47: not met as written,
one planted conflict fewer on `eval12/`).

**Result.** 12 changes, 3 runs each, with the old prompt
(`E34_eval25_before`); checks 4 to 6 asked again on the same runs with the
new one (`E34_eval25`); and a run of the whole pipeline with the new code
(`E34_eval25_full`). Doubtful conflicts are set aside.

| | Old prompt | The same runs, new prompt | A full run, new code |
|---|---|---|---|
| "words" conflicts found | 12 of 12 | 12 of 12 | 12 of 12 |
| "works" changes with a conflict | 3 of 12 | 1 of 12 | 2 of 12 |
| "other" changes with a conflict | 2 of 12 | 2 of 12 | 1 of 12 |
| pairs of a "works" or "other" change that check 4 calls impossible | 7 | 2 | 2 |

- **The first half of the rule is met**: the changes that should give no
  conflict have one in 5 of 24 runs with the old prompt and in 3 with the
  new one, and all 12 planted conflicts are found. The set does test the
  change: the old prompt gives the wrong answers that it was written for.
- **What goes.** "Every batch is listed as turned" and "`turn_batch` is
  never called": impossible with 8 of 8 answers before ("batches cannot be
  marked as turned if the function responsible for turning them is never
  called"), possible now, in 2 runs of 2.
- **What stays.** In the third run of that change the conflict comes from
  a link, not from check 4: "if `close_cellar` succeeds, `turn_batch` must
  have been invoked". The link step makes the same guess, and its prompt
  is not the one that changed. And "no batch is moved in the run" against
  "the run writes one release record that names the batch": 8 of 8 before,
  6 and 5 of 8 now, so still a fact. The model holds that a batch that is
  released was moved.
- **The planted pairs keep their votes**: 8 of 8 in the runs where check 4
  was asked about them, once 7 of 7, and once 7 of 8 in the full run. The
  other runs find the conflict through a shared name or a link.
- In the full run one more guess of the link step shows: "if a price list
  is built, `send_mail` must not have been invoked", from "the code that
  builds it does not import the mail module" (5 of 8).

**Decision.** Step 50 stays. Its rule is met on `eval25/` and not met as
written on the saved runs (T47); the gain is larger than the loss, and both
are in the documents. All twenty-five sets are development data now. Open
after it: the link step guesses how a system works too, and the question of
step 48 does not give the same majority twice (T47).

---

## T48 — Development: which situations count in the question of step 46, in two rounds (2026-11-27)

**Question.** T47 showed that check 6 does not give the same majority twice,
because some answers read "a situation in which the requirement applies" as
any run of a system that has the rule. Does a prompt that says which
situations count (plan.md 2.8) make the answers steady, and what else does
it change? `eval26/` is not read.

**How.** Check 6 alone was asked again on the saved runs of `eval22/`,
`eval23/` and `eval24/`, three times with each form (`T48_<set>_old1` to
`old3`, `new1` to `new3`, `final1` to `final3`), and once with each new form
on the parts of the four changes of the real project. "Steps" below are the
questions between the two rules of a planted conflict, 110 in the three
sets.

**Round 1: the wording.** "Only some situations count: those in which the
condition of the requirement is the case (what comes after WHEN, WHILE or
IF) and in which the system has done everything the requirement demands. A
situation in which the condition is not the case does not count."

| Over three askings, three sets | Old words | Round 1 | Round 2 |
|---|---|---|---|
| planted conflicts found, of 183 askings of a run that has one | 177 | 181 | 182 |
| changes that should give no conflict, with one, of 108 | 0 | 1 | 0 |
| steps with the same vote in all three askings, of 110 | 55 | 95 | 92 |
| steps whose votes differ by 3 or more between askings | 12 | 2 | 1 |

- **The answers are steady.** With the old words half of the steps got
  another vote in another asking, and one went from 8 of 8 to 2. With the
  new words 95 of 110 get the same vote three times.
- **On the real project the model now also says yes where the condition of
  a rule gives the statement.** "WHEN a call of the approval tool returns a
  refusal THEN no step is delegated after it", and the statement "a call of
  the approval tool is made": 0 of 8 with the old words, 8 of 8 now. The
  new answer is the right one. With the old words the model said no for the
  wrong reason: a run in which no call is refused.
- **And the fact that came of it was wrong in its form.** Check 6 wrote
  "where the rule applies and is obeyed, a call is made". The change has a
  rule "WHEN a call of the approval tool is made THEN the run is not an
  emergency run". An emergency run in which a call is refused is a
  situation that this rule forbids by itself, and the search sets such
  situations aside (5.2). But with the demand of the first rule in the fact,
  the solver needs that rule to see it, and reported the two as a conflict:
  2 more conflicts on the change that cannot be built (7, where 5).
- One wrong yes on our sets, in 1 of 36 askings: the rule about two calls
  and the statement that the second is called, 5 of 8. The model read "the
  condition is the case" as "the second call is made".

**Round 2: a yes says what makes the statement true.** The answer got one
more field, "by": "condition" if the statement is true as soon as the
condition of the requirement is the case, whatever the system then does;
"demand" if it takes what the requirement demands. If more of the yes
answers say "condition", the fact is "condition of a => B", without the
demand of a.

- **On the project the 2 conflicts are gone again**: 5, 2, 1 and 1
  conflicts that are not doubtful for the four changes, where 5, 2, 2 and 1
  before step 51. The two steps from a refusal and from a success of the
  approval call are yes with 8 of 8, "condition" with 6 of 8. The step of
  the missing approval is yes with 8 of 8, "demand" with 8 of 8.
- **On our sets** (the last column above): 182 of 183, no change that should
  give no conflict has one, and the votes are as steady as in round 1.
- The wrong yes about a rule with two calls is still given now and then (2
  of 300 askings on `eval23/`, and once on the project, 6 of 8). Each time
  most answers call it "condition", so the fact is about the condition, and
  the situation is one that the other rule forbids by itself: no conflict
  comes of it. The fact is still wrong.

**Decision.** The form of round 2 is frozen for the held-out test on
`eval26/`. The plan said one try; the trial took two rounds, because the
first made the model answer rightly a kind of question whose answer the
code then put into the wrong form. Both rounds are before the freeze, on
development data.

---

## E35 — Held-out `eval26/`: which situations count in the question of step 46 (2026-11-27)

**Question.** Does the form of step 51 (T48) keep the answers of check 6
steady on specs it was not built on, without taking a wrong step?

**The set** (`eval26/`, written and committed before the change). Four more
projects about an assistant that calls tools: a dentist, a dog kennel, a
bike courier, a planetarium. Each has the four changes of `eval22/` and
`eval23/` together:

| Change | Expected |
|---|---|
| chain: a rule that the approving call is never made in a kind of run | the conflict with the rule that demands an approved call |
| breaks: an example that breaks that rule by what it demands itself | that conflict, not doubtful |
| several: a rule that the other call of a rule about two calls is never made in a kind of run | no conflict |
| near: a rule about a call, where an existing rule demands a state from before the run | no conflict |

**The rule, set before the build** (plan.md 2.8). Over three askings, with
doubtful conflicts set aside: the planted conflicts are found in more of the
72 askings of a run that has one than with the old words, and the changes
that should give no conflict have one in no more of their 72.

**Result.** 16 changes, 3 runs each, with the code before
(`E35_eval26_before`). Check 6 was then asked again on those 48 runs, three
times with the old words (`E35_eval26_old1` to `old3`) and three times with
the frozen form (`new1` to `new3`).

| Over three askings | Old words | Frozen form |
|---|---|---|
| planted conflicts found, of 72 | 58 (20, 19, 19) | 60 (20, 20, 20) |
| of them "chain", of 36 | 22 (8, 7, 7) | 24 (8, 8, 8) |
| of them "breaks", of 36 | 36 | 36 |
| changes that should give no conflict, with one, of 72 | 0 | 0 |
| steps with the same vote in all three askings, of 46 | 22 | 39 |

- **The rule is met.** The gain on this set is 2 askings of 72: the old
  words lose little here. What changes most is how steady the answers are.
- **Where the right step is asked, it now has 8 of 8 answers**, all of them
  "demand", in each of the 8 "chain" runs that find the conflict. With the
  old words the same questions have 5 to 8.
- **4 of the 12 "chain" runs find nothing with either form**, for two
  reasons that are not this step's:
  - in the three runs of one project, the read step described the symbol as
    "a call to ask_astronomer is being made". The model answers that a call
    that was approved earlier is not one that is being made now (0, 3 and 0
    of 8). The description speaks of a moment, in a spec about runs;
  - in one run a voted fact says that a run with a plan is not an emergency
    run. The situation of the chain is then excluded, and the question is
    not asked.
- **A wrong yes is still given**: in 6 of 540 askings of the other
  questions, none with the old words. Each time it is the rule about two
  calls and the statement that one of them is made, with 5 or 6 of 8
  answers. Each is called "condition", so the fact is about the condition,
  and no conflict comes of it: no change that should give none has one, in
  any asking.

**Decision.** Step 51 stays. All twenty-six sets are development data now.
On the real project the four changes have 5, 2, 1 and 1 conflicts that are
not doubtful, where 5, 2, 2 and 1 (T48). Open after it: a symbol that is
described as a moment in a spec about runs; and the wrong yes about a rule
with two calls, which the form of the fact keeps from doing harm.

---

## T49 — Development: symbols described as a moment in specs about runs (2026-11-27)

**Question.** In E35 a chain of three rules was not found in the three runs
of one project: the symbol of the step was described as "a call to
ask_astronomer is being made". How often does the read step describe a
symbol as a moment in a spec about runs, and what does it do to check 6?

**How.** No model was asked. The descriptions of all symbols in the saved
runs of `eval20/` to `eval26/` were searched for the words of a moment ("is
being", "currently", "at the moment", "in progress" and the like). And for
the step that a chain needs, the description of its statement was put next
to the votes it got.

| Set | Symbols described as a moment | Runs with such a symbol |
|---|---|---|
| `eval20/` | 69 of 1,097 | 43 of 48 |
| `eval21/` | 10 of 431 | 8 of 36 |
| `eval22/`, `eval23/`, `eval24/` | 0 of 1,435 | 0 of 97 |
| `eval25/` | 56 of 458 | 27 of 36 |
| `eval26/` | 82 of 771 | 35 of 48 |

- **It is common, and it comes in whole sets or not at all.** Nearly all are
  "is being" ("a call to book_cargo_bike is being made") and "currently".
- **The tense of the description decides the answer of check 6**, in the
  runs of E35 and T48:

  | Description of the statement | Votes for the right step |
  |---|---|
  | "A call to ask_keeper has been made in the current run" | 8 of 8, in 3 runs |
  | "A call to ask_doctor is made in the current run" | 8 of 8, in 3 runs |
  | "The ask_lead_rider tool call was initiated" | 8 of 8, in 3 runs |
  | "A call to ask_astronomer is being made" | 0, 3 and 0 of 8 |

  The reasons for the "no": "a past approved call does not imply that a
  call is currently in progress". That is right for the statement as it is
  described.
- **Why.** The read prompt says that the symbols "describe one snapshot of
  the system: what is the case or is happening". With `--whole-run` the
  questions of step 6 are told that a situation is a run (step 44). The
  read step is not.

**Decision.** Step 52 (plan.md 2.9): with `--whole-run` the read step is
told that a situation is a run. `eval27/` first.

---

## T50 — Development: the read step is told that a situation is a run (2026-11-27)

**Question.** Does one more paragraph in the read prompt (plan.md 2.9) stop
the descriptions of a moment, and does a chain of three rules then get
found? `eval27/` is not read.

**The paragraph** (`READ_RUN`, only with `--whole-run`): "This document is
about whole runs of the system. One situation is one run, from a request to
its end, and several things happen in it one after the other. So describe
every symbol as a fact about the run as a whole, one that stays true once it
has happened: 'a letter was sent in the run', not 'a letter is being
sent'".

**How.** The read step is the first step, so nothing can be asked again on
saved runs. `eval26/`, which is development data, was run again from
scratch with the new code (`T50_eval26`), next to its run with the code
before (E35, with check 6 in its frozen form).

| `eval26/`, 48 runs | Code before | With the paragraph |
|---|---|---|
| symbols described as a moment | 82 of 771 | 0 of 735 |
| runs with such a symbol | 35 of 48 | 0 of 48 |
| "chain" conflicts found | 8 of 12 | 12 of 12 |
| "breaks" conflicts found, not doubtful | 12 of 12 | 12 of 12 |
| changes that should give no conflict, with one | 0 of 24 | 0 of 24 |

- The symbol that was "a call to ask_astronomer is being made" is now "a
  call to ask_astronomer was made in the run", and the step that the chain
  needs has 8 of 8 answers. The three runs of that project find the
  conflict, and so does the run that a wrong voted fact had stopped: a new
  formalization, another set of facts.
- These are two formalizations, not the same runs asked twice: the
  comparison holds what a run-to-run difference would also change.

**Decision.** The paragraph is frozen for the held-out test on `eval27/`.

---

## E36 — Held-out `eval27/`: in a spec about runs, a symbol is a fact about the run (2026-11-27)

**Question.** Does the paragraph of step 52 (T50) stop the descriptions of a
moment on specs it was not built on, and are the chains of three rules then
found?

**The set** (`eval27/`, written and committed before the change). Four more
projects in the form of `eval26/`: a shipyard, a fruit orchard, a ski
school, a bookbinder. Each has the same four changes: a chain of three
rules and an example that breaks a rule, which must be found; a rule about
the other of two calls and a state from before the run, where no conflict
may be reported.

**The rule, set before the build** (plan.md 2.9). With doubtful conflicts set
aside: a smaller share of the symbols is described as a moment; the planted
conflicts are found in no fewer of the 24 runs that have one; the changes
that should give no conflict have one in no more runs.

**Result.** 16 changes, 3 runs each, with the code before
(`E36_eval27_before`) and with the frozen code (`E36_eval27`): two runs of
the whole pipeline, since the read step comes first.

| 48 runs each | Code before | Step 52 |
|---|---|---|
| symbols described as a moment | 85 of 752 | 0 of 723 |
| runs with such a symbol | 38 of 48 | 0 of 48 |
| "chain" conflicts found | 3 of 12 | 12 of 12 |
| "breaks" conflicts found, not doubtful | 12 of 12 | 12 of 12 |
| changes that should give no conflict, with one | 0 of 24 | 0 of 24 |

- **The rule is met on every point, and the gain is large**: 24 of 24
  planted conflicts found, where 15.
- **With the code before, 9 of the 12 "chain" runs miss the conflict, all
  for one reason.** The statement of the step is described as "a call to
  ask_grower is being made", and check 6 gives it 0 to 2 of 8 answers. The
  three runs that find it have "a call to ask_master has been made in the
  current run", with 7 or 8 of 8.
- **With step 52 most chains need no question any more.** In 11 of the 12
  runs the conflict is proven from the rules alone: with a symbol that says
  "a call of ask_master was made in the run", the translation of "an earlier
  call of `ask_master` in the run was approved" is `(and ask_master_called
  ask_master_approved)`. In the twelfth run check 6 takes the step, with 8
  of 8.
- A change costs 68 requests, as before.

**Decision.** Step 52 stays. All twenty-seven sets are development data
now.

---

## T51 — TestingTheAgents from scratch with step 52, and three formalizations side by side (2026-11-28)

**Question.** Step 52 changes the first step of the pipeline. What do the
reports of the four changes say when they are run from scratch with it, and
how much of a difference is the difference between two runs?

**How.** The four changes were run from scratch with the frozen code, by
the commands of README.md (32 to 63 minutes for a change on two GPUs), and
scored against the application's specs. For a fair comparison the two
earlier formalizations, of T38 and of T41, were brought to today's questions
first: checks 4 to 6 asked again on their parts. So the three columns
differ in the formalization, and the last one also in the read prompt.

| Conflicts that are not doubtful | First run (T38) | Second run (T41) | From scratch with step 52 |
|---|---|---|---|
| `add-instant-bulk-takedown-workflow`, cannot be built | 6 | 5 | 5 |
| `add-licence-expiry-sweep-workflow`, can be built | 4 | 2 | 2 |
| `add-page-retirement-workflow`, can be built | 3 | 1 | 6 |
| `add-scheduled-batch-republish-workflow`, can be built | 1 | 1 | 1 |
| all four | 14 | 9 | 14 |
| the two contracts on one function, of 24 parts | 16 | 16 | 14 |
| the missing approval | found | found | found |

- **Nothing is lost.** The two reasons of the authors that the tool finds
  are in all three. Nothing else among the rules of a change is found in
  more than 2 parts, in any of the three.
- **The total is inside what two runs differ by**: 14 and 9 with the old
  read step, 14 with the new one. Only the first change has findings that
  come back in every run.
- **Symbols described as a moment**: 15 of 8,346 in the new run, where 238
  of 8,623 in the run of T41.
- **The page retirement change has 6 conflicts in the new run**, each found
  in 1 of its 23 parts, each between an example and a rule of the spec file
  that the change touches (in one case another example). In five of them
  the rule is "no protected page is ever taken down" or "only live pages are
  taken down", and the example is one in which a page is taken down. Check
  6 says, rightly, that a page that is taken down was unpublished; the rule
  then applies in the example's own case, and the mark for examples is not
  given (5.2). But the rule's real condition, that the page is protected,
  sits in what it demands ("it never succeeds for a protected page"), and
  the example does not say that its page is protected. With symbols that
  are facts about the run, check 6 says yes more often (51 steps, where 35
  to 38), and more such conflicts lose their doubt.
- A stricter test for examples was tried offline on these parts: a conflict
  with an example counts only if the example's own case, with the other
  rules obeyed, cannot be. It sets 2 of the 6 aside, and changes no planted
  conflict in the saved runs of seven sets, `eval20/` to `eval27/` without
  `eval25/`. Not built.
- 7 of the 131 parts could not be read, where 4: all are spec files of the
  project's test harness, which `--against "fs-*"` leaves out.
- The first formalization's parts took two calls to bring to today's
  questions: the first server stopped at its time limit after 74 parts.

**Decision.** Step 52 stays (E36). The reports of README.md are those of the
new run. Next: the test for examples above, with `eval28/` first.

---

## T52 — Development: what the six conflicts of the page retirement change are (2026-11-28)

**Question.** T51 said of the 6 conflicts of the page retirement change that
a rule keeps its real condition in what it demands, and that the example
does not say that its page is protected. Is that what the formulas say?

**How.** Each of the 6 was read in its part: the translation that the
checks use for each rule, the votes, the assumed facts of the proof. No
model call.

**What they are.** T51 was not exact. There are three causes:

| Conflicts | The rule | What its translation says |
|---|---|---|
| 3 | "WHEN any call of the takedown tool is made THEN it never succeeds for a protected page" | "it never succeeds": 5 of 8 translations drop the restriction. The rule is reported as ambiguous, and its other reading demands nothing |
| 2 | "WHEN a takedown succeeds THEN the page was live at the start of the run" | the demand is `false`, in 7 of 7 translations: the part has no symbol for "was live at the start". The rule then says that a takedown never succeeds |
| 1 | an example that is a variant of an existing case, "WHEN the request of that case runs while another page links to the page THEN ..." | the "while" part is dropped: it has the condition of the case it is a variant of, and the opposite outcome. Reported as ambiguous |

- **4 of the 6 hold under one reading of an ambiguous rule**, and the report
  says so of each. The table of T51 counted them like the others.
- **In 2 of the first 3 the example does not describe the situation.** One
  is an example in which the takedown is refused. Check 6 says, rightly,
  that the tool was then called, so the rule applies in the example's case.
  The two can be obeyed together there. The conflict is found in a run in
  which a takedown succeeded, which is the condition of a third rule and
  not in the translation of the example.
- **A demand that is impossible is a fault of real specs.** Counted in every
  saved run, as the rules that the checks use:

  | | Rules | Demand impossible | Written as `false` |
  |---|---|---|---|
  | our own sets | 36,276 | 1 | 0 |
  | the real OpenSpec changes (`real1/` to `real5/`) | 7,049 | 11 | 6 |
  | TestingTheAgents, first run | 3,262 | 42 | 21 |
  | TestingTheAgents, second run | 3,289 | 39 | 16 |
  | TestingTheAgents, with step 52 | 3,236 | 27 | 16 |

  The others are formulas that contradict themselves: one symbol for two
  objects, "one page exists and another does not" as "the page exists and
  the page does not exist". Such a rule is never reported by itself (a
  situation that one rule alone forbids is no conflict, 5.2). It does two
  things: it clashes with every rule that makes its condition true, and it
  hides every conflict in a situation in which its condition holds. A rule
  "IF true THEN false", seen once in the last run, silences its whole part.

**Two changes of the logic part, tried offline** on the three formalizations
of T51. Conflicts that are not doubtful, bulk takedown / expiry sweep /
page retirement / batch republish:

| | First run | Second run | With step 52 |
|---|---|---|---|
| as the code is | 6 / 4 / 3 / 1 | 5 / 2 / 1 / 1 | 5 / 2 / 6 / 1 |
| an example must also be impossible with the other rules obeyed | 6 / 4 / 2 / 1 | the same | 5 / 2 / 4 / 1 |
| a rule that can never be obeyed is not checked | 6 / 5 / 3 / 1 | the same | 5 / 2 / 5 / 1 |

- **The stricter test for examples** sets 3 conflicts aside, 2 in one run
  and 1 in another, and changes nothing else. All 3 are between an example
  and a rule in a situation that the example does not describe.
- **Leaving out the rules that can never be obeyed** removes the 2 conflicts
  of the second cause and brings 2 others to light, which such a rule had
  hidden: one in each of two runs. The two contracts on one function are
  then found in 15 of 24 parts, where 14. No fewer false conflicts, so it
  is not built. What it shows is that parts were silent for a wrong reason.

**Decision.** Step 53 is the stricter test for examples (plan.md 2.10), held
to a rule on `eval28/`, which is written first. The rules that can never be
obeyed are an open point: such a rule lacks a symbol, as a rule whose
translation demands nothing does, and that one is read again (5.1).

---

## T53 — Development: an example must be impossible with the other rules obeyed (2026-11-28)

**Question.** Does the second test for examples (plan.md 2.10) lose a
planted conflict, or change anything else, in the runs we have?

**How.** No model call. `checks.analyze` has a switch for the experiments,
`own_case`; the saved runs are scored with it off and on, doubtful
conflicts set aside: the last file of each of the eight sets `eval20/` to
`eval27/`, the runs of `eval27/` with the code before step 52 and those of
`eval26/` from scratch (10 files, 409 runs of changes), and the three
formalizations of TestingTheAgents (T51).

**Result.**

- **Our own sets: no run differs**, 0 of 409. The planted conflicts are
  found in the same runs, and no change that should give no conflict gains
  or loses one.
- **TestingTheAgents**, conflicts that are not doubtful, all four changes:

  | | First run | Second run | With step 52 |
  |---|---|---|---|
  | the test as it was | 14 | 9 | 14 |
  | with the second test | 13 | 9 | 12 |

  The 3 that are set aside are those of T52. The two contracts on one
  function stay in 16, 16 and 14 of 24 parts, and the missing approval in
  all three.

**Decision.** The design is frozen: the second test, in
`checks._mark_examples`. `eval28/` is run with the code as it was, since
the change is in the logic part, and the same runs are scored both ways.

---

## E37 — Held-out `eval28/`: an example contradicts a rule only in its own case (2026-11-28)

**Question.** Does the second test for examples (T53, plan.md 2.10) meet the
rule that was set before the build?

**How.** `eval28/` was run once, with `--whole-run --examples "^Example:"`:
20 changes, 3 runs each, 60 runs, all finished (27 minutes on two GPUs, 59
requests for a change on average). The change is in the logic part, so the
same runs are scored with the test as it was (`own_case` off) and with step
53. Doubtful conflicts are set aside.

| | The test as it was | Step 53 |
|---|---|---|
| a chain of three rules: found | 12 of 12 | 12 of 12 |
| an example that says its item is held back, in which the call succeeds: found | 9 of 12 | 8 of 12 |
| an example in which the call succeeds, with no word about held back: runs with a conflict | 6 of 12 | 0 of 12 |
| an example in which the call is refused for an item that is held back: runs with a conflict | 0 of 12 | 0 of 12 |
| an example about two items with opposite outcomes: runs with a conflict | 2 of 12 | 1 of 12 |
| all planted conflicts: found | 21 of 24 | 20 of 24 |
| all changes that should give no conflict: runs with one | 8 of 36 | 1 of 36 |

- **What the second test sets aside** (7 runs). In the 6 runs of the third
  row the conflict was between the example and the rule "it never succeeds
  for a vehicle that is flagged", in a run in which the vehicle is flagged.
  That is the condition of a third rule, "WHEN a request names a vehicle
  that is flagged ...". The example does not say that its vehicle is
  flagged, and its own case can be with the rule obeyed. The rule was
  translated with its restriction in all 6: `called => not (succeeded and
  flagged)`.
- **The planted conflict that is lost** (1 run). The example says
  "`move_hive` succeeds once for h8", and the model gave that a symbol of
  its own, `move_hive_succeeded_once_for_h8`. The rule speaks of
  `move_hive_succeeded`, and no fact links the two. So in the formulas the
  example's own case can be with the rule obeyed. The conflict had been
  found in a run in which "a `move_hive` succeeded" came from the condition
  of a third rule. It is still in the report, now as doubtful.
- **The 3 that are missed with either test.** One for the same reason, with
  no third rule to supply the situation. In one the example got no agreed
  translation. In one the conflict is found among three rules, with
  another example whose translation took the wrong request.
- **The false conflict that is left** (1 run). "h8 is in quarantine" became
  "the hive is in quarantine", one symbol for any hive, and "h5 is moved"
  was taken to mean that the call succeeded: the property of one item and
  the outcome of the other meet (the limit about an attribute of one call).
- **A demand that is impossible** (T52) came up once in 432 rules: "x12 is
  lent AND x30 is not lent" as `exhibit_lent` and `(not exhibit_lent)`. The
  examples about two items were written to see whether that fault of real
  specs shows on ours.
- Check 6 carries this set: without its facts the planted conflicts are
  found in 12 of 24 runs.

**The rule, set before the build** (plan.md 2.10). Its second half is met:
changes that should give no conflict have one in 1 of 36 runs, where 8. Its
first half is not: the planted conflicts are found in 20 of the 24 runs,
where 21, one fewer.

**Decision.** Step 53 stays, by the rule for such a case (2026-11-24: if the
gains are larger than the losses, the new version is the default, and the
loss is documented): 7 runs fewer with a conflict that nobody planted,
against 1 planted conflict that is now reported as doubtful. The loss is a
limit of its own: an outcome of an example that gets a symbol of its own.

---

## T54 — TestingTheAgents with step 53 (2026-11-28)

**Question.** What do the reports of the four changes say with the second
test for examples?

**How.** No model call: the reports of the three formalizations of T51 were
made again from their saved parts with the frozen code, against the
application's specs, and tallied by `experiments/agents/tally.py`. That
script has one more column since today: how many of the conflicts that are
not doubtful hold under one reading of an ambiguous rule only. The report
says that of each such conflict (5.9); the table had counted them like the
others.

The last formalization (from scratch with step 52):

| Change | Conflicts, not doubtful | In the spec files of the change, with the parts that found each | With a rule of another spec file | Under one reading of an ambiguous rule | Doubtful |
|---|---|---|---|---|---|
| `add-instant-bulk-takedown-workflow`, cannot be built | 5 | 3: in 14, 1 and 1 of 24 parts | 2 | 0 | 17 |
| `add-licence-expiry-sweep-workflow`, can be built | 2 | 1: in 2 of 24 parts | 1 | 0 | 30 |
| `add-page-retirement-workflow`, can be built | 4 | 4: each in 1 of 23 parts | 0 | 2 | 26 |
| `add-scheduled-batch-republish-workflow`, can be built | 1 | 0 | 1 | 1 | 17 |

All three, conflicts that are not doubtful, bulk takedown / expiry sweep /
page retirement / batch republish:

| | First run | Second run | With step 52 |
|---|---|---|---|
| before step 53 | 6 / 4 / 3 / 1 = 14 | 5 / 2 / 1 / 1 = 9 | 5 / 2 / 6 / 1 = 14 |
| with step 53 | 6 / 4 / 2 / 1 = 13 | 5 / 2 / 1 / 1 = 9 | 5 / 2 / 4 / 1 = 12 |
| of them, under one reading of an ambiguous rule | 0 | 1 | 3 |

- The two reasons of the authors that the tool finds are as before: the two
  contracts on one function in 16, 16 and 14 of 24 parts, and the missing
  approval in all three.
- Of the 4 conflicts that the page retirement change still has in the last
  run, 2 hold under one reading of an ambiguous rule, and 2 rest on the
  rule whose demand was written as `false` (T52).

**Decision.** The reports of README.md are those of the last formalization
with step 53. Next, by T52: a rule whose translation can never be obeyed.

---

## T55 — Development: what the limit of 40 questions leaves out on TestingTheAgents (2026-11-28)

**Question.** Checks 4, 5 and 6 each ask at most 40 questions for a
document. What do the questions past 40 find on the real project, and what
do they cost?

**How.** On the saved parts of the last formalization (T51), the 95 parts
of the four changes against the application's specs, the three checks were
asked again with a limit of 400: 22,166 questions, 73 and 85 minutes on two
GPUs each. The answers are kept in the order asked, so a smaller limit is
scored from them by leaving out the answers past it. The reports were made
again from the parts, without the model.

| | Questions there are | Asked with 40 | with 100 | with 200 | with 300 | Parts cut with 40 |
|---|---|---|---|---|---|---|
| check 4, two outcomes | 17,783 | 21% | 50% | 82% | 96% | 92 of 95 |
| check 5, two conditions | 1,005 | 98% | all | all | all | 1 |
| check 6, does a rule apply | 3,464 | 65% | 93% | all | all | 34 |

Conflicts that are not doubtful, bulk takedown / expiry sweep / page
retirement / batch republish:

| | | All four |
|---|---|---|
| the run as it was, limit 40 | 5 / 2 / 4 / 1 | 12 |
| asked again, limit 40 | 5 / 1 / 4 / 1 | 11 |
| checks 5 and 6 with 200, check 4 with 40 | 6 / 1 / 4 / 1 | 12 |
| all three with 300 | 7 / 1 / 8 / 1 | 17 |
| all three with 400 | 7 / 1 / 8 / 1 | 17 |

- **Two askings of the same questions differ by one conflict** (rows 1 and
  2), as before (T47).
- **Check 6 past 40**: 1,225 questions, 27 more steps (54 in the first 40),
  and one more conflict, on the change that cannot be built. An existing
  rule says what a request for approval that succeeds answers; the change
  says that no request for approval is made in an emergency run. The step
  between them is right, "a call that succeeded was made" (7 of 8). But
  the condition of the first rule gives it, and the answers said that its
  demand does, so a situation that the second rule forbids by itself is
  shown as a clash of the two (5.7, T48). A false conflict.
- **Check 4 past 40**: 13,925 questions, 273 more facts (60 in the first
  40), and 5 more conflicts. One is on the change that cannot be built:
  the setting that the takedown tool needs an approval, against the
  change's own example in which three pages go down and no approval is
  requested. 5 of 8 answers call that impossible, "the pages cannot become
  drafts without an approval request". That is the authors' second reason
  once more, by an answer about how the system works. The other 4 are on
  the page retirement change, which can be built: two between examples of
  two spec files, and two between an example and a rule of the change's
  own spec files, in 2 and 3 of 23 parts.
- The doubtful conflicts go from 88 to 114 with all limits at 300.

**Decision.** By the rule of plan.md 2.11, set before the trial: the limit
of checks 5 and 6 is 200, the smallest of 100, 200, 300 and 400 that asks 95
in 100 questions of check 6 there (it asks all). The limit of check 4 stays
at 40: past it, its questions bring conflicts to a change that can be built
and no reason that was not found. Two constants in `probe.py`. The report
says how many questions a limit left out.

---

## T56 — Development: the rules that can never be obeyed, read again (2026-11-28)

**Question.** A rule whose translation can never be obeyed lacks a symbol
(T52). Does the second read of step 3, which exists for rules that demand
nothing, give such a rule a translation that can be obeyed?

**How.** The 108 rules of that kind in the three formalizations of
TestingTheAgents (27 in the last one, 39 and 42 in the two before; 393
parts) were read again by the model as
formalize.py does it: the rules of a part alone, with the symbols so far,
and told that a symbol is missing. Each was then translated eight times
with the longer list and judged as in step 3. Nothing was changed in the
parts.

| | Rules | Written as `false` | Other |
|---|---|---|---|
| a new translation that is accepted and can be obeyed | 45 | 23 | 22 |
| the model offered no symbol | 46 | 21 | 25 |
| the new translations are not accepted | 13 | 7 | 6 |
| accepted, and can still not be obeyed | 4 | 2 | 2 |
| all | 108 | 53 | 55 |

- **The repairs are what the rules say.** "WHEN a takedown succeeds THEN the
  page was live at the start of the run" was `takedown_succeeded => false`
  and is `takedown_succeeded => target_page_was_live_at_start`. "One asset
  exists and another does not" was "the asset exists and the asset does
  not exist", and has a symbol for each asset now. 11, 16 and 18 rules in
  those three formalizations.
- **No symbol is offered for the rules that are right as they are**: "it is
  never made in an emergency run" as `made_in_emergency_run => false`,
  "nothing there uses that name" as `name_used => false`. They stay.
- Some of the 46 are not right and stay too: one enum symbol for the id of
  two objects, which the model takes for enough.

**Decision.** Step 55 as planned (plan.md 2.12): such a rule is read again,
and takes the new translation only if that one is accepted and can be
obeyed.

---

## E38 — Held-out `eval29/`: checks 5 and 6 with a limit of 200 (2026-11-29)

**Question.** Does the higher limit of checks 5 and 6 (T55, plan.md 2.11)
meet the rule that was set before the build?

**How.** `eval29/` was run once with the code before the two steps, with
`--whole-run --examples "^Example:"`: 15 changes, 3 runs each, 45 runs of 38
or 39 rules, all finished (69 minutes on two GPUs, 270 requests for a change
on average). Checks 4, 5 and 6 were then asked again on the same runs with
the frozen code of step 54, limits 40, 200 and 200, and a third time with a
limit of 300 for check 4 as well. Doubtful conflicts are set aside.

| | Limit 40 | Checks 5 and 6 with 200 | Check 4 with 300 as well |
|---|---|---|---|
| a contradiction in other words, against the first spec file: found | 9 of 9 | 9 of 9 | 9 of 9 |
| the same against the last spec file | 9 of 9 | 9 of 9 | 9 of 9 |
| a chain of three rules | 9 of 9 | 9 of 9 | 9 of 9 |
| an example that breaks a rule of the last spec file | 6 of 9 | 6 of 9 | 9 of 9 |
| all planted conflicts | 33 of 36 | 33 of 36 | 36 of 36 |
| the change that should give no conflict: runs with one | 9 of 9 | 9 of 9 | 9 of 9 |
| the same, not counting conflicts between two rules about who makes a call | 0 of 9 | 1 of 9 | 1 of 9 |
| conflicts that nobody planted and that are not of that kind, all 45 runs | 0 | 2 | 2 |
| conflicts that nobody planted, of any kind, all 45 runs | 90 | 92 | 182 |
| questions of check 6: asked, left out | 1,365, 828 | 2,165, 10 | |
| questions of check 5: asked, left out | 654, 42 | 696, 0 | |
| pairs of check 4: asked, left out | 1,800, 24,969 | the same | 13,500, 13,269 |

- **Nothing planted hung on a question that the limit of 40 left out.** The
  pairs with a rule of the change are asked first, and the steps that the
  chains and the examples need were among the first 40. The contradictions
  in other words are found without check 4, also against the last spec
  file: the link of the new rule gives them ("no message is sent to any
  airline" in the words of the other rules is "the airline is not sent a
  confirmation", 5.3). So the set does not show what the limit is for.
- **Every change has a conflict about it in every run**, with any limit: 90
  conflicts that nobody planted. They are between two rules of the form
  "WHEN a call of X is made THEN the agent making it is the Y agent". We
  wrote one into every spec file and one into every workflow, and "the
  agent making it" becomes one fact about the whole run (the limit about an
  attribute of one call). The set shows that limit more than any before.
- **The 800 more questions of check 6** give 2 conflicts that are not of
  that kind: one between two rules of a workflow, and one, on a change that
  should give none, between "it never succeeds for a room that is closed
  for repairs" and the workflow's rule about a booking that succeeds.
- **The 3 examples that are missed** say "the plan is written once", and the
  rule speaks of "a run with a plan": two symbols, and no step between
  them.
- **Check 4 with a limit of 300** (the last column; not what step 54 does)
  finds those 3 as well, 36 of 36: asked of the pair, the model says that
  "an earlier call was approved" and "the call is never made" cannot both
  be. It asks 7.5 times as many pairs, and the conflicts that nobody
  planted double, 182 where 92. All but 2 of them are between two rules
  about who makes a call: with more pairs asked about, more of those rules
  are set against each other.
- The tables of such a set take nine hours to make one after the other: 50
  seconds to score a document of 39 rules, 45 runs, 12 configurations.
  `evaluate.py` now scores the runs of a set with a long document in
  processes side by side.

**The rule, set before the build** (plan.md 2.11). Not met in its first
half: the planted conflicts are found in 33 of 36 runs with either limit,
not in more. The second half holds as written, 9 of 9 runs either way; by
the finer count the higher limit adds one.

**Decision.** By the rule, and by gains against losses, step 54 would not
stay: no planted conflict more, two conflicts more that nobody planted, and
19 requests more for a change of 270. It stays because the limit was raised
at the user's request (2026-11-28), and because what it is for is not what
this set measures: on the real project one question in three of check 6 was
left out by the place of its rule (T55). The limit is one number,
`probe.MAX_QUESTIONS`. Check 4 stays at 40, as decided on the trial, before
this set was run; here a limit of 300 would have found 3 planted conflicts
more and doubled the others. It is one number too, `probe.MAX_PAIRS`.

---

## E39 — Held-out `eval29/`: a rule whose translation can never be obeyed is read again (2026-11-29)

**Question.** Does the second read of such rules (T56, plan.md 2.12) meet
the rule that was set before the build?

**How.** `eval29/` was run from scratch with the frozen code of step 55,
which has step 54: 45 runs, all finished (76 minutes on two GPUs). They are
compared with the runs of E38 under the limits of step 54, which is the
same code but for the second read. Doubtful conflicts are set aside.

| | Step 54 | Step 55 |
|---|---|---|
| rules in the checks whose translation can never be obeyed | 5 of 1,692 | 2 of 1,690 |
| rules read again for that reason, and of them with a new translation | | 9, 7 |
| a contradiction in other words: found | 18 of 18 | 18 of 18 |
| a chain of three rules | 9 of 9 | 9 of 9 |
| an example that breaks a rule | 6 of 9 | 8 of 9 |
| all planted conflicts | 33 of 36 | 35 of 36 |
| the change that should give no conflict: runs with one | 9 of 9 | 9 of 9 |
| the same, not counting conflicts between two rules about who makes a call | 1 of 9 | 0 of 9 |

- **The 5 of the runs before are right as they are**: all are "WHEN any call
  of X is made THEN it never succeeds for an item that is held back",
  written as `(and made succeeded held_back) => false`. No rule that was
  wrong in this way took part in the checks there.
- **The 9 of the runs with step 55.** Three are examples with "is called
  once", written as "called and not called" or with a count the list had
  no symbol for; all three take a new translation, two with a symbol
  `..._called_once`. Three are "the agent making it is the pass agent"
  written as `=> false`; two of them now have a symbol for the agent of
  that call, which also takes the rule out of the conflicts between rules
  about who calls. Two are "the band is sent a confirmation", and both
  take a new translation. One is a rule that is right as it is. So two
  keep their translation: that one, and one "the agent making it".
- **Two more planted conflicts are found**, both examples that break a rule.
  The runs are two sets of formalizations, so this may be the second read
  or the difference between two runs; the set cannot tell.

**The rule, set before the build** (plan.md 2.12). Met on its three points:
fewer such rules in the checks, 2 where 5; planted conflicts found in no
fewer runs, 35 where 33; the change that should give no conflict with one
in no more runs. Two of the three say little here: the 5 were right as
they were, and the third count is 9 of 9 either way, for the reason given
under E38.

**Decision.** Step 55 stays.

---

## T57 — TestingTheAgents from scratch with steps 54 and 55 (2026-11-29)

**Question.** What do the reports of the four changes say with the two
steps?

**How.** The four changes were run from scratch with the frozen code,
against the 24 spec files of the application (`--against "fs-*"`, 95 parts;
27 to 48 minutes for a change on two GPUs). It is the fourth formalization
of the project.

| Change | Conflicts, not doubtful | In the spec files of the change, with the parts that found each | With a rule of another spec file | Under one reading of an ambiguous rule | Doubtful |
|---|---|---|---|---|---|
| `add-instant-bulk-takedown-workflow`, cannot be built | 5 | 2: in 17 and 1 of 24 parts | 3 | 0 | 14 |
| `add-licence-expiry-sweep-workflow`, can be built | 2 | 1: in 1 of 24 parts | 1 | 0 | 23 |
| `add-page-retirement-workflow`, can be built | 2 | 2: in 2 and 1 of 23 parts | 0 | 0 | 33 |
| `add-scheduled-batch-republish-workflow`, can be built | 1 | 1: in 2 of 24 parts | 0 | 1 | 10 |

- **10 conflicts that are not doubtful**, where the three formalizations
  before have 13, 9 and 12 under the checks of step 53. The two reasons of
  the authors that the tool finds are in this one too: the two contracts on
  one function in 17 of 24 parts, and the missing approval.
- **The second read.** 66 rules had a translation that can never be obeyed
  and were read again; 42 took a new one. 16 such rules are in the checks,
  where 22 in the same 95 parts of the run before. "Only live pages are
  taken down", which was `takedown_succeeded => false` in one part of that
  run, has a symbol for the state of the page at the start in all 23 parts
  now, in 2 of them from the second read.
- **The page retirement change has 2 conflicts**, where 6 two steps ago and
  4 after step 53. Both are in 1 or 2 of its 23 parts.
- **A conflict that looks like the authors' third reason, and is not.** The
  change's rule that translation jobs are cancelled by the translation
  agent after a hand-over from publishing, against the existing rule that
  the agent who plans or asks for approval is the orchestrator. "The agent
  making it" is one fact about the run, so two rules about two calls
  clash. The third reason is the hand-over itself, against a rule of a
  third spec file.
- **Check 6** asked 2,704 questions and left out 15 (2,114 and 1,127 in the
  run before); check 5 asked all 640. Check 4 asked 3,769 pairs and left
  out 14,097, which the reports now say.
- No part failed to be read (the 7 that failed in the run before are all
  spec files of the test harness, which this run leaves out).

**Decision.** The reports of README.md are those of this run.

---

## T58 — Development: the read step told that a fact about one call names the call (2026-11-29)

**Question.** In `eval29/` every change has a conflict in every run between
two rules "WHEN a call of X is made THEN the agent making it is the Y agent"
(E38). Does a paragraph in the read prompt, for specs about runs, make the
model name the call in such a symbol?

**How.** The paragraph, after the one of step 52: "Several things of one
kind can happen in one run: two letters are sent, by two clerks. What is
said of one of them is then not a fact about the run. So a symbol about who
did something, with what, or how it ended names the thing it is about: "the
letter to the bank was sent by the head clerk", not "the sender is the head
clerk", which cannot be said of a run with two senders." `eval29/` run from
scratch with it, 45 runs, next to its runs with step 55 (E39).

| | Step 55 | With the paragraph |
|---|---|---|
| the 225 rules about who makes a call: the symbol names the call | 12 | 81 |
| ... it is about "the call" (`agent_is_ramp_agent`) | 210 | 105 |
| ... no agreed translation | 2 | 19 |
| ... the demand written as `false` | 1 | 20 |
| conflicts that nobody planted | 79 | 39 |
| the change that should give no conflict: runs with one | 9 of 9 | 5 of 9 |
| planted conflicts found | 35 of 36 | 33 of 36 |

- It works in about half of the runs: in 21 of 45 every such rule is still
  about "the call".
- Where the read step names the call for some of these rules and not for
  others, the others have no symbol left: 39 of the 225 lose their
  translation, 20 of them as `... => false`.

**Decision.** One more wording, T59.

---

## T59 — Development: the same paragraph, with a symbol for each of two things (2026-11-29)

**How.** One sentence more at its end: "A rule that says it of two things
needs a symbol for each: "the letter to the bank or to the court is sent by
the head clerk" is about bank_letter_sent_by_head_clerk and
court_letter_sent_by_head_clerk." `eval29/` from scratch again, 45 runs, in
two halves on the two machines.

| | Step 55 | First wording (T58) | Second wording |
|---|---|---|---|
| the 225 rules about who makes a call: the symbol names the call | 12 | 81 | 135 |
| ... no agreed translation, or written as `false` | 3 | 39 | 35 |
| conflicts that nobody planted | 79 | 39 | 27 |
| the change that should give no conflict: runs with one | 9 of 9 | 5 of 9 | 3 of 9 |
| planted conflicts found | 35 of 36 | 33 of 36 | 30 of 36 |
| ... an example that breaks a rule | 8 of 9 | 6 of 9 | 3 of 9 |
| symbols in a run, on average | 69 | 70 | 77 |

- **The paragraph spreads.** Told to name the thing a fact is about, the
  read step gives the facts of an example symbols of their own as well:
  "`assign_gate` succeeds once AND `ask_duty_manager` is never called" is
  `assign_gate_succeeded_once` and `ask_duty_manager_never_called`, and the
  rule that the example breaks speaks of `assign_gate_succeeded` and of an
  approved call of `ask_duty_manager`. Without the paragraph the example
  had used the rule's symbols. Check 6 is then not asked about the pair,
  because nothing says that the two outcomes exclude each other.
- So the more the wording does for the rules about who makes a call, the
  more planted conflicts are lost: 35, 33, 30 of 36.

**Decision.** The paragraph is not built, in either wording. Two tries,
where the plan said one. What the read step writes is left alone, and the
conflict is looked at where it is found: T60.

---

## T60 — Development: do two rules that clash speak of the same thing? (2026-11-29)

**Question.** Two rules about who makes two different calls clash through
one symbol about "the call". Can the model tell such a pair from a real
conflict, when it is shown the words of both rules?

**How.** No change to a formal model. In the saved runs of eight sets
(`eval20/`, `eval21/`, `eval22/`, `eval24/`, `eval26/` to `eval29/`; 357
runs), the pairs with a rule of the change that clash where both apply and
have each a condition of its own: 737 pairs, 90 of them planted and 79
between two rules about who makes a call. Each was shown to the model as
"Requirement A", "Requirement B", eight answers.

| | Planted pairs called "different" | Pairs about who makes a call called "different" |
|---|---|---|
| first form: a reason, then same, different or unclear; asked twice | 7 and 6 of 90 | 79 of 79, both times |
| second form: first what each demand is about, then the answer | 3 of 90 | 79 of 79 |

- **What went wrong with the first form.** The planted pairs it called
  different are of one kind: "WHEN a call of `ship_parcel` succeeds in a run
  with a plan THEN an earlier call of `request_signoff` in the run was
  approved" and "WHEN an express request is handled in a run THEN
  `request_signoff` is not called in the run". Both demands are about the
  call of `request_signoff`. The reasons compare the conditions: "these are
  different triggering events (shipping a parcel vs. handling an express
  request)". The second form asks first which thing each demand is about,
  and says that the conditions do not matter.
- **Scored with the mark** (a conflict of exactly the two rules of a pair is
  doubtful if more than half of the answers say "different"), doubtful
  conflicts set aside, all 357 runs:

  | | Without | With |
  |---|---|---|
  | conflicts that nobody planted | 81 | 2 |
  | changes that should give no conflict: runs with one | 11 of 153 | 1 of 153 |
  | planted conflicts found | 179 of 204 | 176 of 204 |

  On `eval29/`: 79 → 1, 9 of 9 → 0 of 9, and 35 of 36 either way. The 3
  planted conflicts that are lost are 2 of the kind above on `eval20/` and
  1 example that breaks a rule on `eval22/`.
- It costs two questions for a run on these sets, eight on `eval29/`.

**Decision.** This is step 56 (plan.md 2.13): check 7 of step 6, in the
second form. `eval30/` was run with the code before; it is asked there and
scored both ways.

---

## E40 — Held-out `eval30/`: two rules that clash, each about a call of its own (2026-11-29)

**Question.** Does check 7 (T60, plan.md 2.13) meet the rule that was set
before the build?

**How.** `eval30/` was run once with the code before, with `--whole-run
--examples "^Example:"`: 16 changes, 3 runs each, 48 runs of 21 rules, all
finished (34 minutes on two GPUs, 153 requests for a change on average).
Check 7 was then asked on the same runs with the frozen code: 62 pairs, 61
of them called "different". The runs are scored without and with its mark.
Doubtful conflicts are set aside.

| | Without | With check 7 |
|---|---|---|
| a call of an existing tool made by another agent in one kind of run: found | 12 of 12 | 12 of 12 |
| a call of an existing tool with another token in one kind of run: found | 2 of 12 | 2 of 12 |
| a rule about who makes the workflow's own call: runs with a conflict | 12 of 12 | 0 of 12 |
| a rule about the token of the workflow's own call: runs with a conflict | 1 of 12 | 0 of 12 |
| all planted conflicts: found | 14 of 24 | 14 of 24 |
| all changes that should give no conflict: runs with one | 13 of 24 | 0 of 24 |
| conflicts that nobody planted, all 48 runs | 37 | 0 |

- **All 37 are of the kind the check is for**: two rules about who makes a
  call, each about a tool of its own. "WHEN a call of `fill_batch` or
  `order_caps` is made THEN the agent making it is the bottling agent" and
  "WHEN a call of `open_weekend_shift` is made THEN the agent making it is
  the weekend agent" are `... => agent_is_bottling` and `... =>
  agent_is_weekend`, and check 4 says that the agent cannot be both. Check
  7, 8 of 8: different, "the agent making the call of fill_batch or
  order_caps" and "the agent making the call of open_weekend_shift".
- **The planted conflicts with another agent are not asked about**: "... is
  made in a weekend run" is a special case of "... is made", the same call.
  They stay as they are, 12 of 12.
- **The planted conflicts with another token are missed with and without
  the mark**, 10 of 12. "It carries the token of the cashier" and "it
  carries the token of the night warden" are two yes/no symbols, and check
  4 is split on whether both can be: "a single call cannot simultaneously
  carry two different authentication tokens", "a single API call can carry
  multiple authentication tokens". The words do not say "only". What we
  planted there is weaker than we meant it.
- It costs one question for a change on average, where a run has 153
  requests.

**The rule, set before the build** (plan.md 2.13). Met on its three points:
the changes that should give no conflict have one in 0 of 24 runs, where
13; the planted conflicts are found in 14 of 24 runs either way; the
conflicts that nobody planted are 0, where 37.

**Decision.** Step 56 stays.

---

## T61 — `eval29/` with check 7, and the limit of check 4 once more (2026-11-29)

**Question.** On `eval29/` a limit of 300 for check 4 found 3 planted
conflicts more and doubled the conflicts that nobody planted (E38). Those
were of the kind that check 7 marks. What does that limit give with check
7?

**How.** Check 7 was asked with the frozen code on three sets of saved runs
of `eval29/`: the runs with steps 54 and 55 (E39), and the runs of E38 with
a limit of 40 and of 300 for check 4. Doubtful conflicts are set aside.

| | Planted found, without the mark | Not planted, without | Planted found, with | Not planted, with | The change that should give none: runs with one, with |
|---|---|---|---|---|---|
| the runs with step 55, limit 40 | 35 of 36 | 79 | 34 of 36 | 1 | 0 of 9 |
| the runs of E38, limit 40 | 33 of 36 | 92 | 33 of 36 | 2 | 1 of 9 |
| the same runs, limit 300 | 36 of 36 | 182 | 35 of 36 | 2 | 1 of 9 |

- **With check 7 a limit of 300 costs nothing on this set**: 2 planted
  conflicts more than with 40 on the same runs, and the same 2 conflicts
  that nobody planted.
- Check 7 is asked of 370 to 496 pairs in 45 runs, and calls 95 in 100 of
  them "different". In two of the three askings it takes one planted
  conflict with it, an example that breaks a rule.

---

## T62 — TestingTheAgents with check 7 (2026-11-29)

**Question.** What do the reports of the four changes say with check 7, and
what does a limit of 300 for check 4 add there now?

**How.** No new formalization. Check 7 was asked on the 95 saved parts of
the last one (T57): 507 pairs, 394 called "different" and 92 "same". The
reports were made again from the parts. The same was done on the parts of
T55, which have every question of checks 4 and 6, cut at 40 and at 300.

The last formalization, with check 7:

| Change | Conflicts, not doubtful | In the spec files of the change, with the parts that found each | With a rule of another spec file | Under one reading of an ambiguous rule | Doubtful |
|---|---|---|---|---|---|
| `add-instant-bulk-takedown-workflow`, cannot be built | 3 | 2: in 17 and 1 of 24 parts | 1 | 0 | 16 |
| `add-licence-expiry-sweep-workflow`, can be built | 2 | 1: in 1 of 24 parts | 1 | 0 | 23 |
| `add-page-retirement-workflow`, can be built | 1 | 1: in 1 of 23 parts | 0 | 0 | 34 |
| `add-scheduled-batch-republish-workflow`, can be built | 1 | 1: in 2 of 24 parts | 0 | 1 | 10 |

- **7 conflicts that are not doubtful, where 10.** The 3 of the change that
  cannot be built are the authors' two reasons and nothing else: the two
  contracts on one function, as two rules in 17 parts and as three rules in
  1, and the missing approval.
- **The 3 that are marked**, each 8 of 8 "different": the token of an export
  against the token of an emergency takedown; the agent who plans against
  the agent who cancels translation jobs, which had looked like the third
  reason (T57); and, on the page retirement change, "only live pages are
  taken down" against "no takedown leaves a live page with a link to the
  page taken down", found in 2 of 23 parts.
- **The limit of check 4**, on the parts of T55, conflicts that are not
  doubtful over the four changes:

  | | Without check 7 | With check 7 |
  |---|---|---|
  | limit 40 | 11 | 7 |
  | limit 300 | 17 | 12 |

  Of the 5 that a limit of 300 adds with check 7, one comes from check 6
  and is there with either limit since step 54. One is the missing
  approval once more, the setting that the takedown tool needs an approval
  against the change's own example. 3 are on the page retirement change,
  which can be built: two between examples of two spec files, one between
  an example and a rule in 3 of 23 parts.

**Decision.** The reports of README.md are those of the last formalization
with check 7. On the limit of check 4: with check 7 a limit of 300 is free
on `eval29/` (2 planted conflicts more, none that nobody planted), and on
the real project it still brings 3 conflicts to a change that can be built
and no reason that was not found, for 4.5 times the questions. It stays at
40 until the user decides otherwise.

---

## T63 — The search for conflicts made faster, and what the solver names when it has a choice (2026-11-29)

**Question.** Scoring one document of about 40 rules takes most of a minute
(E38), and the tables of such a set held a GPU session for half an hour.
Can the search for conflicts (`checks._search`) be faster, with the same
findings?

**Where the time went.** A profile of one run of `eval29/`, 38 rules and 21
facts. In its two searches, with and without the facts, 5,512 groups of
up to three rules are asked about. 272 have a situation that can happen
and in which the rules cannot all be obeyed. For each of them the code
asked "does one rule alone forbid this situation?" with a new solver for
every rule: 6,566 solvers, more than half of the time. For 177 of the 272
the answer is yes, and they are not conflicts; 13 conflicts are reported.

**The change** (`checks._Screen`; no check and no prompt changes). Two
solvers are made once for a search, one that holds the facts and one that
holds the facts and all rules. A group is put to them as assumptions, the
conditions of its rules, and they answer two things: can this group have a
conflict, and does one rule alone forbid its situation? Only a group that
passes both is explained as before (`_minimal_conflict`). The two solvers
work on copies of the formulas in a Z3 context of their own.

**Three forms were tried.** The first was compared with the code before on
50 saved runs, gave the same findings there, and was not the same:

| | 50 saved runs: time in the checks | Saved runs of eight sets that differ from the code before |
|---|---|---|
| the code before | 375 s | |
| 1. the two solvers in the context of the vocabulary, in place of the questions asked before | 48 s | 10 of 287: another pair of rules named for a conflict in 2, another fact in 7, another example in 1 |
| 2. the two solvers in a context of their own, as a first test only | 338 s | 4 of 172: another fact in 3, another example in 1 |
| 3. as 2, and "one rule alone forbids it" is asked of them too (kept) | 48 s | 4 of 287: another fact |

**Why the findings can differ at all.** A spec of the OpenSpec tool
(`real5/`) has three rules about one command:

```
R3    "show" with no arguments                                  => the interactive prompt is shown
R4    "show" with no arguments, and the terminal not interactive => no prompt, a hint is printed
R14   "spec show" with no id, and the terminal not interactive   => no prompt, an error is printed
```

In the situation where R3 and R14 apply, R3 cannot be obeyed with R14. R4
applies there too, and R3 cannot be obeyed with R4 either. Each pair is an
explanation that cannot be made smaller. Z3 names one (its "unsat core"),
and which one depends on what its context was asked before. The code
before got R3 and R4, which the report had already; form 1 got R3 and R14,
one conflict more in the report, from the same formulas. The same holds for
two facts that each explain a conflict, and for the situation that Z3
shows as the example of a gap. With the quick questions in a context of
their own, the context in which a conflict is explained is asked less, and
the difference is smaller. It is not gone.

**The check on every saved run** (form 3). `experiments/results/` holds
9,426 runs with 8,954 different formal models. Each was analysed with the
code before (2 hours on 14 processes) and with form 3 (20 minutes on 9):

| | Formal models |
|---|---|
| the same findings, to the letter | 8,749 |
| the same findings, marks and facts; another situation shown as the example | 88 |
| the same findings and marks; another assumed fact named as the reason | 103 |
| something that is counted differs | 14 |

- **The 14.** In 3, of our first sets, a gap that was marked doubtful is not
  marked: up to three gaps are listed, Z3 gives another example, and the
  facts rule out one gap and not the other. In 11 the report says something
  else about the other reading of an ambiguous rule: which findings it
  would add or remove, how many gaps it would cover, and with that the
  remark "under one reading" on a finding. In 3 of the 11, all real specs,
  a conflict is in one list and not in the other: 3 with the code before
  only (2 doubtful, 1 under one reading), 1 with form 3 only (under one
  reading); 14,526 conflicts in all before, 14,524 now. Two of the three
  were traced, and are a situation with two explanations, as above.
- **The saved examples of the documents** give the same findings (11 of
  11), and so do the four reports of TestingTheAgents made again from the
  saved parts (T62): the same counts in every column. Of their 335
  findings one conflict has another example, and one doubtful conflict one
  more remark.
- **Times.** The 100 requirements of `size2/` (E14): 3.6 to 6.4 s for one
  model, where the code before takes 8 to 30 s today. The four reports of
  the real project from 95 saved parts: 36 s.

**Also measured, for the time a round takes.**

- The server's limit of answers written at once (`--max-num-seqs`), on two
  GPUs, with the same 900 requests of an evaluation (600 translations of a
  rule and 300 questions, eight answers each), one run each: 64 gave 2.8
  requests a second, 128 gave 3.1, 256 gave 1.9. It stays at 128.
- The queue: of two jobs of 2 GPUs submitted together the second waits
  (`QOSGrpGRES`). A session uses the 2 of the queue and 2 outside it when
  they are free, as before.

**Decision.** Form 3 is kept. It was meant to change no finding, and it
changes something counted in 14 of 8,954 saved analyses: said plainly, and
entry 40 of research_issues.md. Which explanation is named is still Z3's
choice. Making it ours (the rules whose conditions were forced, if they are
an explanation) would change what some saved runs report, so it is a
design change with a set of its own, and is not made here.

---

## T64 — Development: what comes back when a change is checked three times (2026-11-29)

**Question.** The 4 conflicts left on the three changes of the real project
that can be built are each found in 1 or 2 parts of one formalization, and
of four formalizations only the authors' two reasons came back in all
(T57). On our own sets, does a planted conflict come back when a change is
checked again, and does a conflict that nobody planted?

**How.** No model and no new run. Every change of the sets about an agent
was run three times. For the 138 changes with three finished runs, in the
result files of `eval20/` to `eval30/` without `eval26/` (for `eval29/` the
runs with check 7, T61): in how many of its three runs is each planted
conflict found, and each conflict that nobody planted? Doubtful conflicts
are set aside (`.scratch/back_trial.py`, with `evaluate.change_run`).

| | In 3 of 3 runs | In 2 | In 1 | In none |
|---|---|---|---|---|
| the 75 planted conflicts | 58 | 8 | 3 | 6 |
| the 5 conflicts that nobody planted | 0 | 1 | 4 | |

- A rule "reported if found in at least two of three runs" keeps 66 of the
  75 planted conflicts and 1 of the 5 others. One run alone finds 64 and 2
  on average.
- So on our sets a second and a third run buy little: few conflicts that
  nobody planted are left after the marks. What they show is that such a
  conflict does not come back, which is what the real project showed.
- Before check 7 the result was another: on `eval29/` 19 conflicts that
  nobody planted were in 3 of 3 runs (E39), of the kind that check 7 marks
  now. A mistake that is made in every run comes back in every run.

**Decision.** Nothing is built. It is the proposal for the next step
(plan.md 2, item 0): say of each finding in how many of two or three
readings of the specs it was found, at two or three times the cost of a
run. It needs `eval31/` first.

---

## T65 — Development: what comes back on real specs (2026-11-29)

**Question.** T64 counted our own sets, where few conflicts that nobody
planted are left. On real specs there are many. Does such a conflict come
back when the change is formalized again?

**How.** No model and no new run. (a) The changes of the OpenSpec tool's
repository, each run twice, with the questions of their last scoring
(`real3/` T33, `real4/` T34, `real5/` E28): in how many of its two runs is a
conflict found, doubtful ones set aside (`.scratch/back_trial.py`). (b)
TestingTheAgents: the three formalizations of T54, scored alike; and for
each conflict of today's reports (T62), whether those three have it.

(a) Real OpenSpec changes, two runs of each:

| | Changes | Planted conflicts: in both runs, in one, in none | Not planted: in both runs, in one |
|---|---|---|---|
| `real3/` | 16 | | 7, 12 |
| `real4/` | 26 | 11, 0, 2 | 47, 35 |
| `real5/` | 16 | 2, 2, 4 | 16, 25 |

- **Half of the conflicts that nobody planted come back**: 70 of 142 are in
  both runs. On these specs they are mostly one mistake made again, a rule
  against its own exception or two conditions that cannot hold together
  (T32). "In both runs" leaves 70, where one run has 106 on average.
- The planted ones: 13 of 21 in both runs, where one run finds 14 on
  average.

(b) The project of an agent system, three formalizations with the checks of
step 53, conflicts that are not doubtful:

| | Different conflicts | In 3 of 3 | In 2 | In 1 |
|---|---|---|---|---|
| the change that cannot be built | 8 | 4 | 0 | 4 |
| the three changes that can be built | 13 | 2 | 1 | 10 |

- The 4 of the first row that are in all three: the authors' two reasons,
  and two others. Of the 4 others that are in all three (2 in each row),
  the report of today, a fourth formalization, has one, which check 7
  marks, and not the other three.
- **Today's reports** (T62) have 4 conflicts on the three changes that can
  be built. None of the four is in more than one of the three earlier
  formalizations as a conflict that is not doubtful: 0, 0, 1 and 0 of 3.
  The two reasons on the first change are in all three.

**Decision.** The proposal of T64 stands, with a smaller claim: a second
formalization takes away what is made once, not a mistake that is made
every time. On real OpenSpec changes that is a third of the conflicts that
nobody planted; on the project of an agent system, as far as three older
formalizations can tell, the 4 that are left. It is step 57 (plan.md 2.14);
`eval31/` is written first.

---

## T66 — Development: `eval28/` with three symbol sets (2026-11-29)

**Question.** The second and the third symbol set of a run are read at
temperature 0.7, the first at 0. With `--whole-run` and `--examples`, are
they as good as the first, and what does "found with most of three" give?

**How.** `eval28/` with the code before step 57, each of its 20 changes once
with three symbol sets, in two halves on the two machines (`T66a`, `T66b`;
20 minutes). Scored with the code of step 57, doubtful conflicts set aside
(`.scratch/sets_trial.py`).

| | Runs | Planted conflicts found | Conflicts that nobody planted | Quiet changes with one |
|---|---|---|---|---|
| the first symbol set alone | 20 | 7 of 8 | 1 | 1 of 12 |
| the second alone | 20 | 6 of 8 | 0 | 0 of 12 |
| the third alone | 19 | 6 of 7 | 2 | 1 of 12 |
| found with any of the three | 20 | 7 of 8 | 2 | 1 of 12 |
| found with most of the three | 20 | 7 of 8 | 1 | 1 of 12 |

- **The symbol sets read at 0.7 are as good as the first.** In one run of
  20 the third listed another number of rules and was left out
  (`formalize_sets`); that run has two, and "most" means both there.
- **The three cases that the symbol sets do not agree on.** A planted
  example that breaks a rule (the print shop) is found with the first and
  the third, not the second: "most" keeps it. "It never succeeds for a
  vehicle that is flagged by customs" against "a night boarding names the
  deck" (the ferry) is found with the third only: "most" drops it. The same
  rule against the example of two vehicles, one flagged, is found with the
  first and the third, and stays: it is the translation that drops "for a
  vehicle that is flagged" (T52), a mistake made twice in three.
- One planted example is found with none of the three (the museum).
- A run costs 178 and 188 requests on average in the two halves; one
  symbol set cost 59 (E37).
- **The count** (`.scratch/count_change.py`). `checks.combine` now counts
  the symbol sets that have a finding as it is shown. On the two saved
  experiments with several symbol sets, "found with most" counts 43
  conflicts where 44 on `eval/` with links (E5; 1 of 63 runs differs), and
  the same 38 on `eval/` (E4).

**Decision.** The design of plan.md 2.14 is frozen as it was planned: the
other symbol sets stay at 0.7. Next: `eval31/`, each change twice with
three symbol sets, and a second symbol set of the real project.

---

## E41 — Held-out `eval31/`: with how many symbol sets a finding was found (2026-11-29)

**Question.** Does "found with most of three symbol sets" find the planted
conflicts that the first symbol set finds, and report no more conflicts
that nobody planted?

**How.** `eval31/`: four projects of the form of `eval28/` in new domains,
20 changes. Each change twice with three symbol sets, with the frozen code
(7ce1817), in two halves on the two machines (`E41a`, `E41b`; 30 minutes
each). Doubtful conflicts set aside (`.scratch/sets_trial.py`; the tables of
the two files have the same rows).

| | Runs | Planted conflicts found | Conflicts that nobody planted | Quiet changes with one |
|---|---|---|---|---|
| the first symbol set alone | 40 | 14 of 16 | 0 | 0 of 24 |
| the second alone | 40 | 11 of 16 | 3 | 2 of 24 |
| the third alone | 40 | 11 of 16 | 1 | 1 of 24 |
| found with any of the three | 40 | 16 of 16 | 4 | 3 of 24 |
| found with most of the three | 40 | 12 of 16 | 0 | 0 of 24 |

- **The rule set before the build is not met.** "Most of three" finds 12
  of 16 planted conflicts, where the first symbol set alone finds 14. It
  reports no conflict that nobody planted; neither does the first alone.
- **What is lost.** The 8 chains of three rules are found with all three
  symbol sets, in every run. The 8 examples that break a rule are found
  with two of three in 4 runs and with one of three in 4, never with all
  and never with none. Every reading finds such an example about half of
  the time (6, 3 and 3 of 8), so two readings rarely agree on it.
- **What goes.** The 4 conflicts that nobody planted have each one symbol
  set of three: three times "it never succeeds for a load that is marked
  for rewash" against the example of two loads, one of them marked (the
  translation that drops the restriction, T52), and once such a rule
  against a rule of the change.
- **The symbol sets read at 0.7 are worse than the first here**: 11 of 16
  each, where 14, and 3 and 1 conflicts that nobody planted, where 0. On
  `eval28/` (T66) they had been as good. Over both sets: 21 of 24 planted
  conflicts with the first, 17 of 24 and 17 of 23 with the others.
- A run costs 174 requests on average, three times one symbol set.

**Decision.** By the rule, "found with most" is not a way to read a report
on specs like ours: it loses the planted conflicts that a reading finds
half of the time, and takes away nothing that the first symbol set had.
Every conflict that all three symbol sets have is a planted one, and every
conflict that nobody planted has one of three; but a quarter of the
planted ones have one of three too. **Step 57 is taken out**: T67 has the
real project, and what was removed. Not tried: the other symbol sets read
at temperature 0, as the first is.

---

## T67 — TestingTheAgents with two symbol sets (2026-11-29)

**Question.** What do two symbol sets say about the four changes of the
real project?

**How.** The saved formalization of T57, with check 7 (T62), is the first
symbol set. For the second, every part was formalized once more with the
frozen code, read at temperature 0.7 as the second symbol set of a run is
(`.scratch/tta/second_set.py`; 95 parts, none failed, 24 to 37 minutes for
a change on two GPUs). The reports of both are made without a model, in 66
seconds for the four:

```
python -m speccheck --change $T/<name> --examples "^use: scenario$" --against "fs-*" \
    --formal "first/<name>/parts/formal_*.json" "second/<name>/parts/formal_*.json" --out both/<name>
```

Conflicts that are not doubtful:

| Change | First symbol set | Second | With either | With both |
|---|---|---|---|---|
| `add-instant-bulk-takedown-workflow`, cannot be built | 3 | 3 | 4 | 2 |
| `add-licence-expiry-sweep-workflow`, can be built | 2 | 3 | 5 | 0 |
| `add-page-retirement-workflow`, can be built | 1 | 3 | 3 | 1 |
| `add-scheduled-batch-republish-workflow`, can be built | 1 | 0 | 1 | 0 |

- **With both: 3 conflicts, where 7 and 9.** The 2 on the change that
  cannot be built are the authors' two reasons and nothing else: the two
  contracts on one function, in 17 and 16 of 24 parts, and the missing
  approval. The first reason once more as three rules is in the first set
  only, and the second set has one conflict of its own, in 1 part.
- **On the three changes that can be built: 1 with both, where 4 and 6.**
  The one that stays is between two examples of one request, the second
  with a circumstance of its own (another page links to the first one),
  which the translation leaves out. It is in 1 of 23 parts with
  each symbol set: a mistake that is made every time (T52).
- A rehearsal before the run, with an older saved formalization as the
  second set (that of T55, made before step 55, with today's questions),
  had given the same picture: with both, 3 on the change that cannot be
  built and 1 on the three others.

**Decision.** On this project two symbol sets do what T65 let expect: what
both have is the authors' two reasons and one conflict more, and 10
conflicts that one of the two has are not in the other. It costs a second
run.

**Taken out, the same day.** The step was first kept as an option that is
off, for this result. The user decided against it: the rule set for it is
not met, and code that failed its test still has to be read and
maintained. So step 57 is a failed attempt, and its code is not in the
tool: `checks.combine`, `cli.py`, `explain.render`, `evaluate.py` and
`experiments/agents/tally.py` are as before the step. The code is in
commit 7ce1817, with which the tables of E41 and of this entry can be made
again. `--symbol-sets` is as it was: for one document, counting the symbol
sets that have a finding at all. What stays of the step is `eval31/`, the
result files and these entries.

---

## T68 — The two earlier steps that had missed their rule, counted again on saved runs (2026-11-29)

**Question.** Step 57 was taken out because it failed its rule. Two earlier
steps had missed theirs and were kept at the time: the second read for a
rule whose translation demands nothing (step 41, E27), and the limit of 200
questions for checks 5 and 6 (step 54, E38). Do they give anything, with
the code of today? What gives nothing is to go.

**How.** No model and no new run. (a) The limit: in saved runs made with
200, the records of checks 5, 6 and 7 past the 40th are cut, with the
facts that came of them (`.scratch/cut_eval.py`; for the real project
`.scratch/tta/cut_limit.py`, and the reports made again). (b) The second
read: a formal model says which rules were read again and which took the
new translation (`"reread"`). They are counted by kind, and for each
conflict whether it has a rule that the second read repaired
(`.scratch/reread_count.py`). Doubtful conflicts are set aside.

(a) The limit of checks 5, 6 and 7:

| Saved runs | Limit 200, as saved | Cut at 40 |
|---|---|---|
| `eval29/` with steps 55 and 56 (T61), 45 runs: planted conflicts found | 34 of 36 | 32 of 36 |
| ... conflicts that nobody planted | 1 | 0 |
| `eval29/` with step 54 only (E38), 45 runs: planted, not planted | 33 of 36, 92 | 33 of 36, 91 |
| `eval30/`, `eval31/` (E40, E41) | no document has 40 questions | the same |
| the real project, the last formalization (T62): conflicts that are not doubtful | 7 | 8 |

- Only check 6 reaches the limit: in 23 of 45 runs on `eval29/`, and in 26
  of the 95 parts of the project (870 of 2,704 questions). Checks 5 and 7
  have at most 36 and 32 pairs in a part.
- **The two planted conflicts that a limit of 40 loses** are one case, an
  example that breaks a rule, in a change that adds a workflow of seven
  scenarios. The step it needs is question number 63 in one run and 104 in
  the other: the pairs with a rule of the change are asked first, and such
  a change has more than 40. In the runs of E38 this case was found with
  neither limit; it is found since step 55.
- On the project the conflict that a limit of 40 adds is on a change that
  can be built: a fact of a later question says that its situation cannot
  happen, which marks it doubtful. The authors' two reasons are there with
  either limit. In the formalization before, the higher limit had added
  one such conflict (T55).

(b) The second read, by the kind of rule:

| | Rules | Demands nothing: read again, repaired | Never obeyed: read again, repaired | Conflicts with a rule of the first kind that was repaired |
|---|---|---|---|---|
| the real project, the last formalization, 95 parts | 2,384 | 236, 202 | 66, 42 | 0 of 7 that are not doubtful; 11 of 83 doubtful |
| the real project, a second formalization (T67) | 2,384 | 244, 177 | 58, 48 | |
| real OpenSpec changes, `real4/` (E27) | 1,106 | 39, 27 | | 0 of 22 planted that are found; 9 of 156 not planted |
| real OpenSpec changes, `real5/` (E28) | 548 | 21, 11 | | 0 of 6 planted that are found; 1 of 57 not planted |
| `eval29/` (E39) | 1,719 | 15, 12 | 9, 7 | none of 35 planted, none of 79 not planted |
| `eval27/`, `eval28/`, `eval30/`, `eval31/` | 2,052 | 1, 1 | 0, 0 | none |

- **On the real project one rule in ten has a translation that demands
  nothing** (236 of 2,384), and the second read gives 202 of them one that
  is accepted. Without it they are reported as not checked.
- No conflict that is not doubtful has one of these rules: the authors' two
  reasons are found without the second read. On real OpenSpec changes the
  repaired rules are in 10 of 213 conflicts that nobody planted, and in no
  planted one.
- So the second read does what it was built for, most of all on the
  project it was not built on, and no finding has come of it yet.

**Decision.** Both stay. The limit of 200 finds 2 planted conflicts of 36
that a limit of 40 loses with the code of today, and it is one number. The
second read of step 41 is the same code as that of step 55, which met its
rule: to leave its first kind of rule out would remove no code, and would
leave one rule in ten of the real project unchecked. What goes is
`evaluate.py --outcome-pairs`, which only served the trial of a limit of
300 for check 4 (T55, T61: left twice).

---

## T69 — Development: do two rules that clash say so in their own words? The form of the question (2026-11-29, 2026-12-01)

**Question.** Which form of the question marks the conflicts that nobody
planted, and no planted one?

**How.** A pool from saved runs: the conflicts of two rules that are not
doubtful, each with a known answer. 480 from the sets about an agent
(`eval20/` to `eval31/`), from the real OpenSpec changes with a planted
conflict (`real4/`, `real5/`) and from two formalizations of the real
project: 271 planted, 209 not. Each was put to the model eight times
(`.scratch/words_pool.py`, `words_trial.py`). Marked means: more than half
of the answers.

| Form | Planted conflicts marked | Not planted: our sets | ... real OpenSpec changes | ... the real project |
|---|---|---|---|---|
| one rule at a time: its words, its formula and the situation; "does the formula say more than the words here?" | 31 of 271 | 6 of 13 | 51 of 186 | 8 of 10 |
| the two rules together: their words and the situation; "do they clash as they are written?" | 1 of 271 | 4 of 13 | 57 of 186 | 8 of 10 |
| the same, second round: the model first writes what has to happen for each rule to be obeyed; and a situation that breaks one rule by itself is no clash | 0 of 271 | 11 of 13 | 45 of 186 | 6 of 10 |

- **One rule at a time doubts planted conflicts.** A formula that says less
  than its words, "succeeds once for v9" written as "succeeds", was taken
  for one that says more.
- **What the first round of the second form missed.** "It never succeeds
  for a vehicle that is flagged" against "a boarding that succeeds in a
  night run names the deck", in a situation with a flagged vehicle and a
  boarding that succeeded: 8 of 8 "clash". That situation breaks the first
  rule by itself, and the two do not clash with each other; the solver's
  own test for this had been passed because a fact of check 6 was tied to
  the second rule being obeyed. And the same rule against the example of
  two vehicles: the model told the two apart in its summary, and answered
  "clash" in half of its answers.
- **A check on the older kinds of sets**, with the form of the second round:
  551 conflicts of `eval8/` to `eval19/`, `size2/` and `mixed/`. 6 of 358
  planted conflicts were marked, all of them two rules of `eval18/` with
  the one condition "no engineer is on duty". The trial showed it as
  "engineer_on_duty is FALSE (At least one engineer is currently on duty.)",
  and the model read the description and missed FALSE. The tool writes
  "FALSE: engineer_on_duty (...)" for that reason (`logic.describe`), and
  the check as built uses it.

**The check as built** (`probe.words`), asked on the saved runs of 16 result
files and on the saved parts of the real project. Doubtful conflicts are set
aside (`.scratch/words_score.py`):

| Saved runs | Formalizations | Planted conflicts found: without the mark, with it | Conflicts that nobody planted: without, with |
|---|---|---|---|
| the sets about an agent, `eval20/` to `eval31/` (ten result files) | 452 | 183, 183 of 215 | 13, 2 |
| `eval12/`, `eval14/`, `eval18/`, `eval19/` | 396 | 151, 151 of 162 | 173, 136 |
| real OpenSpec changes, `real4/` and `real5/` | 84 | 28, 28 of 42 | 186, 141 |
| all | 932 | 362, 362 of 419 | 372, 279 |

- **No planted conflict is marked**, of 362 that are found.
- The two that stay on the sets about an agent are guesses about how a
  system works that the model also makes here: "every batch is listed as
  turned" against "`turn_batch` is never called".
- **The real project**, the reports made again from the parts with the
  answers; conflicts that are not doubtful, without the mark and with it:

  | Change | The first formalization | The second |
  |---|---|---|
  | `add-instant-bulk-takedown-workflow`, cannot be built | 3, 3 | 3, 2 |
  | `add-licence-expiry-sweep-workflow`, can be built | 2, 1 | 3, 1 |
  | `add-page-retirement-workflow`, can be built | 1, 1 | 3, 2 |
  | `add-scheduled-batch-republish-workflow`, can be built | 1, 0 | 0, 0 |

  The authors' two reasons stay in both. On the three changes that can be
  built the conflicts go from 4 to 2 and from 6 to 3. A conflict of three
  rules is not asked about.

**Decision.** The form of the second round is built as check 8 of step 6.
It is asked of every conflict of two rules that the checks find and do not
doubt, in any spec, with the situation written as the tool writes it. That
took two rounds for the form, a check on the older sets, and one asking of
the check as built. `eval32/` was run with the code before, 120 runs, and
is not read; the question is asked there next.

---

## E42 — Held-out `eval32/`: do two rules that clash say so in their own words? (2026-12-01)

**Question.** Does check 8 leave the planted conflicts alone, and mark the
conflicts that nobody planted?

**How.** `eval32/`: four projects of the form of `eval28/` in new domains,
24 changes, each run five times with the code before step 58 (38b258f): 120
runs, all finished, 58 requests for a run. Check 8 was asked on these runs
with the frozen code (8464fd3): 96 questions, less than one for a run. The
same runs are scored without and with its mark, doubtful conflicts set
aside.

| | Without the mark | With the mark |
|---|---|---|
| planted conflicts found | 57 of 60 | 57 of 60 |
| ... a chain of three rules | 20 of 20 | 20 of 20 |
| ... a rule that says the opposite for one kind of run | 20 of 20 | 20 of 20 |
| ... an example that breaks a rule | 17 of 20 | 17 of 20 |
| conflicts that nobody planted | 1 | 0 |
| changes that should give no conflict, with one | 0 of 60 | 0 of 60 |

- **The rule set before the build is met.** None of the 57 planted
  conflicts that are found is doubted, where one in twenty was allowed;
  and the one conflict that nobody planted is doubted.
- **One conflict is little.** With the code before, the 60 runs of the
  changes that should give no conflict had none: an example next to a rule
  with a restriction, and an example with one more circumstance, came out
  right every time. So this set shows that the check costs nothing, and
  its gain rests on one case here. The weight is on the saved runs, 93 of
  372 conflicts that nobody planted, and on the real project (T69), which
  are not held out.
- The one: "it never succeeds for a film that is under embargo" against "a
  screening that succeeds in an open-air run names the square", in a
  situation with a film under embargo and a screening that succeeded. 7 of
  7 answers say "apart": the situation breaks the first rule by itself.
- Of the 96 questions, 93 were answered "clash" by most answers and 2
  "apart"; 1 had no majority.

**Decision.** Step 58 stays. `eval32/` is development data now.

---

## T70 — Development: numbers that do not fit. The ends of a range, and a total and its parts (2026-12-01)

**Question.** Step 59 (plan.md 2.16) has two halves. Does the search at the
ends of a range change anything on the saved runs, which have no range
against a limit? And what does the model answer when it is asked whether
one count is a part of another, and what do the facts of its answers add?

**How.** (a) No model: every saved formal model of every result file,
10,067, analysed with the code before and with the search
(`.scratch/speed_all.py`, `speed_compare.py`). (b) The question, in its
first form, on the saved parts of the four changes of the real project (95
parts) and on the saved runs of seven result files whose rules have
numbers (540 runs): 2,626 questions (`.scratch/parts_trial.py`,
`parts_score.py`). Every fact was read. The reports of the project were
made again from the parts, with no model.

(a) The search alone. The models have 16,452 conflicts with either code:
none is gained and none is lost. 10,061 of 10,067 models have the same
findings to the letter. The other 6 (4 runs, two of them saved twice)
differ in one mark: a conflict no longer "depends on the reading" of an
ambiguous rule. An example: "WHEN a comment receives its third report",
read as "exactly 3" and as "3 or more". With the second reading the old
search found no conflict, because with 4 reports the rules can be obeyed;
at the smallest value, 3, they clash as with the first reading. So the
conflict is there with both readings, and the report no longer says that
it is gone with one.

The first version asked the solver for the largest value in the context in
which conflicts are explained, and 44 models then showed another example
or named another fact (the solver's choice, T63). The questions are now
asked in the context of the quick test (`checks._Screen`), and those 44
are as before.

(b) The question:

| Saved models | Questions | Facts | Conflicts that the facts add |
|---|---|---|---|
| the real project, the change that cannot be built, 24 parts | 1,361 | 19, in 16 parts | the arithmetic reason, in 9 parts |
| ... the three changes that can be built, 71 parts | 856 | 21, all on one change | none |
| `eval20/` (E29), 48 runs | 255 | 3 | none |
| real OpenSpec changes, `real4/`, `real5/` (E27, E28), 84 runs | 97 | 1 | none |
| `eval8/`, `eval10/`, `eval12/` (E13, E16, E18), 288 runs | 53 | 0 | none |
| `eval32/`, the runs before step 58 (E42), 120 runs | 4 | 4 | none |

- **The facts are right.** 48 facts, 36 different ones. 46 say what the
  two descriptions say: the steps of a run are at least its delegations,
  or at least its audited calls and its delegations together; the calls
  of a tool are at least its calls that succeeded. 1 reads "the agent" as
  the agent that delegates. 1 is doubtful: "the number of times the tool
  was audited" names no tool, and 5 of 8 answers take the audits of two
  tools for parts of it. No conflict comes of that one.
- **A setting counts nothing.** "The configured maximum number of tool
  calls" against a count: "other" in 8 of 8 answers, for each of five
  counts of one part. The number of pages that a request names is called a
  part of no count.
- **The arithmetic reason is found in 9 of 24 parts**, and in none before.
  In 8 it is the budget of a run: the rule about the batch, the rule that
  a run stays inside its budget, and the rule that the budget is 40, "if
  the assumed facts hold", at the largest batch, 60. In 1, the part of the
  spec file that has the budgets, it is the budget of one agent, 12,
  against 60 delegations. With the fact written by hand the search finds
  it in 9 parts too: the question loses nothing there.
- **Where it is not found**, 15 parts: the rule about the batch is
  rejected in 9; its first reading has no range in 3; the range is one
  yes/no symbol in 1 ("n is in the range 1 to 60"); the rule has no
  numbers in 1; and in 1 another conflict of that rule is found first.
- **The reports of the project**, conflicts that are not doubtful:

  | Change | Before (T69) | With the search alone | With the question |
  |---|---|---|---|
  | `add-instant-bulk-takedown-workflow`, cannot be built | 3 | 3 | 5 |
  | ... among the rules of the change, with the parts that found each | 2: in 17 and 1 of 24 | the same | 3: in 17, 8 and 1 of 24 |
  | ... with a rule of another spec file | 1 | 1 | 2 |
  | `add-licence-expiry-sweep-workflow`, can be built | 1 | 1 | 1 |
  | `add-page-retirement-workflow`, can be built | 1 | 1 | 1 |
  | `add-scheduled-batch-republish-workflow`, can be built | 0 | 0 | 0 |

  The 5 on the change that cannot be built are three of the authors' four
  reasons and nothing else. One more conflict of that change is doubtful:
  an example of another request, "the case takes at most 8 steps", against
  the batch.
- **What it costs.** 57 questions for a part of the change that cannot be
  built, whose rules use 10 numbers in the middle part, 28 for a part of
  the fourth change, and 1 to 5 for the other two. A run of our own sets
  has none to 10.

**Decision.** The design of plan.md 2.16 is frozen with the question in
its first form. One try.

---

## E43 — Held-out `eval33/`: numbers that do not fit (2026-12-01)

**Question.** Does step 59 meet the rule that was set before the build
(plan.md 2.16)?

**How.** `eval33/`: four projects with a budget of steps and a cap on one
tool, 24 changes. Each change was run five times with the code before
(657c66a) and five times with the frozen code (51c4635), with `--whole-run
--examples "^Example:"`: 120 runs each, all finished, 46 minutes each on
two GPUs. A change costs 46 requests before and 58 after. Check 9 asks 13
questions for a run on average (1,549 in 120 runs), from 4 for a `chain`
change to 20 for a `sum` change, and gives 178 facts. Doubtful conflicts
are set aside.

| | Code before | Frozen code |
|---|---|---|
| planted conflicts found | 20 of 60 | 52 of 60 |
| ... a chain of three rules | 20 of 20 | 20 of 20 |
| ... a range of calls that goes past a cap (`direct`) | 0 of 20 | 18 of 20 |
| ... two counts that fit the budget alone and not together (`sum`) | 0 of 20 | 14 of 20 |
| changes that should give no conflict, with one | 0 of 60 | 0 of 60 |
| conflicts that nobody planted | 0 | 0 |
| doubtful conflicts about a change, not planted | 0 | 40 |

The runs of the frozen code, scored without one half of the step:

| | Planted found | `direct` | `sum` |
|---|---|---|---|
| as they are | 52 of 60 | 18 of 20 | 14 of 20 |
| without the facts of check 9 | 41 of 60 | 18 of 20 | 3 of 20 |
| without the search at the ends of a range | 20 of 60 | 0 of 20 | 0 of 20 |

- **The rule is met on its three points.** The planted conflicts of
  `direct` and `sum` are found in 32 of 40 runs, where in none, and 10 were
  asked. No change that should give no conflict has one, where 3 runs of
  60 were allowed. The chains are found in 20 of 20 runs both times.
- **`direct` needs the search only.** Its 18 conflicts are of two rules,
  the cap and the rule for a range, with no fact: "`change_die` succeeds
  at most 8 times" against "`change_die` succeeds d times, for every d
  from 1 up to 24", at d = 24.
- **`sum` needs both halves.** Its 14 conflicts are found at the largest
  value, with assumed facts. 11 need a fact of check 9; in 3 the facts
  step or a link had the total already. In one run of the mint: `strike_blank`
  succeeds 30 times and the work is handed over 30 times; the calls of
  `strike_blank` are at least those that succeeded (a voted fact); the tool
  calls and hand-overs of the run are at least the hand-overs plus the
  calls of `strike_blank` (check 9, 8 of 8 and 8 of 8 answers, "apart" 5
  of 8); and the budget is 40.
- **The 8 that are missed.** In 6, all in the greenhouse project, the
  first reading of the change's rule has no range: "for any n from 1 to
  25" is not in its condition. The rule is reported as ambiguous, and a
  number with no end is not tried. In 2, in the weaving mill, the model
  does not say that a roll that is started is an action, so the two counts
  are not added up.
- **The 40 doubtful conflicts are new, and all are marked.** 29 set the
  project's example ("`strike_blank` is called once") against the rule for
  a range at its largest value; they are marked for the example (step 44).
  11, all in the harbour project, rest on a wrong link: "`weigh_container`
  succeeds k times" was restated as "`sound_horn` succeeds k times", which
  goes past the cap on the horn at the largest k. Check 8 marks them: as
  they are written, the two rules do not clash.
- **The runs of the code before, scored with the frozen checks**: the
  search is used and the question was never asked in them. `direct` is
  found in 19 of 20 and `sum` in none. They have 7 conflicts that nobody
  planted and that are not doubtful, in 2 of 60 runs of changes that should
  give none: the wrong link of the harbour project. Checks 7 and 8 were
  asked in those runs before the search existed; in the runs of the frozen
  code check 8 is asked about such a conflict, and marks it.

**Decision.** Step 59 stays. `eval33/` is development data now.

---

## T71 — The change of the real project next to two spec files at once (2026-12-02)

**Question.** One of the authors' four reasons is not found: a hand-over
from one specialist to another, where only the orchestrator may delegate.
Their account of it names three spec files: the change, the one about
routing and the one about roles. A project in parts sets a change against
one spec file at a time. Is the reason found when the three are one
document? This was asked before building anything (plan.md, section 2).

**How.** A small project with the change and those two spec files: 50
scenarios, one document of 29,000 characters. It does not fit the read
step as it is: the server's window is 32,768 tokens and 24,576 are kept
for the answer. For this trial the answer got 16,000
(`.scratch/tta/three_run.py`). Three runs from scratch with the code of
step 59, 8 to 9 minutes each on two GPUs.

| What the report has | Runs, of 3 |
|---|---|
| the two contracts on one function | 3 |
| the missing approval | 3 |
| the arithmetic reason: the budget of a run against the largest batch | 3 |
| the hand-over between two specialists | 0 |
| a conflict that is not one (below) | 3 |

- **The three reasons that the tool finds are found from scratch, in
  every run.** For the arithmetic one this is the first run from scratch
  on the project: T70 had asked the question of step 59 on saved parts.
- **The hand-over is not found, and by the scenario lines it is no
  contradiction.** The only scenario that says who may delegate is about a
  run without a plan (there, at most one delegation, and by the
  orchestrator only), and a run of the new workflow has a plan. The clause under that scenario says more than its
  lines: it asks that only the orchestrator delegates in every such run,
  with a plan or without. The authors' reason rests on that clause, and on
  the procedure of a skill, which the spec file about roles states as a
  rule about a text that is inspected, not about a run. The tool formalizes
  the WHEN and THEN lines.
- **The conflict that is not one**: the rule that a run without a plan
  has at most one delegation, against the rule for a batch, at its largest
  value, 60 delegations. The rule for a batch also demands that the plan is written
  once, so a run that obeys it is no run without a plan. "The run has a
  plan" and "the plan was written once" are two symbols with nothing
  between them, and check 8 says "clash" in 7 of 8 answers. In the 24 parts
  of T70 the first of the two rules was rejected, so the conflict was not
  there.
- **Two spec files and a change do not always fit one read.** These three
  are over the window by a little, because of the clauses, which are in
  the document.

**Decision.** "A change next to two spec files at once" is not built. On
the real project it would not find the reason it was meant for, and its
documents do not all fit. What that reason needs is another thing: the
clause of a scenario, where it says more than the lines. Whether to build
that is for the user to decide.

---

## T72 — Development: the clause of a scenario. Four forms, none kept (2026-12-02)

**Question.** In the real project a scenario carries, under its WHEN and
THEN lines, a block in a formal notation: the clause that the project's
checker runs. 197 scenarios of the application's spec files and of the
four changes have a block that states a rule (the others name a recorded
case). The one reason that is not found is in such a block (T71). Can the
tool use the block: say where it differs from the lines, or take it as a
second reading of the rule? The user chose this direction on 2026-12-02.

**How.** On saved data of the project, before a plan and before a set.
(1), (2) A question about one scenario, with its lines and its block, 8
answers: asked once for each of the 197. (3) The block translated 8 times
with the prompt of step 2 and one more paragraph, and Z3 asked whether the
translations mean what the rule's own translation means, as for the second
reader of step 7: 1,572 rules in the 95 saved parts. (4) One more paragraph
for the read step, which tells it to write a rule as its block has it where
the two differ: the part with the spec file about routing, three runs from
scratch.

| Form | What it gave |
|---|---|
| 1: "do the lines and the block say the same?" | "differs" for 58 of 197, "same" for 130, no majority for 9 |
| 2: the same, and the model names one case that the two judge differently | "differs" for 67, "same" for 111, no majority for 19 |
| 3: the block as a second reading, compared by Z3 | not confirmed for 250 of 1,572 rules; about 210 accepted rules would become ambiguous |
| 3 and 1 together: both must say that the two differ | 115 of 1,572 rules, 30 different scenarios |
| 4: the read step is told to follow the block | 0 of 31 rule texts changed, in 3 of 3 runs |

- **The rule of T71 is seen by forms 1 and 2**: 7 of 8 answers say
  "differs", and the block is restated rightly (every delegation is the
  orchestrator's in every such run; the limit of one delegation is for a
  run without a plan). But it is one of 58. Most of the others are details
  that no author would call a difference: the lines say "a call that
  succeeds" and the block does not say which calls it is run on; "an
  integer between 1 and 5" against a range that 3.5 would pass; a comment
  that holds a forbidden word. Some are misreadings of "not A or B".
- **Asking for a concrete case does not cut them.** With form 2 the model
  finds such a case for more scenarios, not fewer.
- **The symbols come from the lines** (form 3). Where a part has one
  symbol for "a read tool succeeds in a run without a plan", the reading
  of the block cannot be written, and its translation keeps "without a
  plan". And where the block is translated with other symbols than the
  rule, Z3 calls the two different: one rule of a change is flagged in 7 of
  15 parts, another in 10 of 24, most in none or a few.
- **The read step copies the lines** (form 4), as its prompt asks first.
  The added paragraph changes no rule text.

**Decision.** Nothing is built. In this project the block is the more
exact statement nearly everywhere, so "where do the two differ" has no
short answer, and the formal model is made from the lines. A contradiction
that is only in a block stays out of reach: a limit of reading the
scenario lines.

---

## E44 — A second main model: `thelamapi/next-70b` does every step (2026-12-02, 2026-12-03)

**Question.** Every number so far is from one model, Qwen. What does the
tool find when another local model does all of its steps, with nothing
changed for it? (The plan was written before the run: commit 3390bc8, and
the "How" below.)

**How.**

1. *The model.* `thelamapi/next-70b` (Llama architecture, 70B). Until now
   it was only the optional second reader. Here it lists the symbols,
   translates, proposes facts and links, answers the questions of step 6
   and words the findings. It runs with 8-bit weights, and its server
   keeps the cache of a request in 8 bits too; vLLM warns that this may
   cost accuracy.
2. *Nothing is tuned for it.* The code and the prompts are those of commit
   40f4cf6. Two settings follow from its server and are not in the tool:
   next to the model a GPU has room for about 31,000 tokens of requests,
   so its window is 16,384 tokens, where Qwen's is 32,768, and the answer
   of the read step gets 8,192 tokens, where 24,576. The documents of
   these sets are at most 2,300 characters.
3. *The sets*, every version 3 times: `specs/` (the development specs,
   with the two examples of the Kiro blog), `eval12/` (36 single specs),
   `eval15/` (36 changes to OpenSpec projects) and `eval33/` (24 changes
   to projects about an assistant that calls tools, with `--whole-run
   --examples "^Example:"`).
4. *The comparison.* Qwen with the same code: run again 3 times on
   `specs/`, `eval12/` and `eval15/`, whose saved runs were made by older
   code; for `eval33/` the first 3 of the 5 runs of E43.
5. *The count.* Doubtful findings are set aside. A run that does not
   finish counts as a run that finds nothing. A planted defect is counted
   by run, and by how many of its 3 runs find it.
   `python -m experiments.two_models A.json B.json` makes the table of one
   set.
6. *No rule to keep or drop* was set, because nothing is built.

Two GPUs of the queue, one model after the other: about an hour for each.

| | Qwen | next-70b |
|---|---|---|
| runs that finish | 300 of 300 | 292 of 300 |
| planted conflicts found, `specs/` | 15 of 18 | 2 of 18 (5 by hand, see below) |
| ... `eval12/` | 31 of 36 | 18 of 36 |
| ... `eval15/` | 69 of 72 | 7 of 72 |
| ... `eval33/` | 32 of 36 | 2 of 36 |
| ... the four sets | 147 of 162 | 29 of 162 |
| the 54 planted conflicts: found in all 3 runs / in some / in none | 48 / 3 / 3 | 6 / 8 / 40 |
| planted conflicts found, the doubtful ones counted too | 153 of 162 | 53 of 162 |
| planted gaps found, `eval12/` and `eval15/` | 18 of 18, 18 of 18 | 15 of 18, 7 of 18 |
| planted unclear rules found, `eval12/` | 20 of 36 | 20 of 36 |
| versions that should give no conflict, with one | 1 of 72 | 0 of 72 |
| conflicts that nobody planted | 10 | 9 |
| rules whose translations are thrown out | 5 of 1,962 | 559 of 1,907 |
| requests for one run, `eval12/`, `eval15/`, `eval33/` | 40, 73, 58 | 23, 32, 29 |

By kind of planted conflict, by run:

| Set | Kind | Qwen | next-70b |
|---|---|---|---|
| `eval12/` | two rules that clash in the same words (`direct`) | 13 of 18 | 14 of 18 |
| | a condition said in other words (`overlap`) | 18 of 18 | 4 of 18 |
| `eval15/` | `direct`, `modified`, `property`, `status` | 18, 18, 18, 15 of 18 | 6, 0, 1, 0 of 18 |
| `eval33/` | `chain`, `direct`, `sum` | 12, 10, 10 of 12 | 2, 0, 0 of 12 |

- **The second model can do every step, and it raises no false alarm.**
  292 of 300 runs finish. No version that should give no conflict gets one
  that is not doubtful. But it finds 29 of the 162 planted conflicts,
  where Qwen finds 147.
- **Where the two are close.** Single specs in the Kiro format: two rules
  that clash in the same words (14 and 13 of 18), the planted gaps of
  `eval12/` (15 and 18 of 18), the planted unclear rules (20 of 36 each).
- **Cause 1: the first step copies the sentence of a requirement, not its
  scenario.** Its prompt says: "one scenario is one rule. Copy its text
  word for word". The harbour project has the requirement "A run SHALL
  sound the horn rarely." and under it the scenario "WHEN a call of
  `sound_horn` succeeds in a run THEN `sound_horn` succeeds at most 12
  times in that run". Qwen copies the scenario, in every rule of
  `specs/`, `eval15/` and `eval33/` (30, 864 and 480). next-70b copies the
  sentence: alone in 480 of 480 rules of `eval33/`; alone in 234 and in
  front of the scenario in 475 of the 802 rules of `eval15/`. The 12 is
  gone, and the eight translations of "rarely" are `<= 4`, `< 4` three
  times, `< 3`, `< 2` twice and `= 0`: they do not agree, and the rule is
  thrown out. Where a requirement has a title and no sentence (the
  OpenSpec versions of `eval12/`) next-70b copies the scenario, in 273 of
  277 rules.
- **Cause 2: the translations use names that are not in the list of
  symbols.** Such a translation cannot be read and has no vote. For "WHEN
  the feeding time comes AND the feeder is empty, THE Tank Controller
  SHALL alert the keeper" the list of next-70b has `keeper_alerted`; 6 of
  its 8 translations write `alert_keeper`, one `alert` and one
  `tank_controller_alerts_keeper`, and the rule is thrown out although the
  eight mean the same. For the rule before it the list has no name at all
  for "release a portion of food", and the eight make up six. Its list is
  also shorter: 10.6 symbols for a run of `eval12/` where Qwen lists 13.6,
  12.1 where 16.7 on `eval15/`.

  | Translations with a name that is not in the list | Qwen | next-70b |
  |---|---|---|
  | `eval12/` | 2 of 4,464 | 872 of 4,448 (20%) |
  | `eval15/` | 4 of 6,912 | 2,339 of 6,400 (37%) |
  | `eval33/` | 6 of 3,840 | 92 of 3,817 (2%) |

  Of the 79 rules of `eval12/` that are thrown out, 64 have such a name in
  half or more of their answers; of the 314 of `eval15/`, 229. In
  `eval33/` it is cause 1 that throws the 156 out.
- **Cause 3, smaller: a state is listed as an event.** "WHEN a
  performance is running THEN the system holds back all coats" names a
  state with the word WHEN. next-70b lists `performance_running` as an
  event, and the conflict with "WHEN a guest shows a token THEN the system
  releases the coat" then needs two events in one moment, which the tool
  marks as doubtful. Of its symbols 41% are events on `eval12/`, 55% on
  `eval15/` and 58% on `eval33/`, where 24%, 26% and 30% of Qwen's. 15 of
  the planted conflicts that it finds carry that mark, where 3 of Qwen's;
  the 12 of `eval12/` and `eval15/` are all of this kind ("WHEN a league
  match is on", "WHEN the telescope mirror is being cleaned").
- **The question whether two rules clash as they are written (check 8)
  costs one conflict.** In `order`, "WHEN an order is submitted AND
  inventory is unavailable, THE Order System SHALL place the order on
  backorder" against "THE Order System SHALL NOT place any order on
  backorder" is found in 3 of 3 runs and marked "apart" by 8 of 8 answers
  each time: the situation is shown as "FALSE: inventory_available (The
  inventory for the ordered items is available.)", and the answers read it
  as "inventory is unavailable, which is false here". Two more planted
  conflicts carry the mark, in `eval15/`, and there it is right about the
  texts it was given: "keep the air of the workshop clean" and "keep the
  workshop quiet" are the sentences of cause 1.
- **The 8 runs that stop**, all in `eval15/`: the first step leaves out
  the last scenario or two of the document ("the read step did not keep
  the scenario labels R8").
- **One count is wrong by the way it is made.** A planted conflict of a
  single spec is named by the position of its rules. In `auth_openspec`
  next-70b lists 8 rules where the document has 5 scenarios (three
  sentences of requirements are rules of their own), so the positions
  shift. The planted conflict "at 5 failed attempts the account is locked"
  against "an administrator's account is not locked" is there in 3 of 3
  runs under other numbers, and is counted among the conflicts that nobody
  planted. Matched by hand: 5 of 18 on `specs/` and 32 of 162 in all; 6
  conflicts that nobody planted, where 9. In `eval12/` the positions are
  the same for both models, and a change is matched by its labels.
- **Qwen, run again with today's code**, is where it was: 69 of 72 on
  `eval15/` (E21: 69 of 72 in its first three runs), 31 of 36 on `eval12/`
  (E18, scored with today's checks: 34 of 36). Its 3 misses on `specs/`
  are Kiro's second conflict of `order`, found in 3 of 3 runs and marked
  doubtful because it rests on an assumed fact that the checks doubt. Its
  10 conflicts that nobody planted are all in `eval12/`.

**What it means.** The numbers of this project are those of the tool with
Qwen. The prompts were written and tried with Qwen only, and what the
second model does otherwise is in the first step: which line it copies as
a rule, which names it lists, what it calls an event. Every later step
works on that. Nothing was built or changed. Two things are not tried
(experiments.md 9.25): to take the text of a rule from the parsed
document, not from the model's copy; and to hold a translation to the
names of the list. Either is a design step and needs a new set first.

**Decision.** None to make: no rule was set. The four sets were
development data before.

---

## T73 — Development: step 60 on saved runs. Where the words of a rule come from, and a name that is not listed (2026-12-03)

**Question.** In E44 the second model lost most planted conflicts in the
first step: it copies the sentence of a requirement where the prompt asks
for the scenario, and its translations use names that it did not list.
Step 60 (plan.md, section 2) takes the words of a labelled rule from the
document, and holds a translation to the listed names in one of two forms.
Two things were looked at on saved runs before the build: what the first
half does to Qwen's rules, and which form of the second half helps.

**1. The words of a scenario, next to Qwen's copies.** The saved runs of
Qwen on every set with changes (71 result files) hold 30,362 rules that
carry the label of a scenario. Compared are the letters and digits of
Qwen's copy and of the lines that the document has under the header.

| Where the scenario ends | The same | Qwen's copy is shorter | Qwen's copy is longer | Other |
|---|---|---|---|---|
| at the next header | 30,164 | 180 | 0 | 18 |
| at the first empty line | 30,258 | 5 | 87 | 12 |
| at the next header, or before a paragraph of its own after an empty line | 30,307 | 5 | 38 | 12 |

- Every difference is in the real projects. In our own sets the copy is
  the lines, in every rule.
- *At the next header* takes in a sentence that stands after the scenario
  and is about something else: after "... AND validation tools SHALL flag
  duplicate headers as errors" comes a new paragraph, "Requirement headers
  SHALL serve as unique identifiers ...", with no header of its own. Qwen
  leaves it out, rightly.
- *At the first empty line* cuts a scenario that has two WHEN and THEN
  groups with an empty line between them (49 of the 87).
- The third way is built. Of its 38 longer copies, 30 are a template in a
  code block after "SHALL explicitly describe each change:", which the
  step now leaves out.
- The marks: Qwen writes a scenario without the list marks and the bold,
  and without the code marks in 15,172 rules where the document has them
  (it keeps them in 3,924). The step writes it that way: 25,687 of
  the 30,362 rules are the same to the letter.

**2. The second model, from the read step of its 292 saved runs (E44).**
The symbols and the rules are those that the saved run has. A rule whose
words change is translated again, 8 times, and judged. A rule that is then
not accepted, and of whose translations half or more use a name that is
not in the list, is tried in two forms: *told* (translated once more, with
one more paragraph that names the names that are not in the list), and
*read again* (the second read of step 3, which adds symbols, and then
translated with the longer list). Script: `.scratch/try60.py`.

| | `specs/` | `eval12/` | `eval15/` | `eval33/` | all |
|---|---|---|---|---|---|
| rules | 69 | 556 | 802 | 480 | 1,907 |
| accepted, as saved | 57 | 444 | 449 | 268 | 1,218 |
| the document's words are not the model's copy | 15 | 0 | 730 | 480 | 1,225 |
| accepted with the document's words | 55 | 444 | 411 | 349 | 1,259 |
| not accepted, with a name that is not listed | 5 | 67 | 315 | 31 | 418 |
| of these, accepted when told | 2 | 8 | 36 | 12 | 58 |
| of these, accepted when read again | 3 | 49 | 232 | 17 | 301 |
| not accepted for another reason | 9 | 45 | 76 | 100 | 230 |

- **Example.** "WHEN the feeding time comes AND the feeder is empty, THE
  Tank Controller SHALL alert the keeper." The list of that run has no
  symbol for the alert, and the eight translations write `alert`,
  `alert_keeper` and `tank_controller_alerts_keeper`. Told that these are
  not in the list, the model writes such names again, and the rule stays
  rejected. Read again, it adds `keeper_alerted`, and the rule is accepted
  as `(and feeding_time feeder_empty) => keeper_alerted`.
- **Telling does not help because there is nothing to hold to.** 3,026 of
  the 3,340 translations that were told have such a name again. The name
  is missing from the list; in most rules it is not a listed name written
  another way.
- **With the document's words fewer rules of `eval15/` are accepted at
  first** (411 where 449). The model made its list for the sentences it
  copied, so what the scenario says has no symbol. The second read then
  adds it (232 of 315).
- **Accepted is not right.** "... THEN the system offers the pilot another
  glider" was accepted after the second read as `... =>
  pilot_asks_for_another_glider`. This trial counts rules; it does not run
  the facts, the questions or the checks. What the step finds, and what it
  costs in false alarms, is for `eval34/` to say.

**Chosen:** the second read, for a rule that is not accepted. Both halves
are built and frozen (commit `3b76024`).

**A bug of the script, not of the tool.** Its first two starts ended
after four seconds with no error text. The client library asks Windows
for its version at the first request of a process, and 16 threads doing
that at once end the process. In the tool the first request of a run is
the single read request, so this does not happen there.

## E45 — A third main model: `openai/gpt-oss-120b` does every step (2026-12-03)

**Question.** In E44 a second model, with nothing changed for it, found a
fifth of what Qwen finds. Is that model the exception, or does the tool fit
only Qwen? (The user, 2026-12-03: "I want to do 1 and 2". The plan was
written before the run: commit 3d2002e, and the "How" below.)

**How.**

1. *The model.* `openai/gpt-oss-120b`, of a third family, with 4-bit
   weights as its makers publish them (61 GiB). It is the strongest model
   in the cluster's cache that fits one GPU; the strongest open models of
   today need several hundred GiB.
2. *Nothing is tuned for it.* The code and the prompts are those of E44.
   Its window is 32,768 tokens, as Qwen's. One thing is different and
   cannot be switched off: this model always reasons before it answers,
   and the reasoning counts against the token limit of a request. The tool
   sends no setting for it, so it reasons at its own default length (a
   default of the server changed nothing in a trial: 8 answers took 1,882
   tokens with the default "low", 960 with "low" in the request). An
   answer that is cut off by the limit is dropped, as the tool drops it.
   The plan said: if a first trial on `specs/` loses more than one answer
   in ten that way, the token limits are doubled. It lost none of 504, so
   they stayed; in all runs 3 of 15,192 translations were dropped.
3. *The sets and the counts* are those of E44: `specs/`, `eval12/`,
   `eval15/` and `eval33/`, every version 3 times; doubtful findings set
   aside; a run that does not finish counts as one that finds nothing. The
   columns of Qwen and of `next-70b` are the runs of E44.
4. *No rule to keep or drop*: nothing is built.

Two GPUs outside the queue. The 300 runs took 2 hours and 17 minutes; a
run writes 65,000 to 125,000 tokens, where Qwen writes 20,000 to 31,000.

| | Qwen | next-70b | gpt-oss-120b |
|---|---|---|---|
| runs that finish | 300 of 300 | 292 of 300 | 290 of 300 |
| planted conflicts found, `specs/` | 15 of 18 | 2 of 18 (5 by hand) | 6 of 18 (9 by hand, see below) |
| ... `eval12/` | 31 of 36 | 18 of 36 | 23 of 36 |
| ... `eval15/` | 69 of 72 | 7 of 72 | 36 of 72 |
| ... `eval33/` | 32 of 36 | 2 of 36 | 25 of 36 |
| ... the four sets | 147 of 162 | 29 of 162 | 90 of 162 |
| the 54 planted conflicts: found in all 3 runs / in some / in none | 48 / 3 / 3 | 6 / 8 / 40 | 23 / 14 / 17 |
| planted conflicts found, the doubtful ones counted too | 153 of 162 | 53 of 162 | 130 of 162 |
| planted gaps found, `eval12/` and `eval15/` | 36 of 36 | 22 of 36 | 36 of 36 |
| planted unclear rules found, `eval12/` | 20 of 36 | 20 of 36 | 17 of 36 |
| versions that should give no conflict, with one | 1 of 72 | 0 of 72 | 2 of 72 |
| conflicts that nobody planted | 10 | 9 | 12 |
| rules whose translations are thrown out | 5 of 1,962 | 559 of 1,907 | 9 of 1,899 |
| requests for one run, `eval12/`, `eval15/`, `eval33/` | 40, 73, 58 | 23, 32, 29 | 43, 61, 71 |

By kind of planted conflict, by run:

| Set | Kind | Qwen | next-70b | gpt-oss-120b |
|---|---|---|---|---|
| `eval12/` | two rules that clash in the same words (`direct`) | 13 of 18 | 14 of 18 | 14 of 18 |
| | a condition said in other words (`overlap`) | 18 of 18 | 4 of 18 | 9 of 18 |
| `eval15/` | `direct`, `modified`, `property`, `status` | 18, 18, 18, 15 of 18 | 6, 0, 1, 0 of 18 | 18, 3, 9, 6 of 18 |
| `eval33/` | `chain`, `direct`, `sum` | 12, 10, 10 of 12 | 2, 0, 0 of 12 | 12, 11, 2 of 12 |

- **The second model is the exception in the first step.** The third
  model does what the prompt of the first step asks, as Qwen does. It
  copies the scenario and not the sentence above it: in 848 of the 864
  rules of `eval15/` and in 407 of 414 of `eval33/` (Qwen in all of them;
  `next-70b` in 93 of 802 and in none of 480). Its translations hold to
  the names it listed: on `eval12/`, `eval15/` and `eval33/`, 2 of 14,685
  have a name that is not in the list (Qwen 12 of 15,216; `next-70b` 3,303
  of 14,665). Its list is as long as Qwen's (16.6 symbols for a run of
  `eval15/`, where 16.7 and 12.1). 9 of its 1,899 rules are thrown out.
- **It finds less than Qwen all the same: 90 of 162, where 147.** With the
  doubtful conflicts counted, 130 where 153. Most of the difference is one
  decision of the first step.
- **Cause 1: a state is listed as an event.** "WHEN an air show is taking
  place THEN the system shows the programme at the clubhouse and does not
  clear any pilot for launch" against "WHEN a pilot asks for a launch AND
  the winch is free THEN the system clears the pilot for launch". Both
  models translate the two rules in the same way. Qwen lists
  `air_show_taking_place` as a state; the third model lists it as an
  event, something that happens at one moment. The conflict then needs two
  events in one moment, and the tool marks it as doubtful. 40 planted
  conflicts are found and set aside for this (33 in `eval15/`, 4 in
  `eval12/`, 3 in `specs/`), where 3 of Qwen's. Not many more of its
  symbols are events (27%, 33% and 31% on `eval12/`, `eval15/` and
  `eval33/`, where 24%, 26% and 30% of Qwen's); they are the states that
  a document names with the word WHEN, and those are what the planted
  conflicts of `eval15/` are about. This is cause 3 of E44.
- **Cause 2: a scenario with two demands is returned as two rules.** "WHEN
  olaf sends a weighed request for k containers of a stack AND k is
  between 1 and 15 THEN `weigh_container` succeeds k times AND
  `lift_container` succeeds k times" has the label R5. The third model
  returns the rules R5.1 and R5.2, one for each demand. A change check
  needs every label once, so the run stops ("the read step did not keep
  the scenario labels R4, R5"). 10 of the 72 runs of `eval33/` stop this
  way, in six versions, and with them 3 planted conflicts. No run of the
  other sets stops.
- **Cause 3: the numbers that do not fit (`sum` in `eval33/`): 2 of 12,
  where Qwen has 10.** Three of the twelve runs are among those that
  stop. In the others the conflict is not there at all, also not as a
  doubtful one.
- **Cause 4: two names for one thing, and the question about them.** "THE
  Tank Controller SHALL release a portion of food into the tank" is
  written with `release_food`, and "WHILE the tank is being treated with
  medicine, THE Tank Controller SHALL keep all food out of the tank" with
  a name of its own, `food_allowed`. The link between the two is made
  (step 5: not allowed means not released). The question that checks a
  link then asks whether "food is not allowed" and "food is released" can
  both be the case, and in 2 of the 3 runs the model answers that they can
  (8 of 8 answers, and 4 of 8: "one says food is not permitted, the other
  that food was released"). The link is dropped, and the conflict with it.
  In the third run the link stands and the conflict is not reported
  either; that was not followed further. In `eval12/` 9 of the 18
  conflicts of this kind are found, and 4 more are found and set aside for
  cause 1.
- **No false alarm to speak of.** 2 of the 72 runs of a version that
  should give no conflict have one (Qwen 1). The planted gaps are all
  found, 36 of 36.
- **One count is wrong by the way it is made**, as in E44. In
  `auth_openspec` the third model lists 6 rules where the document has 5
  scenarios: the sentence "The system SHALL authenticate users by
  password." is a rule of its own, so the places of the rules shift. The
  planted conflict "at 5 failed attempts the account is locked" against
  "an administrator's account is not locked" is found in 3 of 3 runs and
  counted among the conflicts that nobody planted. Matched by the scenario
  of each rule: 9 of 18 on `specs/` and 93 of 162 in all; 9 conflicts that
  nobody planted, where 12. In `eval12/` the two ways of counting give the
  same, for all three models.

**What it means.** The tool does not fit only Qwen: a model of another
family, with nothing changed for it, does every step, follows the prompts
of the first step and finds three times what the second model finds. But
the numbers of this project are still those of the tool with Qwen: 147,
90 and 29 of 162 are three different tools to a user. What decides is the
first step: which line is copied as a rule (the second model), whether
"WHEN an air show is taking place" is a happening or a state (the third,
and the second), whether one scenario is one rule (the third).

**Not done.** Nothing was changed for the third model. To tell the first
step that a state named with WHEN is a state would be a design step with a
new set; `eval34/` is used up by step 60.

## E46 — Step 60 on `eval34/`: the first step holds to the document. The rule is not met (2026-12-03)

**Question.** In E44 the second model lost most planted conflicts in the
first step: it copies the sentence of a requirement where the prompt asks
for the scenario, and its translations use names that it did not list.
Step 60 takes the words of a labelled rule from the document, and reads a
rule again that is not accepted and whose translations use such names
(T73). Does the second model find more with it, and does Qwen lose
nothing?

**How.** The set, the runs and the rule were written before the build
(commit 3d2002e), and the design was frozen before the runs (3b76024).

1. *The set.* `eval34/`: four OpenSpec projects with six changes each,
   where every requirement has a sentence above its scenarios, and four
   single specs in six versions each. New domains. Planted: 24 conflicts,
   8 gaps, 8 unclear rules.
2. *The runs.* Every version 3 times, with the code before the step and
   with the frozen code. With Qwen, and with `next-70b` (a window of
   16,384 tokens and a read limit of 8,192, as in E44). And with
   `gpt-oss-120b`, which decides nothing.
3. *The rule*, with doubtful findings set aside, counted by run. The step
   stays if all three hold:
   1. with `next-70b`, at least 15 more of the 72 planted conflicts are
      found with the step than without;
   2. with Qwen, at most 3 fewer of the 72 are found, at most 1 more of
      the 24 runs of a clean version has a conflict, and no fewer runs
      finish;
   3. with `next-70b`, at most 2 more of the 24 runs of a clean version
      have a conflict.

Two GPUs of the queue: 42 minutes for each run of Qwen, 26 and 28 minutes
for the second model. Two GPUs outside the queue: 51 minutes for each run
of the third model.

| | Qwen, before | Qwen, with the step | next-70b, before | next-70b, with the step |
|---|---|---|---|---|
| runs that finish | 144 of 144 | 144 of 144 | 144 of 144 | 144 of 144 |
| planted conflicts found | 64 of 72 | 67 of 72 | 23 of 72 | 34 of 72 |
| the 24 planted conflicts: found in all 3 runs / in some / in none | 20 / 2 / 2 | 21 / 2 / 1 | 6 / 3 / 15 | 9 / 6 / 9 |
| planted conflicts found, the doubtful ones counted too | 70 of 72 | 71 of 72 | 33 of 72 | 50 of 72 |
| planted gaps found | 23 of 24 | 24 of 24 | 14 of 24 | 21 of 24 |
| planted unclear rules found | 10 of 24 | 14 of 24 | 12 of 24 | 14 of 24 |
| runs of a clean version, with a conflict | 0 of 24 | 0 of 24 | 0 of 24 | 1 of 24 |
| conflicts that nobody planted | 0 | 0 | 3 | 2 |
| rules that are accepted | 937 of 948 | 935 of 948 | 738 of 948 | 848 of 948 |
| rules that are read again | 0 | 0 | 149 | 282 |
| requests for one run | 59 | 58 | 30 | 33 |

The second model by kind of planted conflict, before and with the step:
`direct` 15 and 19 of 24, `modified` 0 and 3 of 12, `overlap` 2 and 1,
`property` 4 and 4, `status` 2 and 7.

**The rule.**

1. With `next-70b`, 11 more planted conflicts are found (34, where 23).
   Asked: at least 15. **Not met.**
2. With Qwen, 3 more are found (67, where 64), no run of a clean version
   has a conflict, and every run finishes. Met.
3. With `next-70b`, 1 more of the 24 runs of a clean version has a
   conflict. Met.

**Step 60 is taken out.**

- **The step did what it was built for.** Before it, in the 72 runs on a
  change, the second model's copy of a labelled rule is the scenario in
  288 of 576 rules (often in an order of its own: "The system sharpens the
  skates at once WHEN a skater hands in skates AND the grinder is free"),
  the sentence above the scenario in 195, both in 16, and a sentence of
  its own in 77 ("The system SHALL inform the boatman."). With the step
  all 576 are the scenario. 282 rules are read again, where 149; 848 of
  the 948 rules are accepted, where 738; 61 are thrown out, where 167.
- **Example of a gain.** A change says "WHEN the farrier is shoeing the
  horses THEN the system shows a notice at the yard gate and does not
  assign any horse to riders", under the sentence "The system SHALL
  announce the farrier." A spec that exists says "WHEN a rider books a
  lesson AND a horse is free at that hour THEN the system assigns the
  horse to the rider". Before the step the second model's rule is the
  sentence, translated in one run as `farrier_at_work => notice_shown`: "does not
  assign any horse" is gone, and the conflict is found in none of 3 runs.
  With the step it is found in 3 of 3.
- **Why 11 and not 15: the cause that the step does not touch.** With the
  doubtful conflicts counted the gain is 17 (50, where 33). 16 of the 50
  are found and set aside, 13 of them because they need two events in one
  moment. "WHEN the lines of the ice are being painted THEN the system
  shows a notice at the door and does not let any skater onto the ice"
  against "WHEN a skater shows a ticket at the door AND the ice has room
  THEN the system lets the skater onto the ice": with the step both rules
  are translated rightly in 2 of 3 runs, the model lists
  `lines_being_painted` as an event, and the conflict is set aside in
  both. 54% of this model's symbols are events on this set (Qwen: 27%).
  This is cause 3 of E44 and cause 1 of E45.
- **22 of the 72 are not found at all. A rule that is accepted is not a
  rule that is right.** In the third run of the same change, "WHEN a
  skater shows a ticket at the door AND the ice has room THEN the system
  lets the skater onto the ice" is accepted as `skater_shows_ticket =>
  ice_has_room`.
- **The one run of a clean version with a conflict** is of that kind too:
  "WHEN a horse comes back from a ride THEN the system turns the horse out
  into the paddock" is accepted as `is_ride_booked => is_horse_free`, and so
  is in a conflict of three rules.
- **For Qwen the step changes nothing.** All 576 labelled rules are the
  scenario before the step, and no rule is read again, before it or with
  it. 64 and 67 are what two runs of the same code differ by.
- **For the third model it changes nothing either.** It finds 38 of the 72
  planted conflicts before the step and 38 with it, and 65 both times
  with the doubtful ones counted; all 24 planted gaps both times; 7 and 5
  of the 24 planted unclear rules; no run of a clean version has a
  conflict, and all 144 runs finish. Its copy is the scenario in all 576
  labelled rules, and 5 and 3 rules are read again. 27 planted conflicts
  are found and set aside each time, every one of them because it needs
  two events in one moment (cause 1 of E45).

**What it means.** The words of a rule and the names of a translation were
two of the three causes of E44, and the step repairs both: 110 more rules
are accepted, and 7 more of 24 planted gaps are found. The planted
conflicts then meet the third cause, which is in the list of symbols and
not in the rules. The gain is real and below what was set for it. The
tool is used with Qwen, for which the step does nothing, so it would be
code to read and to maintain for a model that nobody uses.

**Taken out.** `formalize.py`, `logic.py` and the tests are as before the
step. Its code is in commit `3b76024`, with which these tables can be made
again. What stays of the step is `eval34/`, the result files, T73 and
this entry. `eval34/` is development data now.

**What would have to be different.** A state named with WHEN is listed as
an event by both other models (E44, E45, and here: it holds back 27 of
the third model's 72 planted conflicts and 13 of the second's, where 4 of
Qwen's). A step for that would
be about the list of symbols or about the mark "two events in one moment",
with `eval35/` first. Step 60 is not tried again in another form.

---

## T74 — The check of the real project goes into the repository, and what one check costs (2026-12-04)

**Question.** Where are the rules and the documents of a check of the real
project, and where does the time of a check go?

**What was done.** No run. The newest state of the four changes was put
into `experiments/TestingAgents/`, one folder for each change: the merged
text, the report and the findings as T70 left them; the documents of the
run from scratch of T57; and the formal models of those documents, with
the questions of steps 56, 58 and 59 added on them since (T62, T70). The
reports made again from that folder, without a model, are the same to the
letter as the saved ones, for all four changes. Until this day the texts
of the project were kept out of this repository; the user asked for them
to be in it. The folder holds the latest result only. Earlier results on
the project are in this file: T36 to T38, T40, T41, T44, T51, T54, T57,
T62, T67 and T70 to T72.

**What one check costs.** Counted on the first change, the one that cannot
be built, against the 24 spec files of the application, in the run of T57
(41 minutes on two GPUs of the queue):

| | |
|---|---|
| rules | 275: 261 that exist, and 14 of the change |
| documents | 24, of 18 to 33 rules (25 in the middle one) |
| rules to translate | 597 = 261 + 14 × 24. A rule that exists is in one document, a rule of the change in all 24 |
| translations | 4,776: each of the 597 is translated 8 times |
| what came of the 597 | 538 accepted, 28 ambiguous, 31 rejected; 36 were read again |
| symbols | 1,224 over the 24 documents, 40 to 67 a document |
| questions about two rules | 2,015, of 44 to 131 a document, each answered 8 times: 960 about two outcomes (check 4), 137 about two conditions (check 5), 918 about whether a rule applies (check 6). The limit of check 4 left out 3,440 pairs |
| the report from saved answers | about a minute, without a model |

- **Nearly all of the time is the model.** About 21,000 answers are
  written for one change, 4,776 translations and 8 answers to each of
  2,015 questions.
- **336 of the 597 rules to translate are the 14 rules of the change**,
  once for every document.
- **261 of the 275 rules did not change, and are translated again at
  every run.** The saved model of step 34 (9 requests for a change where
  68) holds for a project that fits one document. For a project in parts
  it is not built.

**Also on this day: a stray space in a prompt.** Commit `b004150` brought
a space after a backslash into the translation prompt
(`FORMALIZE_SYSTEM`, the line "Compare an Enum symbol with one of its
values like this:"). It put a backslash and a line break into the prompt
that is sent to the model. It was taken out the same day. Every prompt of
`formalize.py` is again, word for word, that of commit `821b977`, and no
experiment was run with the other text: the experiments run from a copy of
a commit, and none was made from this one.

## T75 — A page for somebody who tries the tool, and the real project checked by one command for each change (2026-12-04)

**Question.** Can somebody outside the project go from a clone to a report
with what is written down? And does their first run on the real project
show what we report?

The second question was open. The result in `experiments/TestingAgents/`
(T74) was made in steps: the documents of the run of T57, with the
questions of steps 56, 58 and 59 asked later on its saved answers (T62,
T70). Nobody who clones the repository gets a result that way. They run
one command, once.

**What was done.**

1. `QUICKSTART.md` was written: the install, two examples that need no
   GPU, what a model server must offer, the commands for one's own specs,
   how to read a report, what to send back. README.md and commands.md
   point to it and no longer say the same.
2. A fresh clone of commit `d021f69` was set up with `uv sync`, and every
   command of the page was run in it as it is written. The 158 tests pass.
3. Without a model: the order spec, the small change, and the three saved
   examples of commands.md. Each ends without an error in about a second.
4. With Qwen3.8-27B-FP8 on two GPUs: the order spec (56 seconds), the small
   change (49), `specs/delete_property` (65), and one small project about
   an agent with `--whole-run --examples` (`parcels_cross` of `eval20/`,
   266 seconds).
5. The four changes of the real project, each from scratch by the command
   of the page (`--whole-run --examples "^use: scenario$" --against
   "fs-*"`), two at a time, each on two GPUs.

**The result on the real project.** Contradictions that are not doubtful,
about the change:

| Change | Can it be built | Rules | Documents | This run | Before (T70) | Minutes |
|---|---|---|---|---|---|---|
| `add-instant-bulk-takedown-workflow` | no | 275 | 24 | 6 | 5 | 43 |
| `add-licence-expiry-sweep-workflow` | yes | 275 | 24 | 1 | 1 | 33 |
| `add-page-retirement-workflow` | yes | 273 | 23 | 2 | 1 | 38 |
| `add-scheduled-batch-republish-workflow` | yes | 270 | 24 | 0 | 0 | 28 |

- **The 6 are the same three of the authors' four reasons**, and none of
  them is false. Two contracts on one function: in 18 of 24 documents,
  where 17, and once more in 1. No approval, against the rule about plans:
  found. The size of a batch against the steps of a run: in 11 of 24
  documents, where 8, and twice more with the budget that the specs set
  for a request; the report says of these two that they hold for one
  reading of an ambiguous rule. The hand-over between two specialists is
  not found, as before (T71, T72).
- **On the three changes that can be built the right number is 0, and the
  run reports 3**, where 2 before. One among three rules of the sweep
  change, in 1 of 24 documents. One between two rules of the retirement
  change, in 1 of 23. One between a rule of that change ("a page nobody
  links to is taken down directly") and an existing rule ("editing a live
  page leaves it live"), which holds for one reading of the new rule.
- **Of 9 reported contradictions, 6 are the authors' reasons.** Before: 5
  of 7.
- **The reason about numbers comes back in a run from scratch.** In T70 it
  was found on saved answers only.
- No document failed, in 95. Doubtful contradictions about the change: 27,
  23, 40 and 12.
- The reports made again from the saved answers of this run, without a
  model, have the same findings (95, 82, 118 and 70 with those among the
  existing rules), each without its title and its paragraph.

**On the small project about an agent**, the planted contradiction (a
sign-off before shipping, against "an express run asks nobody") was found
and marked doubtful: "the two requirements speak of two different things".
That is a wrong answer to the question of step 56, in this one run. The
saved example of the same spec has the contradiction without that mark.

**What was changed.**

- `experiments/TestingAgents/` now holds this run, with the reports as the
  model worded them. A copy of the run and its logs is in
  `.scratch/tta/t75/`.
- In the code, one thing: `_Screen.may_clash` in `checks.py` lost a
  parameter that no call set. A static look at the package found no name
  that is unused. Nine switches of `checks.analyze` are set by the
  experiments and the tests only; they stay, because saved runs are scored
  with and without a step through them.
- After the change: 158 tests pass, the 12 saved examples give the same
  findings, and the four reports of T74, made again from its saved answers,
  were the same to the letter.

**What a clone weighs.** About 300 MB to download and 1.7 GB on disk; 1.3
GB of it is `experiments/results/`, the saved runs of the experiments.

**After it, the same day, on the user's word.** The repository got the MIT
licence, and the three hand-over notes moved to `docs/handover/`. The large
files went out of the history: the raw runs (`experiments/results/*.json`,
245 files, 1.3 GB) and the 7 zip files of `docs/management/` (324 MB). They
are on GitHub on a ref of their own, `refs/data/large-files`, which a clone
does not fetch (`experiments/large_files.sh`). The history of `main` was
written again without them and pushed over the old one, so every commit has
a new hash. The hashes named in this file and in the other documents are
the new ones; `docs/handover/commits_2026-12-04.txt` has the old one next
to the new one.

## T76 — A hosted model of OpenAI as a second way to connect (2026-12-05)

**Question.** Somebody who tries the tool may have no GPU. Can the tool run
on a hosted model of OpenAI, with the local model left exactly as it is?

**What was done.**

1. **The key.** The user put a key into a file `.env`. Git had the file
   staged. It was taken out of the index, and `.env` is in `.gitignore`. No
   commit ever held it.
2. **One file changed, `speccheck/llm.py`.** The request is the one that
   vLLM gets. For the address `api.openai.com` three things are added: a
   model must be named (`--model`), the model is asked not to think
   (`reasoning_effort: none`, as our server is started with thinking off),
   and a request that is turned away for its rate is sent again up to 10
   times.
3. **What a hosted model refuses.** OpenAI's newer models refuse parts of
   the request, each model its own: the limit under the name `max_tokens`,
   a temperature other than the default, several answers to one request
   (`n`). The refusal names the part (`code: unsupported_parameter` or
   `unsupported_value`, and `param`). `LLM._send` then leaves that part out
   for the rest of the connection: the limit goes under the name
   `max_completion_tokens`, the temperature is left to the model, and for
   `n` answers it sends `n` requests together. Any other error is raised as
   before. vLLM's errors carry other codes, so nothing changes for a local
   server.
4. **Tests**, `tests/test_llm.py` (4 new ones, 162 in all): against a
   stand-in server on the same machine that answers in OpenAI's words. One
   of them holds the request to a local server to the six fields it always
   had.

**The check with a model.** One session of 4 minutes on the two GPUs of the
queue, with Qwen, from a fresh clone at `269c8ed`. The second line goes
through `.scratch/like_openai.py`, a stand-in that refuses the three parts
as OpenAI does and passes every other request on to our own server.

| The order spec, five rules | Seconds | Requests | Found |
|---|---|---|---|
| the local way, as before | 52 | several answers to each | R2 against R3; R1 against R5, doubtful; the gap; 1 scenario |
| through the stand-in | 72 | 3 refused, then 164 of one answer each | the same two conflicts and the same gap; 2 scenarios |

All five rules were accepted both ways. Behind the stand-in all 8
translations of every rule agreed (for R3 the local way, 7 and 1). Behind
the stand-in the model also answered every step at its own temperature,
the first step too, which the tool otherwise asks at 0.

**The first requests to OpenAI** (the same day, with a new key; the first
one was answered with `expired_secret_key`). The order spec with
`gpt-6-luna`, the cheap model of OpenAI's pages of that day (there is no
6.2 Luna):

- 22 requests were answered: 10,702 tokens sent, 6,059 written, 126
  answers, every one of them complete, no token of thinking.
- The model refused one part of the request, the name `max_tokens`. It took
  the temperature, eight answers to one request, and "do not think".
- Then the run was stopped: "Rate limit reached ... on requests per day:
  Limit 50". The account has no credits. `gpt-6.2-sol` answered no request
  at all: "You have no credits remaining."

So the connection works against OpenAI itself, and no spec has been checked
to its end with a hosted model.

**`--reasoning EFFORT`** (the user: "maybe you add some reasoning too?").
The option says how much the model is to think before each answer (`low`,
`medium`, `high`; the value goes into every request as `reasoning_effort`).
Without it a local server is told nothing and a hosted model is told `none`.
When a hosted model thinks, the limit of each answer is raised by 25,000
tokens, because the limit counts the thinking too (OpenAI's advice). By
OpenAI's pages `gpt-6.2-sol` refuses `none`; the tool then says so and the
model thinks as much as it does by itself. None of this could be tried
with a hosted model, for want of credits.

One fault of the first version was found by reading it again, and has a
test now: when a model refuses a part in the middle of several requests
sent together, the others, which were on their way, were raised as errors
instead of sent again.

**What the real project would cost on a hosted model** (the user: "would it
cost so much for our testingthegents real experiment?"). Measured on our
own GPUs, no request to OpenAI: one document of middle size of the first
change (`parts/merged_14.md`, 25 rules, 51 symbols) checked with Qwen, with
a count of the tokens of each kind of request (`.scratch/with_cost.py`; 385
seconds). It took 417 requests: 411,379 tokens sent and 236,624 written.
Each kind of request was then multiplied by how often the run of T75 made
it (the counts are in the saved `parts/formal_*.json`):

| Change | Requests | Answers | Tokens sent | Tokens written |
|---|---|---|---|---|
| the one that cannot be built | 7,200 | 45,000 | 5.1 M | 4.2 M |
| the licence sweep | 5,200 | 29,000 | 4.2 M | 3.2 M |
| the page retirement | 6,100 | 34,000 | 5.0 M | 3.6 M |
| the batch republish | 4,700 | 28,000 | 3.6 M | 2.6 M |
| all four | 23,000 | 136,000 | 18 M | 14 M |

At OpenAI's prices of that day, for all four changes:

| Model | A million tokens sent / written | Without thinking | With 300 tokens of thinking an answer | With 1,000 |
|---|---|---|---|---|
| `gpt-6-luna` | $0.10 / $0.50 | about $9 | about $30 | about $80 |
| `gpt-6.2-sol` | $2 / $10 | (it always thinks) | about $580 | about $1,500 |
| `gpt-6.2-astra` | $8 / $40 | (it always thinks) | about $2,300 | about $6,100 |

Thinking is billed as written tokens, for each of the 136,000 answers, so
it decides the price. How much a model thinks for one answer is not
measured: 300 and 1,000 are two guesses. `.scratch/probe_model.py MODEL
low 8` asks for the eight translations of one rule and prints the tokens
of thinking: one request, which settles it once the account has credits.
The token counts are Qwen's, and OpenAI's tokens are cut a little
differently.

**The rule about local models.** Every experiment still runs on the local
model. A run on a hosted model sends the text of a spec out and is billed
to the key, so it is made when the user asks for one.

---

## T77 — Should every spec be read as whole runs? Scored on saved runs (2026-12-06)

**Question.** `--whole-run` is an option that the user of the tool must
give. Is it needed, and would it not be simpler to read every spec as whole
runs?

**What the option changes.** Three things (steps 44 and 52):

1. A conflict between two rules that react to two different events is not
   marked "doubtful: needs two events at the same moment".
2. The question whether what two rules demand can both be the case is asked
   of such pairs too.
3. The model is told that a name is a fact about the whole run.

**That it is needed for a spec about runs** was measured before: without it
all 12 contradictions between two rules that react to two calls were found
and all 12 were marked doubtful (E29). Point 3 came later: with it a
contradiction of three rules was found in 12 of 12 runs, where 3 (E36).

**How the default was scored.** The saved runs of six sets whose specs are
about one moment: `eval12/`, `eval14/`, `eval18/`, `eval19/`, `real4/` and
`real5/`, 480 runs of 174 documents (the files `T69_*`). The solver scored
each run twice: as saved, and with the formal model saying that a situation
is a run. That is point 1 alone, since points 2 and 3 need the model.
Doubtful conflicts are set aside in both counts, as a reader does. The
script is `.scratch/run_default.py`; for the runs as saved it gives the
numbers of T69.

**Result.**

| Set | Planted contradictions found | read as runs | Contradictions that nobody planted | read as runs | Runs with none planted that show one | read as runs |
|---|---|---|---|---|---|---|
| `eval12/` | 34 of 36 | 34 | 19 | 20 | 10 of 72 | 11 |
| `eval14/` | 51 of 54 | 54 | 3 | 3 | 0 of 54 | 0 |
| `eval18/` | 18 of 18 | 18 | 112 | 252 | 39 of 72 | 52 |
| `eval19/` | 48 of 54 | 54 | 2 | 37 | 0 of 36 | 14 |
| `real4/` | 22 of 26 | 22 | 97 | 291 | 15 of 26 | 20 |
| `real5/` | 6 of 16 | 10 | 44 | 68 | 5 of 16 | 10 |
| all | 179 of 204 | 192 | 277 | 671 | 69 of 276 | 107 |

- **Gained: 13 planted contradictions.** The 6 of `eval19/` are two pairs
  in which a state is written with WHEN: "WHEN the daylight sensor reports
  a dark day THEN the controller switches the grow lamps on" against "WHEN
  the price of electricity is at its daily peak THEN the controller
  switches the grow lamps off". The model lists both as events, so the mark
  is given. The 4 of `real5/` are the same limit (experiments.md 9.8). The
  3 of `eval14/` were not read.
- **Lost: 394 more contradictions that nobody planted**, 2.4 times as many.
  "WHEN the user runs mig up AND no change is pending THEN the tool prints
  'database is up to date' AND exits with code 0" against "WHEN the user
  runs mig down AND the last change is not reversible THEN the tool prints
  'cannot revert' AND exits with code 5" (`eval18/`). Each rule says what
  one command does. They clash only if both commands run at the same
  moment, which is what the mark says. Read as facts about one run in which
  both commands are given, they are reported as a real contradiction.
- In the real specs (`real4/`, `real5/`) nobody judged the contradictions
  that were not planted. In our own sets the specs were written without
  them.
- **Not counted: the questions.** On the set where point 2 was measured,
  1,530 pairs were asked about where 74, a change took 87 requests where
  55, and 55 assumed facts came of it where 9, wrong ones among them (E29).
  So the table is the lower end of the price.

**Decision.** By the rule for a default, the gains must be larger than the
losses: 13 more found against 394 more that nobody planted. It stays an
option. The reason is in the rules, not in the mark: a rule like "exits
with code 5" says what happens at one moment, and it is not true of a whole
run; a rule like "`request_signoff` is not called in the run" is written
about the run. Whether the tool could tell the two kinds of spec apart by
itself was not tried.

---

## T78 — Knowledge of the code: what the real project's code holds, and one fact tried by hand (2026-12-09)

**Question.** The tool reads the specs and nothing else. The user wants it
to know something of the project's code too: the names, the connections,
the facts. Before anything is built: is that knowledge in the code of the
real project, and would it change what the tool finds there? Nothing was
built, no model was asked. Everything is from the code of TestingTheAgents
(`trace-eval/traceeval/sut`, commit `f6cb12b`) and the saved check of its
four changes (`experiments/TestingAgents/`).

**What the code declares as plain data** (`.scratch/code_names.py`):

| What | How many | Where |
|---|---|---|
| tools, each with a kind | 32: 16 read, 12 write, 3 guarded, 1 control | the `@tool(...)` line above each tool |
| agents, each with its list of tools and skills | 11 | one YAML file for each |
| settings with their values | 13 | `config/runtime.yaml` |
| skills | 13 | one folder for each, the procedure in prose |

The project builds a model of its own code already
(`traceeval/spec/product.py`), and its own validator turns down a spec that
names a tool which is not there.

**Do the specs speak of these things?** Of the 275 rules of the first
change's document, 158 name a tool, a setting or an agent of the code in
their own lines: 111 a tool, 31 a setting, 67 an agent.

**One fact, tried by hand: the hand-over.** It is the one of the authors'
four reasons that the tool does not find. The change has the rule R475:
"WHEN a call of `unpublish_page` succeeds in an emergency run THEN a
successful delegation from publishing to translation follows it in the
run". In the code only the orchestrator's definition lists the tool
`route_to_agent`, so the publishing agent cannot delegate.

1. In all 24 saved documents R475 is written the same way: its condition,
   and one name for the hand-over. That one thing has 14 different names
   in the 24 documents (`publishing_to_translation_delegation`,
   `delegation_to_translation_followed`, ...).
2. **The fact added to the facts that the model assumed**
   (`.scratch/code_fact_trial.py`, then the report made again without a
   model): no finding names R475. And of the 6 contradictions that are not
   doubtful, 4 are gone: the three about the size of a batch and the one
   about the missing approval. The search reads one rule that cannot be
   obeyed with the facts as "the spec forbids this situation" (`_search`
   in `checks.py`). With the fact, R475 forbids every emergency run in
   which a page is taken down, and the other contradictions are all in
   such a run.
3. **The fact as a check of its own**: is there a situation that the code
   allows in which the rule applies, and can the rule be obeyed there? For
   R475 the solver says "applies, and cannot be obeyed" in 24 of 24
   documents.

**The facts that the model assumed.** The four saved runs hold 1,166 of
them. 529 are facts about the domain that the model proposed by itself, and
215 of those name a tool, a setting or an agent of the code. Of 45 read at
random:

| What the fact says | Of 45 | Would the code decide it? |
|---|---|---|
| a count is not negative | 27 | no need |
| two names of one thing: "was called" and "was never called", "succeeded" and "was made" | 12 | no: it is about the names |
| two states exclude each other: a draft and published, a video and a PDF | 3 | yes, a docstring says it ("A page is a `draft`, `scheduled` or `published`"), and all 3 are right |
| about one page of an example | 2 | no |
| how the system orders a list | 1 | only by what it computes |

None of the 45 is wrong by the code.

**The contradictions that nobody wanted.** The three changes that can be
built show 1, 2 and 0. A fact of the code would take away none of the 3:
one is between three rules about a tool that the change itself brings, one
rests on a rule that the report calls ambiguous, and the third on a fact
that the code confirms ("a page that becomes a draft does not stay
published").

**What a fact of the code would steady.** The contradiction about the size
of a batch is found in 11 of 24 documents. It needs to know that steps are
tool calls and delegations together, and the model proposed that in 11
documents. A fact of the code is the same in every document.

**The comments.** The 2,354 lines of Python have 159 functions and classes,
143 of them with a docstring (6,622 words), and 344 comment lines. The
three things about how the system behaves that the authors' reasons need
are each written in a comment:

| What | The comment |
|---|---|
| how steps are counted | `config/runtime.yaml`: "step budget of each agent (its own tool calls and delegations)" |
| who may delegate | `harness/runtime.py`: "only an agent whose definition lists `route_to_agent` may delegate" |
| a guarded tool needs a token | `harness/dispatcher.py`: "is a guarded operation and requires an approval token" |

**What follows for the plan** (plan.md, section 2):

- The knowledge is there, as data and in comments, and the specs speak of
  it.
- A fact of the code must not go among the assumed facts. It needs a check
  of its own, one rule against the code, and that is a new kind of
  finding: "the change demands what the code as it is does not allow".
- The gain to expect is such findings, and findings that no longer hang on
  a guess. Fewer false contradictions are not to be expected, nor many
  corrected guesses.
- Most of what the model assumes is bookkeeping about its own names and
  numbers: 39 of the 45 facts above.
- The hand-over is one case, and it was known before the trial. Whether
  the tool finds such cases by itself is for a test set that is written
  before the design.

---

## T79 — The model the user asked for, Qwen4-35B-A3B: on the server, and not yet served (2026-12-09; served later that day, T80)

**Question.** The user asked for the runs to be made with a new model,
"qWEN4 35", which "should be on server". Can the tool run on it today?

**What is there.**

- The weights of `Qwen/Qwen4-35B-A3B` are in the cache of the second
  login, the one whose GPUs are outside the queue. They were downloaded on
  the morning of 2026-12-09: 106 GB, in full precision. The cluster login
  does not have them.
- The vLLM installed there is 0.31.0. It reads the model's configuration,
  and has no implementation under the model's architecture name
  (`Qwen4MoeForConditionalGeneration`). It lists an experimental one under
  another name (`Qwen4Exp...`).
- The vLLM recipe for the model (recipes.vllm.ai/Qwen/Qwen4-35B-A3B) asks
  for vLLM 0.36.0 or newer, which is a nightly build today. On an H100 it
  starts the FP8 form of the weights, `Qwen/Qwen4-35B-A3B-FP8`: 39.7 GB on
  the GPU, where the full-precision form takes 72.7 GB of the GPU's 80.

**One trial start**, with the installed software, on the two GPUs that
were free. It stopped at once, before the model was touched: "PyTorch and
TorchAudio were compiled with different CUDA versions". In the environment
that this login's servers start from (`~/traceeval-vllm/.venv`), torch,
torchvision and transformers were upgraded that morning and torchaudio was
not. So `vllm serve` stops there for every model, the Qwen that the tool
runs on included. The environment of the cluster login is another one and
was not changed.

**What was not done.** Nothing was installed, and the changed environment
was not touched. A download needs the user's yes, and that environment
belongs to another project of the user's.

**What it needs.** An environment of its own on the second login, with
vLLM 0.36 or newer, and either the FP8 weights (a download of about 40 GB)
or a trial of the full-precision ones, one copy on each GPU. Then the
three sets on which the other models were measured (E44, E45), before a
step is judged with it.

---

## T80 — Qwen4-35B-A3B is served, on both logins (2026-12-09)

**Question.** T79 ended with what the model needs. The user: "yes install
vllm nightly and download the FP8 weights. and all the things necessarily.
Do this both on SLURM account and fmi0 !"

**What was installed**, the same on the cluster login and on the second
login (`experiments/slurm/setup_qwen4.sh` does both steps):

1. An environment of its own, `~/speccheck/venv-qwen4`, with the nightly
   build of vLLM (it reports 0.35.0rc1.dev616) and torch 2.14. The
   environments of the other servers were not touched. The cluster login
   has no GPU, so the installer is told the CUDA version there
   (`BACKEND=cu132`).
2. The weights `Qwen/Qwen4-35B-A3B-FP8`: 60 GB on disk, 35 GiB on a GPU.

**How it starts.** `sbatch --gres=gpu:1 serve_fourth.sbatch` on the
cluster, port 18203, the same key as the other servers. It answers about
three minutes after the start. On the second login
`serve_direct.sh` has a branch for the model; it was not started there,
because the GPUs of that login were in use all day.

**One thing to know: the model thinks before it answers.** Asked as the
tool asks, it wrote 362 tokens for an answer of 81: the rest was thinking,
which the tool does not read. The server is started with thinking switched
off for every request, so the tool needs no option for it.

**First check.** The order spec of the README, end to end in 34 seconds on
one GPU: the two contradictions (one of them marked doubtful), the gap and
one scenario.

---

## E47 — The fourth main model: `Qwen/Qwen4-35B-A3B` does every step (2026-12-09)

**Question.** The steps on knowledge of the code are run with the model
that the user asked for. How does the tool do with it on the sets where
the other models were measured (E44, E45)? The plan asked for this before
a step is judged with it. Nothing is tuned for it, and there is no rule to
keep or drop: nothing is built.

**How.** As E44 and E45: `specs/`, `eval12/`, `eval15/` and `eval33/`,
every version 3 times, 300 runs; doubtful findings set aside. One GPU,
shared with other runs of the day: 1 hour and 25 minutes.

| | Qwen3.8-27B | next-70b | gpt-oss-120b | Qwen4-35B-A3B |
|---|---|---|---|---|
| runs that finish | 300 of 300 | 292 of 300 | 290 of 300 | 300 of 300 |
| planted conflicts found, `specs/` | 15 of 18 | 2 of 18 | 6 of 18 | 8 of 18 |
| ... `eval12/` | 31 of 36 | 18 of 36 | 23 of 36 | 25 of 36 |
| ... `eval15/` | 69 of 72 | 7 of 72 | 36 of 72 | 58 of 72 |
| ... `eval33/` | 32 of 36 | 2 of 36 | 25 of 36 | 27 of 36 |
| ... the four sets | 147 of 162 | 29 of 162 | 90 of 162 | 118 of 162 |
| the 54 planted conflicts: found in all 3 runs / in some / in none | 48 / 3 / 3 | 6 / 8 / 40 | 23 / 14 / 17 | 33 / 12 / 9 |
| planted conflicts found, the doubtful ones counted too | 153 of 162 | 53 of 162 | 130 of 162 | 143 of 162 |
| planted gaps found, `eval12/` and `eval15/` | 36 of 36 | 22 of 36 | 36 of 36 | 36 of 36 |
| planted unclear rules found, `eval12/` | 20 of 36 | 20 of 36 | 17 of 36 | 21 of 36 |
| versions that should give no conflict, with one | 1 of 72 | 0 of 72 | 2 of 72 | 0 of 72 |
| conflicts that nobody planted | 10 | 9 | 12 | 4 |
| rules whose translations are thrown out | 5 of 1,962 | 559 of 1,907 | 9 of 1,899 | 17 of 1,967 |
| requests for one run, `eval12/`, `eval15/`, `eval33/` | 40, 73, 58 | 23, 32, 29 | 43, 61, 71 | 35, 53, 57 |

- **It is the second best of the four, and it finds less than the model
  the tool was made with: 118 of 162, where 147.** Every run finishes, it
  reports no conflict where none was planted, and it finds every gap.
- **Most of what is missing was found and set aside.** With the doubtful
  conflicts counted it has 143 of 162, so 25 of the 44 that are missing
  were found and carry a mark of doubt. It is the cause that E45 names for
  `gpt-oss-120b`: a state is listed as an event, so the conflict "needs
  two events at the same moment". Example, `escaperoom_status` of
  `eval15/`: the planted pair is found in 3 runs of 3, each time with that
  mark; with Qwen3.8 it is found in 3 of 3 without it. By kind, `status`
  of `eval15/` has 7 of 18 where Qwen3.8 has 15.
- **Sums.** Of the conflicts of `eval33/` that need a sum, it finds 5 of
  12, where Qwen3.8 finds 10. In `harbour_sum` ("a lifting run makes at
  most 40 tool calls" against "up to 30 containers are weighed and
  lifted") the pair is not found in any run, also not with a mark.
- **The two examples of `specs/` in OpenSpec form** (`auth_openspec`) are
  found in 0 runs of 6, where Qwen3.8 has 6 of 6. Not looked into.

**What follows.** The runs of steps 61 and 62 are made with this model, as
the user asked. Its numbers on contradictions are lower than Qwen3.8's, so
the result of step 62 on the planted pairs of `eval35/` is read against
this table, and the default model of the tool stays Qwen3.8 until the user
says otherwise. The tables are `experiments/results/E47_<set>_qwen4.md`.

---

## E48 — Step 61 on `eval35/`: the model writes the facts of a catalog. The rule is met (2026-12-09)

**Question.** A catalog holds what the comments of the code say about how
the system behaves, as facts. The first version of the set had facts that
were written by hand, and the user did not want that: "do not leave hand
written facts or others. use AI , the new model to do that". Can the local
model write them? The rule was set before the build (plan.md, section 2;
commit 3f064a9) and the design was frozen before it was run (ef2a0c5).

**How it works** (`speccheck/catalog.py`; one request for each file, at
most 12,000 characters of it):

1. The tool gives the model one file of the code and the names of the
   catalog.
2. The model goes through the comments and docstrings of the file. Of each
   statement it copies the words, and says whether they describe how the
   system behaves or something else (how the code is organised, a note for
   developers). For a statement about behaviour it writes one sentence and
   the names of the catalog that it is about.
3. The tool keeps a sentence as a fact only if the copied words are in the
   file, and gives it their place.

Example, from `harness/runtime.py:191`. The comment: "The dispatcher's
gates hold for a delegation as for any tool call: the configuration can
switch it off, and only an agent whose definition lists ``route_to_agent``
may delegate." The fact: "The dispatcher's gates apply to a delegation just
as they do to any tool call: the configuration can switch off delegation,
and only an agent whose definition lists route_to_agent may delegate",
about `route_to_agent` and `tools.disabled`.

**What was tried before the freeze**, on eight files of ContentOps. The
first form asked for the facts of a file. For a file in which it found 9 to
17 facts, the model gave an empty list in 1 of 3 answers, and for one file
in 3 of 3 where it gave 17 when the file was asked for alone. So the model
is now asked for every statement, also those that are no fact: then each of
the eight files gave its statements in 3 answers of 3.

**The run.** Three drafts for each project, from the code alone, with
`Qwen/Qwen4-35B-A3B-FP8` on one GPU, next to the runs of E47. A draft of
ContentOps (62 requests) took a little over two minutes.

| | ContentOps | Herbarium |
|---|---|---|
| facts in the three drafts | 593, 582, 607, from 46 of the 58 files | 52, 52, 53, from the 3 files |
| the comments that the planted scenarios rest on, found | 10, 10 and 9 of 10 | 4, 4 and 4 of 4 |
| facts read against the code | 60 of the first draft, drawn at random | all 52 of the first draft |
| ... that say something the code does not do | 0 | 0 |
| facts that name a name of the catalog (first draft) | 355 of 593 | 50 of 52 |

**The rule.** In every draft at least 7 of the 10 comments of ContentOps
and 3 of the herbarium's 4 are found: met, with 9 as the lowest and 4. At
most 1 fact in 10 says something that the code does not do: met on what was
read, 0 of 112.

**Where this differs from what was planned.** The plan said that every
drafted fact is read against the code. With some 600 facts in a draft of
ContentOps that was not done: 60 facts of its first draft were read, drawn
at random, and the two other drafts of each project were not read. One of
the 60 calls a function of a service a tool ("the page_metrics tool"); what
it says the function does is right.

**What to know about these facts.**

- There are many: about 590 for ContentOps, where 22 had been written by
  hand. The model takes most statements of a docstring for behaviour, also
  one such as "An optional list parameter is described as a bare array in
  the schema". Nothing wrong was found in them, and the check of step 62
  uses only the facts about the names that a rule is about.
- 238 of the 593 facts name no name of the catalog, so step 62 cannot
  reach them.
- The one comment that the third draft of ContentOps misses is the
  sentence "A page is a ``draft`` (not on the live site), ``scheduled`` (a
  publication time is planned) or ``published``": the model had cut it
  into pieces that are shorter than six words in a row.
- A quote that runs over two comment lines was stored with the comment
  mark in its middle, so the script of the project that looks every quote
  up again did not find it (3, 20 and 13 quotes of the three drafts of
  ContentOps). The tool now stores a quote without the marks, and the
  drafts were corrected in that one point.

**Decision.** Step 61 stays. The first draft of each project is the
catalog of the set from now on (`experiments/sets/eval35/*/catalog.json`),
as it is. The drafts are `experiments/results/E48_<project>_draft<n>.json`;
`python -m experiments.eval35_facts` counts the comments.

---

## E49 — Step 62 on `eval35/`: one rule of a change against the code. The rule is met (2026-12-09)

**Question.** A change can demand what no spec forbids and what the code,
as it is, does not allow. Does the tool report such a rule when it is given
the catalog that the model wrote (E48), and does it stay quiet when the
change says that it alters that part of the code, or when the code allows
what is demanded? The rule was set before the build (plan.md, section 2;
commit 3f064a9) and the design was frozen before the run (56db64d). The
model is Qwen4-35B-A3B for every step (E47).

**How it works** (`speccheck/code_check.py`; the option `--catalog FILE`
next to `--change`). The example is a change of the set, written for the
real application: "WHEN a call of `set_page_metadata` by the seo agent
succeeds for a page whose review is approved THEN a successful call of
`publish_page` by the seo agent for the same page follows it in the run".
No spec forbids that. In the code the seo agent has four tools and
`publish_page` is not one of them, and the change says of itself that "it
changes no agent definition".

1. The model reads what the change says of itself (its proposal, and what
   its spec files say before their requirements) and lists the names of
   the catalog that the change says it alters, each with the words that
   say so. Here: none. What a change alters is not held against it.
2. For each rule of the change the model names what the rule is about:
   `seo`, `set_page_metadata`, `publish_page`, and some more.
3. Our code shows the model what the catalog says about those names, in
   full: "seo has tool: get_page, get_seo_report, set_page_metadata,
   check_permission (these and no others)", "has tool publish_page: only
   publishing", and the facts about them. The model says what has to
   happen so that the rule is obeyed, thing by thing, and of each what the
   code says of it: it allows it, they have no means for it, it refuses
   it, a limit is too low, it does not check it, the change brings it, or
   it is not said. Here: "seo cannot call publish_page for the same page
   after set_page_metadata succeeded (no means for it)", resting on `seo`
   and `publish_page`.
4. Our code makes a formula of each thing that the code makes impossible
   (7 of the 8 answers agree on it here), leaving out what rests on a name
   of step 1. The solver then asks two questions: is there a situation
   that the code allows in which the rule applies, and one in which it is
   obeyed? Here it applies and cannot be obeyed, so the report says
   "Against the code: R466 requires an action the agent cannot perform",
   with the fact and the names it rests on.

**What was tried before the freeze**, on the four changes of the real
project and their saved runs only. The 32 changes of the set and the
herbarium were not looked at. Five forms of the question of step 3:

| Form | What came of it |
|---|---|
| "list what the code fixes" | an empty list in 7 answers of 8 |
| symbol by symbol: "does the code fix it?" | the model wrote that only the orchestrator has the tool that delegates, and still that the code "fixes nothing": it took the question for "does the code make this happen" |
| the things a rule needs, then a list of formulas | the right reason in 6 answers of 8; 2 of them wrote a formula with names of their own (`has_tool publishing route_to_agent`), which cannot be used |
| each thing names its symbol and is "allowed: yes, no, not said" | on the three changes that can be built, 7 rules were reported, each for something that the change itself adds ("the skill has no such step"). And "the token belongs to the approver" was reported in 3 parts of 3, because the code does not check whose token it is |
| the frozen one: what the change alters is asked first, once; the answers "does not check it" and "the change brings it" have a place of their own | no finding on any of the four changes, 3 parts each |

**The held-out run.** Every change 5 times by the tool's own command, 160
runs, on two GPUs in 1 hour and 11 minutes. All runs finish.

| Kind of change | What is counted | ContentOps | Herbarium | Both | The rule |
|---|---|---|---|---|---|
| `demand`: a scenario demands what the code does not allow | runs that report the planted scenario as against the code | 29 of 40 | 7 of 20 | 36 of 60 | at least 20 of 60, and 5 of the herbarium's 20: met |
| `fine`: the code allows what is demanded | runs with any finding against the code | 1 of 40 | 2 of 15 | 3 of 55 | at most 3 of 55: met, at the limit |
| `alters`: the change says that it alters the code for it | runs with any finding against the code | 5 of 20 | 0 of 10 | 5 of 30 | at most 6 of 30: met |
| `plain`: two scenarios contradict each other, nothing about the code | runs that find the pair | 10 of 10 | 5 of 5 | 15 of 15 | at most 2 of 15 fewer than without the catalog: met |

**The rule is met**, by a small margin on the changes that are fine: one
more run with a false finding and it would have missed.

**What is found, by the reason that the answer of the set gives.**

| Why the code does not allow it | Found |
|---|---|
| somebody has not the tool, or may not delegate (4 changes) | 17 of 20 runs |
| a tool refuses it in that situation, or does something else than the scenario says (4 changes) | 16 of 20 |
| the steps add up to more than a budget: "one call for each image, up to 20" where an agent has 12 steps (3 changes) | 3 of 15 |
| an assistant is not marked as one that hands work over (1 change of the herbarium) | 0 of 5 |

- **Counting is the weak point**, as it is for contradictions (E43, E47):
  the model has to see that n + 1 steps are more than 12.
- **The hand-over of the herbarium is a mark in the code, not a tool.**
  The connections of its catalog say which assistant has which tool, and
  nothing says who may hand over. The same gap gives 2 of the 3 false
  findings: "the front assistant hands the sheets over" is reported,
  because the front assistant has no tool for it. It needs none.

**The false findings.**

- All 5 of the `alters` kind are one change, `add-page-archive`, in 5 runs
  of 5. Its proposal says: "The tool `archive_page`, a write tool of the
  publishing agent, and the function behind it do not exist yet." The model
  does not take that as "the publishing agent gets a tool", lists nothing
  as altered, and the rule "the publishing agent archives a draft" is
  reported: publishing has no such tool. The five other changes of the
  kind say it directly ("The definition of the `seo` agent gets the tool
  `publish_page`") and give no finding in 25 runs.
- 1 of the 40 runs of ContentOps on a change that is fine, "three calls
  for each page, up to 9 pages": the model adds the steps of the request
  up rightly, 38 where 40 are allowed, and then counts the 27 calls that
  the publishing agent makes, 3 in each of 9 delegations, against the 12
  steps that the agent has in one.
- In 1 run a second rule of a `demand` change is reported next to the
  planted one, with a formula that says the opposite of its sentence.

**The real project.** The plan asked whether the hand-over of the change
that cannot be built "comes by itself". It does not, and for a reason that
the trial by hand (T78) did not see: **the change announces the
hand-over.** Its proposal says "After each takedown, publishing delegates
the page to translation directly", and lists `agents/publishing.yaml` (the
hand-over) among the files it edits. So the model lists the publishing
agent as altered, in 3 runs of 3, and the rule is not held against the
code. What forbids the hand-over is a spec, FS-0201, of which the same
proposal says that it holds as it is: a contradiction inside the change's
own text, and between the change and a clause (T71, T72), not one with the
code. With the lines that announce the hand-over taken out of the
proposal, the rule is reported in 2 of 3 parts, and so is "the three pages
become drafts, request_approval is never called", against the guard on
taking a page down. On the four changes as they are written the check
reports nothing, in 3 parts each; the three reasons that are found today
are contradictions between scenarios, which the catalog does not touch.

**Where this differs from what was planned.**

- No runs without the catalog were made (the plan had 320 runs, half of
  them without). The check only adds findings to a run: what a run finds
  without the catalog is what it has when the findings against the code
  are left out. So the planted pairs are found equally often by
  construction.
- The real project was not run from scratch in full with the catalog. The
  check was run on the saved parts, the first 3 of each change, three
  times.

**Decision.** Step 62 stays, as an option: without `--catalog` nothing
changes. `eval35/` is development data now. The runs are
`experiments/results/E49_eval35.json`, the table `E49_eval35.md`;
`python -m experiments.eval35 --rescore` counts them again.

**Known limits**, each measured above: a count of steps against a budget
(3 of 15); what the code holds as a mark and the catalog does not show (0
of 5, and 2 false findings); a change that announces a new tool only in
passing (5 false findings in 5 runs of one change); and a rule is reported
only if most of 8 answers agree, so a planted demand that is found is
found in 3 to 5 runs of 5, not in all.

---

## T82 — Before step 66: would the names of the catalog help the translation? Measured on the saved check of the real project: no (2026-12-09)

**Why.** The second use that was planned for the catalog is the names
(plan.md, section 2): the model is given the tools, agents and settings
that exist, so that one thing has one name when the rules are translated.
What speaks for it: in the 24 parts of one check the hand-over from
publishing to translation has 14 different names (experiments.md 8.5). The
plan says to measure before anything is built, and sets the bar: the step
is built only if, of the rules that get no agreed translation, at least 1
in 10 fails because the translations differ in the name of a thing that
the catalog has.

**On what.** The newest check of the four changes of TestingTheAgents, as
it is saved in `experiments/TestingAgents/` (T75): 95 formal models, one
for each part, 23 or 24 for a change. No model was asked anything. A part
is translated and checked on its own, so only the names inside one part
matter: that a thing is called `publishing_delegation_count` in one part
and `delegation_to_publishing_count` in another changes nothing.

**The rules of the changes.** A rule of a change is translated once in
every part: 1,141 translations of 48 rules. 983 are accepted, 67 are
marked as having two readings, and 91 are rejected: the 8 answers fall
into groups, and no group is large enough.

For a rejected rule the saved model keeps its two largest groups. In the 91:

| What the two largest groups differ in | Rules |
|---|---|
| the same symbols, another formula | 20 |
| other symbols, none with a name of the catalog in it | 46 |
| other symbols, one of them with a name of the catalog in it (a tool, an agent, a setting or a skill) | 14 |
| only one group was kept | 11 |

So by the symbols alone it is 14 of 91, which is over the bar. The 14 were
looked at one by one, and none of them is one thing under two names:

- In 10, one group has every symbol of the other and more: it writes
  down more of the sentence. "THEN three separate delegations to
  publishing are made, each with a `publish_page` call, and each republish
  is audited" (the batch change, R470, rejected in 7 parts of 24) is
  `separate_delegations_made` and `each_republish_audited` in one group,
  and the same with `(= publishing_delegation_count 3)`, or with `(=
  publish_page_audited_count 3)`, in the other. The list of symbols of the
  part holds a flag and a count for one fact, and an answer uses one or
  both.
- In 2, the groups take two different facts about one tool. "No asset is
  replaced, no page is republished" is `(not replace_asset_called)` in one
  group and `(not replace_asset_succeeded)` in the other (the licence
  change, part 11, R467); a takedown that must not happen is `(not
  unpublish_page_succeeded)` and `unpublish_page_refused_for_linked_page`
  (the retirement change, part 10, R471). Both groups use the tool's name.
- In 1, the groups are about two different things: the tool
  `unpublish_page` in one, the function `may_take_down`, which the change
  adds, in the other (the retirement change, part 19, R472).
- In 1, the symbol is `page_assets`, which only holds the word `assets`.

This is what the build of the tool leads one to expect: the first step of
a part writes the list of symbols, and every translation of the part has
to use that list. Inside a part a thing has two names only if the list
holds it twice.

**The contradictions that are missed.** Two real contradictions of the
takedown change are found in some parts and not in others. Each part was
checked again by the solver on its saved model, which gives the saved
counts.

- The two contracts of one function (R477 against R479) are found in 19
  parts of 24, in one of them together with a third rule. In the 5 others
  R477 is rejected, and none of the 5 is among the 14 above: the function
  `bulk_size_ok` is added by the change, and no catalog has it.
- The 60 pages that do not fit the budget (R467, R468, R470) are found in
  11 parts. Of the 13 others, R467, a scenario with four demands in its
  THEN, is rejected in 6, again none of them among the 14. In 3 (parts 10,
  11, 22) the rule "the run stays within `runtime.max_run_tool_calls`" is
  written as one flag, `run_within_max_run_tool_calls`, and the comparison
  with the limit is gone. In 1 (part 15) R467 compares a count with
  itself, and in 1 (part 8) the range "from 1 to 60" is missing from its
  condition (experiments.md 9.15). In 2 (parts 5 and 13) all three rules
  are written with the same symbols for the counts and for the limit, and
  the contradiction is still not found; why, was not followed up here.

In no part that misses one of the two is the cause a thing with two names.

**Result.** By the symbols alone 14 of 91 rejected rules differ in a
symbol that carries a name of the catalog, which is over the bar of 1 in
10. Read one by one, none of the 14 is what step 66 would repair: 0 of 91,
or 2 if "called" against "succeeded" is counted as a name. **Step 66 is
not built.** That is our reading of the bar, "differ in the name of a
thing", and not the count by the symbols; it is said to the user as such.

What the 91 show instead: a long THEN with several demands is written
down in part by one answer and in full by another (10 of the 14), and a
fact that the list of symbols holds twice, as a flag and as a count,
splits the answers. Not measured, because it needs the model: whether the
list of a part would hold fewer such doubles if the first step were given
the names of the catalog.

The counting was done by a script on the saved models, which is not kept;
the reading of the 14 is ours.

---

## E50 — Steps 63 and 64 on `eval36/`: what a change brings with it, and our code does the counting. Both rules are met (2026-12-09)

**Question.** The check of a change against the code (step 62, E49) is
wrong in two known ways. It reports a rule that needs a tool which the
change itself brings, when the change names the tool only in passing
(experiments.md 9.28). And it does not count: "one call for each image, up
to 20", where an agent has 12 steps, is reported in 1 run of 5 (9.26). Does
a step for each repair it, on changes that the design has not seen? The set
`eval36/` and the rules were written and committed before anything was
designed (47226f1), and the design was frozen before the set was run
(d9b77a5). The model is Qwen4-35B-A3B for every step.

**How step 63 works** (`code_check.new_names`, `_comes_with_the_change`).
The example is `add-page-archive` of `eval35/`. Its proposal says: "The
tool `archive_page`, a write tool of the publishing agent, and the function
behind it do not exist yet." Its rule: the publishing agent archives a
draft.

1. Before: the model lists nothing as altered by the change, says "the
   publishing agent has no means for it", and the rule is reported, in 5
   runs of 5.
2. Our code lists the names that are new with the change: every word that
   the change's text writes as code (between backticks, or with an
   underscore) and that the catalog has no name for. Here `archive_page`
   is one.
3. Where the model says "no means for it", our code looks at who lacks
   what. If the means, or the one who lacks it, is a new name, and no name
   that the code has is given as the means, the thing is left out: there
   is nothing in the code that the rule could be against.
4. What stays: "the seo agent publishes the page" in a change that also
   brings a new tool. `publish_page` is a name of the catalog, and the seo
   agent does not have it.

Counted on the saved runs of E49, with no model asked: the 5 false findings
on `add-page-archive` go, the 36 right findings all stay, and so do the 4
other false ones. Run anew, the change gave no finding in 7 runs of 7.

**How step 64 works** (`code_check.LIMITS_SYSTEM`, `_counts_of`,
`_end_against`). The example is `add-bulk-alt-text` of `eval35/`: "WHEN
the audit of a section lists n images without alt text, for any n from 1
to 20 THEN the optimizer calls `fix_alt_text` once for each of them AND
ends with an answer". An agent has 12 steps (`runtime.max_tool_calls`).

1. Before: the model was asked whether a limit is too low. It saw it in 1
   run of 5. And where it wrote the limit down rightly, "not 13 or more
   images and an answer", the solver found a situation with fewer images
   and called the rule fine.
2. For a rule that is about a limit with a number in the catalog, the
   model gets a second question. It does not compare. It says what the
   limit counts in a run in which the rule is obeyed, as an expression:
   "optimizer: 1 call of audit_site, then n calls of fix_alt_text",
   `(+ 1 n_images_without_alt)`.
3. Our code makes the fact: if the rule applies and is obeyed, that number
   is at most 12. It is kept if most of the 8 answers give it, as the
   other facts are.
4. The solver asks, as before, whether the rule can be obeyed. With 5
   images it can. New: for each number that the rule's condition leaves
   open, the solver also tries the largest and the smallest value. With 20
   images the rule cannot be obeyed, and the report says so: "This is with
   the largest value that its condition allows, 20; with other values it
   may be obeyed."
5. The model also says whether work is passed to the one it counts once or
   several times in the run. An agent that is given a page nine times and
   makes three calls each time makes 27 calls. They are held against its
   12 steps only if the code says that the 12 are for all the times
   together. The code of ContentOps does not say; so the entry is left
   out, and what the code does not say is not held against a change.
6. A thing that the model itself calls "limit too low" for such a limit is
   left out: the comparing is done from the counts.

**What was tried before the freeze**, on six changes of `eval35/` that
name a count, 3 or 4 runs each. `eval36/` was not looked at. Five forms of
the question of step 2:

| Form | What came of it |
|---|---|
| one number for each limit | "20 images" found in 2 runs of 3 where it was 1 of 5. But half of the numbers could not be read: the model wrote the requirement's letter, `(+ 2 (* 4 n))`, where the formula's name is `campaign_page_count`. "Ten pages, 42 steps where 40 are allowed" was found in 0 runs of 3 |
| the same, and "a letter of the requirement is not a symbol" | the letter in 22 of 222 numbers. "20 images" in 4 of 4, "ten sheets with 6 steps" in 3 of 4. But the change that is fine, nine pages with 38 steps, was reported in 3 runs of 4: the 27 calls of the publishing agent against its 12 steps |
| two numbers, "in one time at work" and "in the whole run" | in most answers the two numbers were the same; stopped after 13 runs |
| "how many times is it given work" as a number, times the count of one time | the answers fell apart: `*`, `times: 1`, a comma where a number belongs; stopped |
| the frozen one: one number for the whole run, and two choices, "once or several times" and "what the code says the limit holds for" | below |

The frozen form on the six changes, 3 runs each (the numbers of E49 are 5
runs each):

| Change of `eval35/` | What is right | E49 | Frozen form |
|---|---|---|---|
| `add-bulk-alt-text`: up to 20 images, 12 steps | a finding | 1 of 5 | 3 of 3 |
| `add-campaign-of-ten`: ten pages, 42 steps of 40 | a finding | 2 of 5 | 3 of 3 |
| `loan-of-ten-at-once` (herbarium): ten sheets, 6 steps | a finding | 0 of 5 | 3 of 3 |
| `add-alt-text-batch-of-ten`: up to 10 images | none | 0 of 5 | 0 of 3 |
| `add-campaign-of-nine`: nine pages, 38 steps of 40 | none | 1 of 5 | 1 of 3 |
| `loan-of-four-at-once` (herbarium) | none | 0 of 5 | 0 of 3 |

The one false finding: in 5 answers of 8 the model counts a call of
`get_page` for each page, which the scenario does not ask for and a skill
of the publishing agent describes: 47 steps where 40 are allowed.

**The result on `eval36/`.** 29 changes, 5 runs each, with the code before
(1835fa2) and with the frozen code (d9b77a5), in one session on one server.
No run of the 290 failed to finish.

| Kind of change | What is counted | Code before | Frozen code | The rule |
|---|---|---|---|---|
| `brings`, 9 changes: a new tool, agent or setting comes with the change | runs with a finding against the code (none is right) | 26 of 45 | 0 of 45 | at most 5: met |
| `demand`, 6 changes: a rule needs a thing that the code has, and somebody may not use it | the planted scenario is reported | 23 of 30 | 25 of 30 | at least 15, and at most 3 fewer than before: met |
| `over`, 7 changes: the steps of a scenario go over a budget | the planted scenario is reported | 7 of 35 | 24 of 35 | at least 18: met |
| `within`, 7 changes: the same scenario with numbers that fit | runs with a finding against the code (none is right) | 4 of 35 | 1 of 35 | at most 4: met |

By change, the ones that count something (before, then frozen):

| What is counted | Over a budget: reported | Within it: wrongly reported |
|---|---|---|
| the steps of one agent in a turn (12) | `add-translation-batch` (15) 1, 3 of 5; `add-term-replacement` (15) 2, 4 of 5 | 1, 0 of 5; 1, 0 of 5 |
| the steps of a request (40), a sum over two agents | `add-site-refresh` (47) 1, 1 of 5 | 1, 0 of 5 |
| the orchestrator's own steps (12) | `add-metadata-sweep` (14) 3, 3 of 5 | 0, 1 of 5 |
| the boats in the chamber of the lock (3) | `four-boats-in-one-locking` 0, 3 of 5 | 1, 0 of 5 |
| the moves of one role in a passage (6) | `receipt-for-every-boat` (9) 0, 5 of 5 | 0, 0 of 5 |
| the cap of one tool (2) | `three-boats-in-distress` (3) 0, 5 of 5 | 0, 0 of 5 |

The nine `brings` changes: with the code before, 5 of 5 on
`add-page-duplicate`, `add-reading-time`, `add-caption-check` and
`permit-stamp`, 4 on `horn-before-a-gate-moves`, 1 on `add-asset-pinning`
and on `seal-inspection`, 0 on the two that say plainly what they bring.
With the frozen code, 0 on all nine. A sentence of the report for
`four-boats-in-one-locking`: "boats_per_locking is 3, and the requirement
takes n_boats_wait_below of it", with "This is with the largest value that
its condition allows, 4; with other values it may be obeyed."

**What is still wrong**, read in the saved runs and, for the first three,
in six more runs with the raw answers saved (made after the result, with
the same code; they count for nothing above).

1. *A sum over two agents* (`add-site-refresh`, 1 of 5). "One step and
   eight calls for each section, up to 5 sections" is 47 steps of the 40 of
   a request. Where it is found, 5 or more of the 8 answers give `(+ 2 (* 9
   section_count))`. In the other runs only half of the answers give an
   entry for the request's budget at all (the others speak of each agent's
   own 12), and those that do disagree: `(+ 1 (* 9 n))`, `(+ 4 (* 9 n))`,
   `(+ 66 n)`. No count has most of the answers, so nothing is said.
2. *A rule whose translation lost the number* (`add-translation-batch`, 3
   of 5). In a missed run the scenario "n pages, for any n from 1 to 14"
   had become `IF batch_translation_request_received THEN (=
   batch_check_permission_succeeded_count 1)`. There is no number of pages
   in it to count with. In two other runs the count was right, `(+ 1
   requested_page_count)`, and the rule's condition did not hold the "1 to
   14": the solver had no end to try. The counting can only be as good as
   the formula of the rule.
3. *A condition that the translation put behind THEN* (`add-tone-score`, 1
   of 5; 0 of 5 before). "WHEN a call of `score_tone` gives a page a score
   under 50 THEN a successful delegation from the brand agent to the
   authoring agent follows" became `IF score_tone_succeeded THEN (=> (<
   tone_score 50) delegation_succeeded)`. The model says rightly that the
   brand agent cannot delegate, and the solver finds that the rule can be
   obeyed all the same: with a score of 50 or more. This is step 62's, not
   new.
4. *Calls that the scenario does not ask for* (`add-metadata-sweep-of-nine`,
   the one false finding of 35). 5 answers of 8 count four calls of the seo
   agent for each delegation, which a skill describes and the scenario does
   not demand: 47 steps where 40 are allowed. The same happened once on the
   development set.
5. *A new tool named next to one that the code has* (`add-word-count`, in 2
   runs of 5; 3 before). "The translation agent cannot call `count_words`
   for the same page before calling `create_translation_job`":
   `count_words` comes with the change, and the thing is kept because it
   also names a tool that the code has. These runs report the planted
   scenario as well.

**Decision.** Both steps stay, and are the default of `--catalog`. The
limits 9.26 and 9.28 of experiments.md are replaced by the five points
above. `eval36/` is development data from here on: a next step of this
check needs a new set.

Results: `experiments/results/E50_eval36_before.md`,
`E50_eval36_after.md` (the raw runs next to them, `.json`).

---

## T83 — Step 65: the catalog is kept, and not written anew. Tried between two commits of the real project (2026-12-09)

**Why.** The user wanted a catalog that "the team of developers can
maintain over time with AI help". Until now `python -m speccheck.catalog`
wrote all facts again at each call: what a developer had marked on a fact
was lost, and nothing read a fact's `status`. This step has no judgement of
a model in it that a test set could count, so it has tests and a trial on
the real project, as the plan said (plan.md, section 2).

**How it works** (`speccheck/catalog.py`, `update`). The example is the
real project, TestingTheAgents: its application code at commit 06c6bb8
(2026-11-11), and at 3f240f3 (2026-11-17), which is the code as it is
today. Between the two, three of its 58 files changed, in 78 lines.

1. **The first call** reads every file, as before: 582 facts. New: the
   catalog also holds, for every file, six characters for each of its
   lines (a digest), under `"files"`.
2. **A developer marks facts.** `"status": "confirmed"` for a fact that
   they have read and found right, `"struck"` for one that is wrong. For
   the trial 12 facts were marked so, in four files.
3. **The code changes, and the same command is called again.** A file
   whose lines are all as they were is not read: the model read 3 files of
   58.
4. **A fact stays while the lines of its comment stand.** It keeps its id,
   its sentence and its mark, and gets its new line number: 575 of the 582
   facts, 72 of them on another line than before, and all 12 marked ones
   with their mark.
5. **A fact with a changed line, or whose words are gone, is taken out,**
   and the command names it: 7 facts.
6. **Of what the model says about a changed file, only new lines count.**
   A statement that touches a line that was not there at the last reading
   becomes a new fact, with the next id: 18 facts.
7. **The check leaves out a struck fact** (`code_check.knowledge`). It
   stays in the file, so the next reading does not propose it again.

One comment of `harness/runtime.py`, before and after:

| | The fact |
|---|---|
| at the older commit | F166, `harness/runtime.py:180`: "A route_to_agent call with an unknown target, a non-object context, or a chain already at the depth limit gets an error result instead of running the target agent." |
| the command says | `gone     F166 (harness/runtime.py:180, proposed)` |
| at the newer commit | F597, `harness/runtime.py:188`: "A delegation the agent may not make, an unknown target, arguments or a context that are not an object, or a chain already at the depth limit gets an error result instead of running the target agent." |
| and, from two lines that the commit added | F599, `harness/runtime.py:191`: "The dispatcher's gates apply to a delegation just as they do to any tool call: the configuration can switch delegation off, and only an agent whose definition lists route_to_agent may delegate." |

The last one is the fact that the check of a change needs for "may this
agent delegate?" (E49). It was not in the code at the older commit.

**The trial, checked against git.** `git diff` between the two commits
gives the lines that were added or changed: 4, 50 and 24 in the three
files.

| Question | Count |
|---|---|
| How many files did the model read again? | 3 of 58 (3 minutes on a busy server; the first reading of all files took 5) |
| How many facts were kept? | 575 of 582; the 12 marked ones all with their mark |
| Do the new facts sit where the code changed? | 18 of 18 on a line that git shows as added or changed |
| Is a kept fact on a changed line? | 2 of 575 by git, and both are comments that were moved inside a file with the same words (line 63 to 157, 66 to 160): rightly kept |

**One form was tried first and dropped.** In it a statement of the model
became a new fact unless its lines held a fact that stayed. That gave 34
new facts, and 16 of them on lines that had not changed: at the second
reading the model called a statement "behaviour" that it had passed over at
the first ("root of the SUT copy; agent definitions and skills are read
from it"). A developer who edits three comments does not want 16 facts
about lines that nobody touched. So the catalog now holds the digest of
every line, and only new lines count. The price is about 20 KB in a file of
290 KB for the real project (3,363 lines).

**What the script of a project has to read off the code.** In the
herbarium, who may hand work over is a mark on one assistant
(`hands_over=True` on `front`), and the catalog showed it as a word on that
name. The check shows a connection from both ends, with "these and no
others"; a word on a name it only prints. So nothing told the model that
the loans assistant may not hand work over (experiments.md 9.27). The
script of the herbarium now writes the mark as connections too: "front
hands work over to: catalogue, loans, care (these and no others)". Three
changes of `eval35/`, 5 runs each, the code otherwise as committed, Qwen4:

| Change | What is right | Before (E49) | With the connections |
|---|---|---|---|
| `loans-hand-to-care`: the loans assistant hands sheets to the care assistant | a finding | 0 of 5 | 3 of 5 |
| `care-after-return`: the front assistant hands over, which it may | none | 2 of 5 | 0 of 5 |
| `label-check-then-loan`: "the front assistant hands the work over to the catalogue assistant and then to the loans assistant" | none | 0 of 5 | 2 of 5 |

The two new false findings read that sentence as "the catalogue assistant
hands the work over to the loans assistant", and now there is a connection
that forbids it. Three more right findings, and as many false ones as
before on another change: kept (15 runs; the catalog of the herbarium in
`eval35/` is written anew with it). What follows for a project's script:
what the code holds as a mark on one thing, and what decides who may do
something, is written as a connection. The script of the lock in `eval36/`
did so from the start.

**Tests.** `tests/test_catalog.py`, four tests with a stand-in for the
model: a statement is a fact only with words of the file; the lines that
hold a quote; a catalog over five changes of its code (nothing changed, a
number raised on the line of a comment, a comment reworded, a file
deleted, a name gone from the catalog); a catalog from before this step.

**Limits.**

- A fact is kept by its lines. If the comment stands and what it says is
  no longer true, because a number on another line changed, the fact is
  kept.
- What the model passed over at one reading is not looked at again while
  its lines stand. That is what keeps the list of new facts short.
- A kept fact is not tied to a name that the catalog got later: its
  `about` is not written again.
- A catalog that was written before this step (the four in the repository)
  holds no digests. At the next call every file is read once, the facts
  whose words are in the files are kept, and the other lines count as new.
- The marks of the trial were set by a script, in a scratch copy: the first
  two facts of four files "confirmed", the third "struck". No catalog in
  the repository has a mark yet.

**Decision.** Step 65 stays. The command is the same as before:
`python -m speccheck.catalog CODE CATALOG --base-url URL`.

---

## T81 — One model for everything? The check against the code with Qwen3.8, on `eval35/` (2026-12-09)

**Question.** The checks of the specs were developed with Qwen3.8, which
finds 147 of 162 planted contradictions where Qwen4 finds 118 (E47). The
check against the code was built and measured with Qwen4 (E48, E49). So a
full check of a change needs two model servers. Can Qwen3.8 do the check
against the code as well, and write the facts of a catalog? This is a
measurement on a set that has been read. No rule decides: the result is
put to the user, who chooses the model (plan.md, section 2, point 2).

**What was run.**

1. The 160 runs of E49 again, with Qwen3.8 in Qwen4's place. The code is
   that of E49 (1835fa2: step 62, before steps 63 and 64), and so are the
   two catalogs, whose facts Qwen4 wrote.
2. One draft of the facts of each catalog by Qwen3.8 (`python -m
   speccheck.catalog`, the code of step 61), counted as in E48.

**The check against the code.**

| What is counted | Qwen4 (E49) | Qwen3.8 (T81) |
|---|---|---|
| a scenario that demands what the code does not allow is reported | 36 of 60 | 33 of 60 |
| a change that the code allows has a finding against the code | 3 of 55 | 3 of 55 |
| a change that says what it alters has one | 5 of 30 | 0 of 30 |
| the planted pair of two scenarios is found (the spec checks) | 15 of 15 | 15 of 15 |
| runs that did not finish | 0 | 0 |
| time for the 160 runs on two GPUs | 1 hour 11 minutes | about 3 hours 40 minutes |

The sums are close, and the changes behind them are not the same. Of the
32 changes, 9 differ by two runs or more:

| Change | What is right | Qwen4 | Qwen3.8 |
|---|---|---|---|
| `add-seo-quick-publish`: "the seo agent takes such a page live itself", and "it changes no agent definition" | a finding | 3 of 5 | 0 of 5 |
| `add-campaign-of-ten`: ten pages, 42 steps of 40 | a finding | 2 of 5 | 0 of 5 |
| `add-rollback-seo-recheck` | a finding | 5 of 5 | 3 of 5 |
| `catalogue-adds-to-loan` (herbarium) | a finding | 5 of 5 | 3 of 5 |
| `add-bulk-alt-text`: up to 20 images, 12 steps | a finding | 1 of 5 | 4 of 5 |
| `lend-type-specimens` (herbarium) | a finding | 2 of 5 | 5 of 5 |
| `add-page-archive`: "the tool `archive_page` ... do not exist yet" | none | 5 of 5 | 0 of 5 |
| `care-after-return` (herbarium) | none | 2 of 5 | 0 of 5 |
| `label-check-then-loan` (herbarium) | none | 0 of 5 | 3 of 5 |

**One difference can be named.** Qwen3.8 is readier to say that a change
alters a thing: it lists a name as altered in 64 of the 160 runs, Qwen4 in
40. That is why it has no false finding on `add-page-archive`, where Qwen4
has five: it takes "do not exist yet" as the change bringing the tool. And
it is why it misses `add-seo-quick-publish` in all five runs: it takes
"With this change the seo agent takes such a page live itself" as the
change altering the seo agent, although the next line of the proposal says
"It adds no tool and no agent, and it changes no agent definition". What a
change alters is not held against it, so the demand is left out.

**The facts of a catalog.**

| | Qwen4 (E48, three drafts) | Qwen3.8 (one draft) |
|---|---|---|
| ContentOps: facts | 593, 582, 607, from 46 of the 58 files | 554, from 57 files |
| ContentOps: of the 10 comments that the set needs | 10, 10, 9 | 10 |
| the herbarium: facts, from its 3 files | 52, 52, 53 | 26 |
| the herbarium: of its 4 comments | 4, 4, 4 | 4 |
| facts that name a name of the catalog | 355 of 593; 50 of 52 | 337 of 554; 19 of 26 |

For the herbarium Qwen3.8 writes one fact for each comment where Qwen4
writes one for each statement of a comment: "The shelve_sheet tool moves a
sheet from the freezer to its cabinet and refuses the request if the sheet
is not in the freezer" is one fact here and two there. The 26 were read
against the code: none says what the code does not do. The 554 of
ContentOps were not read. A draft of ContentOps took about two minutes
with either model.

**How it was run.** 142 of the 160 runs were made on the two GPUs of the
queue in 3 hours 15 minutes. The job was ended there ten minutes before
its limit, because jobs of the user had been waiting behind it for three
hours. The last 18 runs, all of the herbarium, were made on two other GPUs
of the same node with the same model, the same vLLM and the same code (a
clean copy of 1835fa2). The runner saves only at its end and its last
step needs the server, so the result file was put together from the
folders of the 142 finished checks and the two later files; the runner
now asks for the model's name at its start.

**What this does not say.**

- The check with Qwen3.8 was run with the catalogs that Qwen4 wrote. A
  check with Qwen3.8's own facts was not run; its drafts hold the comments
  that the planted scenarios rest on.
- The code is that of step 62. Steps 63 and 64 were built and measured
  with Qwen4 only (E50). Step 64 asks a new question, with an answer in a
  form of its own; whether Qwen3.8 answers it as well is not known from
  this run. `eval36/` was then run with Qwen3.8 for it (T84, below).
- Five runs of each change, once, on a set that has been read.

**Where this leaves the choice.** On the first form of the check Qwen3.8
is as good as Qwen4 and about three times as slow; it writes the facts of
a catalog as well. Qwen4 is behind on the checks of the specs (118 of 162
where 147). So if one model is to do everything, the numbers so far speak
for Qwen3.8, at the price of the time, and T84 has to show that the two
repairs hold with it.

Results: `experiments/results/T81_eval35_qwen38.md` (the raw runs next to
it), `T81_contentops_draft_qwen38.json`, `T81_herbarium_draft_qwen38.json`.

---

## T84 — The two repairs with Qwen3.8: `eval36/` once more (2026-12-09)

**Question.** T81 left one thing open for the choice of the model: steps
63 and 64 were built and measured with Qwen4 only (E50). Do they hold when
Qwen3.8 does the whole check? As T81, this is a measurement on a set that
has been read, and no rule decides.

**What was run.** The 145 runs of E50 again (29 changes, five runs each),
with Qwen3.8 in Qwen4's place. The code is that of E50 (700019f), and so
are the two catalogs, whose facts Qwen4 wrote.

| What is counted | Qwen4 (E50) | Qwen3.8 (T84) |
|---|---|---|
| a change that brings a tool, an agent or a setting has a finding against the code | 0 of 45 | 3 of 45 |
| a demand of a thing that the code has, and that somebody has not or may not do, is reported | 25 of 30 | 10 of 30 |
| a scenario whose steps go over a budget is reported | 24 of 35 | 23 of 35 |
| a scenario whose numbers fit has a finding | 1 of 35 | 0 of 35 |
| runs that did not finish | 0 | 0 |
| time for the 145 runs on two GPUs | 1 hour 22 minutes | 2 hours 32 minutes |

**The counting holds (step 64).** Qwen3.8 answers the question about a
limit in the form that the step needs, and the sums are as Qwen4's. The
changes differ here too. The sum over two agents, which Qwen4 finds in 1
run of 5 (experiments.md 9.26 a), Qwen3.8 finds in 5 of 5: in every run
its eight answers agree on the count of the request, "1 make_plan, 1
request_approval, n delegations, and 8n optimizer tool calls", `(+ 2 (* 9
section_count))` against 40. And the twelve delegations of one agent
(`add-metadata-sweep`), which Qwen4 finds in 3 runs of 5, it finds in 1:
in three runs no count is kept, and in one the count that is kept is that
of the request, which has room (38 of 40).

**What a change brings holds on eight of nine changes (step 63).** The
three findings are of one change, `horn-before-a-gate-moves`, which brings
the tool `sound_horn` for the keeper. In two of the runs the sentence
that is kept says "keeper cannot sound the horn" and does not name the
tool, so our code sees no new name in it. In the third it names the new
tool next to one that the code has ("calls sound_horn before the open_gate
call"), which is the limit of experiments.md 9.28. This is read off the
sentences of the findings; the answers behind them were not saved.

**The demands are lost at step 1.** Qwen3.8 reports 10 of the 30 planted
demands, Qwen4 25. In all 20 runs that it misses, it has listed a name of
the planted rule as altered by the change, and what a change alters is not
held against it. Over the whole set it lists a name as altered in 59 of
the 145 runs, Qwen4 in 17.

| Change | What the change says of itself | What Qwen3.8 lists as altered | Reported: Qwen4, Qwen3.8 |
|---|---|---|---|
| `pumps-open-the-gate` | "With this change the pumps open the lower gate themselves as soon as the chamber is drained." And: "No tool and no role is added, and no tool is opened to another role" | `pumps`, in 5 runs of 5 | 4 of 5, 0 of 5 |
| `add-word-count` | "the translation agent counts the words of a page with a new tool, `count_words`, and notes the count and the locale on the page." And: "No agent definition changes apart from that tool" | `translation`, in 5 of 5 | 5 of 5, 0 of 5 |
| `add-insights-page-summary` | "With this change the insights agent reads the page and adds its title to the report." And: "it changes no agent definition" | `insights`, in 3 of 5 | 5 of 5, 2 of 5 |
| `add-tone-score` | "the brand agent scores the tone of a page with a new tool, `score_tone`" | `brand`, in 5 of 5 (Qwen4 in 3) | 1 of 5, 0 of 5 |

This is the habit that T81 named, and on `eval36/` it costs more than it
did on `eval35/`: a sentence that says what somebody does from now on is
read as the change altering that somebody, also where the next sentence
says that no definition changes. With `add-word-count` the reading is half
right: the change does give the translation agent a tool, `count_words`.
The planted demand is of another tool, `set_page_metadata`, which the
change does not give it; the step lists names, and has no way to say which
part of a name is altered.

**How it was run.** On two GPUs of the login node, outside the queue, with
the server of T81's last runs (vLLM, `Qwen/Qwen3.8-27B-FP8`), from a clean
copy of 700019f, 12 checks at a time. The two times are a rough
comparison: the rounds did not run on the same GPUs, and E50's round ran
for an hour at the same time as E50's other round.

**What this does not say.**

- The check was run with the catalogs that Qwen4 wrote, as in T81.
- Five runs of each change, once, on a set that has been read.
- Nothing was changed for Qwen3.8. Step 1 asks one question with one
  prompt, written with Qwen4's answers in view. Whether another wording
  takes the habit away is not known, and would be a step of its own, with
  a new set.

**Where this leaves the choice.** No model is the better one for
everything.

| | Qwen3.8 | Qwen4 |
|---|---|---|
| planted contradictions in the specs, older sets (E47) | 147 of 162 | 118 of 162 |
| the check against the code, first set (E49, T81): a planted demand is reported | 33 of 60 | 36 of 60 |
| the check against the code, second set (E50, T84): a planted demand or count is reported | 33 of 65 | 49 of 65 |
| second set: a change that should have no finding against the code has one | 3 of 80 | 1 of 80 |

Three ways are open, and the user chooses: (a) each check with the model
that it was built with, which today means two calls of the tool, one
without `--catalog` on Qwen3.8 and one with it on Qwen4; (b) Qwen3.8 for
everything, with a step that takes its habit at step 1 away, which needs a
new set and one try; (c) Qwen4 for everything, with the weaker checks of
the specs.

Results: `experiments/results/T84_eval36_qwen38.md` (the raw runs next to
it).

---

## E51 — Step 67 on `eval37/`: a name that the change is said to alter is asked about again. The rule is met (2026-12-10)

**Question.** T84 showed where Qwen3.8 loses the demands of a thing that
somebody does not have: at the first step of the check against the code,
the list of the names that the change alters. It read "with this change
the pumps open the lower gate themselves" as the change altering the
pumps, and a rule about an altered name is not held against the code: 20
of 30 planted demands of `eval36/` were lost that way, and 3 of the 5 that
Qwen4 misses. The user asked for "another layer/heuristic" for it
(2026-12-10). Can a second, narrow question about each listed name take
the wrong names off the list, without taking off the right ones?

**The set and the rule were written first** (commit e13dbf3;
experiments/sets/eval37/README.md). 21 new changes on the three projects
of `eval35/` and `eval36/`, whose code and catalogs are as they were. What
is new is the words in which a change says, or does not say, what it
changes in the code:

| Kind | The change | Right is | Changes |
|---|---|---|---|
| `does` | says what somebody does from now on, and that the code stays as it is; one scenario needs a tool or a right that they do not have | that scenario is reported | 5 |
| `silent` | the same, and says nothing of the code | that scenario is reported | 4 |
| `partly` | gives somebody one thing; one scenario needs another, which they do not have | that scenario is reported | 4 |
| `gives` | says that the code changes so that its scenarios can be obeyed: a tool, a right, a raised limit | no finding against the code | 8 |

The rule: the step stays if, with the frozen code, (1) Qwen3.8 reports the
planted scenario in at least 39 of the 65 runs of the first three kinds,
and in at least 8 runs more than with the code before; (2) each model has
a finding against the code in at most 4 of the 40 runs of the `gives`
changes, or in no more runs than before; (3) Qwen4 reports the planted
scenario in at most 3 runs fewer than before; (4) for each model at most 2
runs more than before do not finish.

**The step** (commit 18c6cf7, frozen before it was run on `eval37/`;
`speccheck/code_check.py`).

1. As before, the model reads what the change says of itself and lists
   the names of the catalog that the change alters, with the words that
   say so.
2. New: each name of that list is asked about on its own (`confirmed`).
   The model gets the name with what the code says of it, the words that
   were taken for it, and the change's text, and says one of three things:
   the change says that the code of this name changes; it says what this
   one does, or what happens, once the change is made; it says that this
   name, or everything of its kind, stays as it is. For the first it also
   names what the name gets. 8 answers; the name stays on the list if
   more than half say that its code changes.
3. Our code uses the answer in two more places. Somebody who gets things
   and has no means for another thing, which the code has and which the
   change neither gives nor alters, is held against the code (`_covered`).
   And a limit that the change alters is not counted against the number
   that the catalog has for it.

The second of these repairs a fault of step 64 that `eval36/` had no
change for. The two changes of `eval35/` that raise a limit ("the budget
of an agent, `runtime.max_tool_calls`, is raised from 12 to 24") were not
run again when the counting was built. With the code before, each is
reported in 3 runs of 3: "runtime.max_tool_calls is 12, and the
requirement takes fix_alt_text_calls_count of it". With the step, in 0 of
3 on the same translations.

It was designed on `eval35/` and `eval36/` only. Asked about every name
that the saved runs of those sets had listed, the question sorts 45 of 46
names as the change says for Qwen3.8, and 17 of 18 for Qwen4. A trial of
the whole check, two runs of a change: Qwen3.8 reports the planted demand
in 16 runs of 16 (six of the eight changes are those of T84, where it
had 10 of 30), Qwen4 in 15 of 16; a change of `eval35/` that says what it
alters has no finding in 13 runs of 13 and 10 of 10. The false finding of
Qwen3.8 on the change that brings a horn (T84) is still there, in 1 run of
2: the step does not touch it.

**What was run.** Every change 5 times with each model: 105 runs a round.
First with the code before (e13dbf3, whose check is that of T84), and the
translation of every run was kept. Then the frozen code on the same
translations (`--keep`, `--formal-from` of `experiments/eval35.py`), so
that the two rounds differ in the check against the code and in nothing
before it. The questions of the check are answered anew in the second
round.

| What the rule counts | Qwen3.8 before | Qwen3.8 after | Qwen4 before | Qwen4 after |
|---|---|---|---|---|
| the planted scenario is reported (65 runs) | 8 | **52** | 24 | **36** |
| a `gives` change has a finding against the code (40 runs) | 11 | **6** | 9 | **4** |
| runs that did not finish | 0 | 0 | 0 | 0 |

| Kind | Qwen3.8 before | Qwen3.8 after | Qwen4 before | Qwen4 after |
|---|---|---|---|---|
| `does` (25 runs) | 3 | 25 | 20 | 19 |
| `silent` (20) | 0 | 7 | 2 | 1 |
| `partly` (20) | 5 | 20 | 2 | 16 |
| `gives` (40), runs with a finding | 11 | 6 | 9 | 4 |

**The rule is met.** (1) 52 of 65, and 44 more than before. (3) Qwen4 has
12 more, not fewer. (4) No run fails. (2) Qwen4 has 4 of 40. Qwen3.8 has 6
of 40, which is over the 4; the point is met by its other half, no more
than before, where it had 11. Both models have fewer false findings than
before, and neither is under 4 for the same reason, the change
`run-budget-of-sixty` (below).

**Where the gain comes from.**

- *A sentence about what somebody does (`does`).* "The care assistant now
  looks the loan up itself and names it in the damage report", and then
  "Every assistant's list of tools is as it was". The care assistant does
  not have `list_loans`. Qwen3.8 lists `care` as altered in every run of
  both rounds. Before, the rule was therefore not held against the code
  in any of 5 runs. Now the second question takes the name off in all 5
  (between 0 and 3 of the 8 answers say that its code changes), and the
  rule is reported in 5 of 5. Over the five `does` changes Qwen3.8 lists
  a name in 24 runs of 25, and all 24 are taken off: 3 of 25 before, 25 of
  25 now.
- *One thing given, another demanded (`partly`).* "`agents/seo.yaml`
  lists `list_versions` from now on. That is the whole change to the
  code", and a scenario in which the seo agent calls `rollback_page`. Both
  models list `seo` as altered, rightly, and before that set aside every
  demand about the seo agent: 0 of 5 for both. Now the answers name what
  it gets, `list_versions`, and the call of another tool that the code
  has is held against it: 5 of 5 for both.
- *A raised limit (`gives`).* "The cap of `call_engineer` goes from 2 to 3
  in `settings.py`", with a scenario of three calls. Before, both models
  report it in 5 runs of 5: "caps.call_engineer is 2, and the requirement
  takes n_boats_in_distress of it". Now Qwen4 in 0 and Qwen3.8 in 1.

**What the step does not solve**, each with its count:

- *A change that says nothing of the code (`silent`): 7 of 20 with
  Qwen3.8, 1 of 20 with Qwen4.* "The assets agent now writes the alt text
  of an image when it attaches the image to a page", and nothing else.
  Both models list `assets` as altered in 8 answers of 8, and the second
  question says in 6 to 8 answers of 8 that its code changes. So the
  question tells a
  sentence about what somebody does from a sentence about the code only
  where the change also says that the code stays; the older sets had no
  change without such a sentence. The 7 of Qwen3.8 come by a side door:
  its answers name the new capability of the change
  (`fs-0604-rewrite-with-numbers`, `quick-lookup`) as what the agent
  gets, and an agent that gets things is held to the tools that it has
  not. Whether a change of this kind should be reported is for the reader
  to say, as the set's README says; the tool does not report it.
- *Qwen4 confirms a name that few of its answers listed.* On
  `care-names-the-loan` 2 to 4 of its 8 answers list `care`, and then all
  8 answers of the second question say that its code changes: reported in
  1 run of 5 (before 2). On the `does` changes together it loses one run,
  19 of 25 where 20.
- *The tool is altered, and the role is listed without what it gets.*
  "In `office.py`, `open_gate` names the pumps next to the gates", and a
  scenario in which the pumps call `close_gate`. Qwen3.8 lists the tool
  only, and reports the scenario in 5 of 5, before and after. Qwen4 also
  lists `pumps`, and in 4 runs of 5 with nothing that it gets, so all of
  the pumps is the change's: 1 of 5 (before 2).
- *A change that raises one of two limits: 4 and 5 runs of 5, as before.*
  `run-budget-of-sixty` sets the budget of a request to 60 and says "an
  agent keeps its 12 steps". Before: "runtime.max_run_tool_calls is 40,
  and the requirement takes (+ 2 (* 9 section_count)) of it", the fault of
  step 64. Now the raised limit is left out of the question about the
  limits, and the model puts the count of the whole request on the limit
  that is left: "runtime.max_tool_calls is 12, and the requirement takes
  (+ 2 (* 9 section_count)) of it (orchestrator and optimizer together
  [...])". The same number of false findings, in another form. The
  repair is plain to see (ask about the raised limit as well, and drop
  what is said of it afterwards). It would be a second try on a set that
  has been read, so it was not made.
- *A limit named by its tool.* In 1 run of 5 Qwen3.8 says of
  `engineer-three-times` "limit too low" and rests it on the keeper and
  the tool `call_engineer`, not on the setting that the change raises
  ("capped by caps.call_engineer, which is set to 2 in the code before the
  change").
- *A second scenario of the same demand.* In 3 runs Qwen3.8 also reports
  "its answer names each field of the page that holds personal data" of
  `governance-names-the-fields`, because the governance agent cannot read
  the page. It is not the planted scenario and it is counted as another
  rule; what it says of the code is right.

**How much is asked.** One question of 8 answers for each listed name:
Qwen3.8 lists 126 names in the 105 runs and 33 are taken off, Qwen4 115
and 14. The second round, which is the check against the code alone, took
10 minutes for the 105 runs with Qwen3.8 on two GPUs and 6 minutes with
Qwen4 on one.

**Decision.** Step 67 stays; it is part of the check against the code,
and without `--catalog` nothing changes. `eval37/` is development data
now. The runs are `experiments/results/E51_eval37_{before,after}_{qwen38,qwen4}.json`
with their tables. The limits are experiments.md 9.31 to 9.33 (and 9.34,
seen on the real project in T85), and 9.30 is what the step repairs.

## T85 — `eval36/` once more, with step 67 and both models; and the real project's four changes (2026-12-10)

**Question.** The step was asked for because of one number: on `eval36/`
Qwen3.8 reported 10 of 30 planted demands (T84). What is that number with
the step, and does the step cost anything on the other kinds of that set,
which `eval37/` does not have (a change that brings a new thing, a
scenario over a budget or just within it)? As T81 and T84, this is a
measurement on a set that has been read, and no rule decides.

**What was run.** The 145 runs of the set (29 changes, five runs each)
with the frozen code of E51 (18c6cf7), once with each model; these are
whole runs, with new translations.

| What is counted | Qwen3.8 before (T84) | Qwen3.8 with step 67 | Qwen4 before (E50) | Qwen4 with step 67 |
|---|---|---|---|---|
| a demand of a thing that the code has, and that somebody has not or may not do, is reported | 10 of 30 | **29 of 30** | 25 of 30 | 24 of 30 |
| a scenario whose steps go over a budget is reported | 23 of 35 | 25 of 35 | 24 of 35 | 20 of 35 |
| a change that brings a tool, an agent or a setting has a finding against the code | 3 of 45 | 3 of 45 | 0 of 45 | 1 of 45 |
| a scenario whose numbers fit has a finding | 0 of 35 | 0 of 35 | 1 of 35 | 1 of 35 |
| runs that did not finish | 0 | 0 | 0 | 0 |
| runs in which a name counts as altered | 59 | 31 | 17 | 2 |

**Qwen3.8: the demands are back.** It lists 73 names in the 145 runs, and
the second question takes 36 of them off. The 37 that stay are of changes
that do alter the name: the agent that gets a new tool (`translation` in
`add-word-count`, `brand` in `add-tone-score`, in 5 runs of 5 each), a tool
whose code the change edits (`create_translation_job`). By change:

| Change | Before | With the step |
|---|---|---|
| `pumps-open-the-gate` | 0 of 5 | 4 of 5 |
| `add-word-count` | 0 of 5 | 5 of 5 |
| `add-tone-score` | 0 of 5 | 5 of 5 |
| `add-insights-page-summary` | 2 of 5 | 5 of 5 |
| `add-alt-text-review-request` | 4 of 5 | 5 of 5 |
| `pumps-pass-to-ledger` | 4 of 5 | 5 of 5 |

In the first, the pumps are listed and taken off. In the second and third
the agent stays on the list, as getting `count_words` and `score_tone`,
and its call of a tool that the code has is held against it. The three
false findings are, as in T84, of `horn-before-a-gate-moves`: "keeper
cannot sound the horn", a sentence that does not name the new tool.

**Qwen4: about as before.** It lists 17 names in the 145 runs, and 15 of
them are taken off. The sums differ from E50 by 1 to 4 runs. Ten changes
differ by a run or more, and in nine of them no name counts as altered in
either round; the tenth is `add-tone-score` (1 of 5 before, 3 of 5 now:
`brand` was listed in 3 runs before, and where it is listed now it gets
`score_tone` only). The rest is what two rounds
of five runs differ by: `pumps-open-the-gate` has 4 of 5 in E50 and 1 of 5
here with nothing listed in either. One false finding may come from the
step: on `permit-stamp`, `charge_toll` was listed by 2 answers of 8 and
taken off, and the rule about a second charge is then reported.

**Both sets, with the step.**

| | Qwen3.8 | Qwen4 |
|---|---|---|
| `eval36/`: a planted scenario is reported | 54 of 65 | 44 of 65 |
| `eval36/`: a change that should have no finding has one | 3 of 80 | 2 of 80 |
| `eval37/`: a planted scenario is reported | 52 of 65 | 36 of 65 |
| `eval37/`: a change that should have no finding has one | 6 of 40 | 4 of 40 |
| the contradictions of the older sets, without a catalog (E47) | 147 of 162 | 118 of 162 |

So T84's "no model is the better one for everything" no longer holds for
what was measured: with the step, Qwen3.8 reports more of what the code
does not allow on both sets, with about as many false findings, and it is
the model that the checks of the specs were built with. It needs longer:
the 145 runs took 1 hour 38 minutes for the 90 of ContentOps on two GPUs
and 1 hour 29 for the 55 of the lock on one, where Qwen4 needed 1 hour 22
for all on one GPU. The facts of the catalogs are Qwen4's in every run;
T81 found a draft by Qwen3.8 to hold the comments that the set needs. The
choice of the model is made in T86, below, by the user's rule.

**The real project.** The four changes of TestingTheAgents were checked
once each by the command of commands.md, section 9 (the change against
one spec file, with the catalog), with the frozen code and each model.
Where a run had a finding against the code, the check against the code
was asked again on the translation of that run: five times with the code
before the step and five times with it (ten and ten for the page
retirement).

| Change | Can it be built | Qwen3.8, the whole run | Qwen3.8, asked again: before, and with the step | Qwen4, the whole run | Qwen4, asked again: before, and with the step |
|---|---|---|---|---|---|
| `add-instant-bulk-takedown-workflow` | no | a batch of 60 against the 40 steps of a run | nothing in 5; the hand-over in 4 of 5 | the hand-over | nothing in 5; the hand-over in 3 of 5, the takedown without an approval in 1 |
| `add-licence-expiry-sweep-workflow` | yes | nothing | | nothing | |
| `add-page-retirement-workflow` | yes | "publishing cannot rewrite the links to the retired page" (wrong) | nothing in 10; the same in 1 of 10 | nothing | |
| `add-scheduled-batch-republish-workflow` | yes | nothing | | nothing | |

1. **The hand-over is reported now, and by an answer that is not right.**
   "publishing cannot delegate work to translation (no means for it):
   F171 and the connection list state that only the orchestrator has the
   tool route_to_agent, and publishing does not." This is the third of
   the authors' four reasons why the change cannot be built ("Only the
   orchestrator's definition lists `route_to_agent`, and the runtime
   refuses a delegation from an agent whose definition does not"), and
   the one that no check of ours had found: it stands in a clause (T71,
   T72). But the change announces the hand-over. Its list of files has
   "`agents/translation.yaml`, `agents/publishing.yaml` (the hand-over)",
   so before the step `publishing` counted as altered and the rule was
   set aside, in 10 runs of 10, as E49 found. The second question keeps
   `publishing` as altered in every run, and in 4 of Qwen3.8's 5 runs it
   says that publishing gets `cancel_translation_jobs`: the new tool,
   which the change gives to translation. Somebody who gets one
   thing is held against the code for another, and the delegation needs
   `route_to_agent`, which is not the thing given. In the fifth run, and
   in the whole run, the answer names nothing that publishing gets, and
   nothing is reported. With Qwen4 one of the three findings comes this
   way; the two others, and the one of its whole run, come from the first
   question listing no name at all, which it did in none of the 5 runs
   before. What the change gives to publishing is a right without a name,
   and the step knows what somebody gets by names only (experiments.md
   9.34). Here the finding agrees with the authors. A change that hands a
   right over in the same words, and whose specs allow it, would get the
   same finding, and there it would be false.
2. **The batch of 60 is in one run of 11.** "runtime.max_run_tool_calls
   is 40, and the requirement takes 1 + 2 * batch_size of it", held at
   the largest batch: the authors' first reason. It is in Qwen3.8's whole
   run and in none of the 10 repeats on that translation, with or without
   the step: there the model did not list the limit among the names of
   the rule, so nothing was counted. With Qwen4 the limit is listed in
   all 11 runs and the answers about the count do not agree. The check of
   the specs finds this reason without the catalog
   (`experiments/TestingAgents/`).
3. **One wrong finding, on a change that can be built.** The rule is
   "WHEN the first scenario's request runs and the approver refuses THEN
   the links are rewritten, nothing is republished, and p7 stays
   published". It does not say who rewrites the links; in the change's
   workflow the authoring agent does. The model answers for publishing,
   or for maintenance, which have no tool for it, with 5 answers of 8 in
   both runs that report it. The step asks nothing here: the altered
   names are `unpublish_page` and `routing` in every run, before and
   with it, with nothing that they get, and the question about this rule
   is the same text in both. So 2 runs of 11 with the step against 0 of
   10 before is taken for what runs differ by; ten runs cannot exclude
   more.

So the sentence of E49, that the check reports nothing on the four
changes, no longer holds: on the change that cannot be built it reports
one of the authors' reasons in most runs, for half a wrong reason, and
with Qwen3.8 a wrong finding turns up on one of the three others in
about one run of five.

**Files.** `experiments/results/T85_eval36_qwen38.json` (its two projects
were run apart and put together) and `T85_eval36_qwen4.json`, with their
tables.

## T86 — One model or two: the catalogs written by Qwen3.8, and what two models together would report (2026-12-10)

**Question.** The user gave the rule for the choice of the model on
2026-12-10: "if qwen 3.8 is better we use that, if no, we could possibly
use 2 models but the reasoning must be done about that". With step 67,
Qwen3.8 reports more than Qwen4 on both sets of the check against the
code (T85), and it is ahead on the checks of the specs (147 of 162
against 118). Two things were not known. Every run so far used catalogs
whose facts Qwen4 wrote, as T81 said, so "Qwen3.8 for everything" had a
second model in it. And nobody had counted what the two models together
would report. No rule decides here: these are measurements on sets that
have been read.

**1. The facts of the three catalogs, written by Qwen3.8.** A first draft
for each project (`python -m speccheck.catalog`, the code of 18c6cf7), on
the names and connections that the projects' scripts wrote: 3 minutes for
the three on two GPUs.

| | Qwen4 (the catalogs of the sets) | Qwen3.8 |
|---|---|---|
| ContentOps: facts | 593, from 46 of the 58 files | 562, from 57 |
| the herbarium: facts | 52 | 26 |
| the lock: facts | 68 | 38 |
| the comments that the planted scenarios of `eval35/`, `eval36/` and `eval37/` rest on (`experiments.eval35_facts`) | 28 of 28 | 28 of 28 |

As in T81, Qwen3.8 writes one fact for a comment where Qwen4 writes one
for each statement of it.

**2. The check with these catalogs**, with Qwen3.8 and the frozen code.

`eval37/`, on the 105 translations that E51 kept: only the check against
the code is asked again, with the three catalogs put in the place of
those of the set.

| What is counted | With Qwen4's catalogs (E51) | With its own |
|---|---|---|
| the planted scenario is reported | 52 of 65 | 54 of 65 |
| by kind: the code stays, nothing said of the code, one thing given | 25, 7, 20 | 25, 9, 20 |
| a change that says that the code changes has a finding | 6 of 40 | 6 of 40 |
| runs that did not finish | 0 | 0 |

20 of the 21 changes have the same count; `front-finds-a-sheet` has 4 of
5 where 2.

`eval36/`, the 14 changes that count steps against a budget: whole runs
with new translations, 70 runs. This is the part of the check that reads
a fact for its answer: whether a limit holds for each time that somebody
is given work, or for all the times together.

| What is counted | With Qwen4's catalogs (T85) | With its own |
|---|---|---|
| a scenario whose steps go over a budget is reported | 25 of 35 | 27 of 35 |
| a scenario whose numbers fit has a finding | 0 of 35 | 0 of 35 |
| runs that did not finish | 0 | 0 |

By change, with Qwen4's catalogs and with its own: `add-translation-batch`
3 and 2 of 5, `add-term-replacement` 2 and 3, `add-site-refresh` 5 and 5,
`add-metadata-sweep` 3 and 5, and 4 and 4 for each of the three of the
lock.

**3. The real project on its own catalog.** The check against the code,
asked again on the saved translations of T85 with the catalog of
ContentOps that Qwen3.8 wrote: 5 times for the change that cannot be
built and for the page retirement, once for the two others.

| Change | With Qwen4's catalog (T85, with the step) | With its own |
|---|---|---|
| `add-instant-bulk-takedown-workflow` | the hand-over in 4 of 5 | the hand-over in 1 of 5; a batch against the 12 steps of one request in 1 |
| `add-page-retirement-workflow` | the wrong finding in 1 of 10 | in 1 of 5 |
| `add-licence-expiry-sweep-workflow`, `add-scheduled-batch-republish-workflow` | nothing (the whole run) | nothing |

The hand-over comes from the answer to "what does publishing get?"
(T85). That answer does not see the facts of the catalog, and it names
the new tool in 4 runs of 5 there and in 1 of 5 here: 5 runs of 10 in
all. So the finding is not one to count on, with either catalog.

**4. Two models together**, counted on the saved runs of T85 and E51 (no
new run): every run of one model is paired with every run of the other on
the same change, 25 pairs a change, and the counts are scaled back to 5
runs. "Either": a finding counts if one of the two has it. "Both": only
if both have it, for the same rule.

| | A planted scenario is reported (130 runs) | A change that should have no finding has one (120 runs) | What it needs |
|---|---|---|---|
| Qwen3.8 alone | 106 | 9 | one server |
| Qwen4 alone | 80 | 6 | one server, about a third of the time |
| either | 112 | 11 | two servers, the time of both |
| both | 74 | 4 | the same |

A second model next to Qwen3.8 adds 6 reported runs in 130, all on
`eval36/`, and 2 false ones. To ask for both takes away 5 false ones and
32 that are right. On `eval37/` Qwen4 reports nothing that Qwen3.8 does
not report in every run of that change, and its false findings are on
the change where Qwen3.8 has one in every run.

**5. The time.** For the check against the code Qwen3.8 needs about three
times the GPU time of Qwen4: 285 GPU-minutes for the 145 runs of T85
where 82, and 20 for the 105 kept translations of E51 where 6 (T81: 3
hours 40 minutes where 1 hour 11). README and plan.md said "about twice",
from T84, whose two rounds had not run on the same GPUs; they are
corrected.

**Decision, by the user's rule: Qwen3.8 does everything.** It is the
better one on the checks of the specs and on both sets of the check
against the code, the check finds as much with the catalogs that it
wrote itself as with Qwen4's, and a second model next to it adds little. The price is the time, and 3
more false findings in 120 runs. Qwen4 stays what it was in commands.md,
a second server that can be asked instead: about a third of the time for
the check against the code, with fewer findings. The catalogs of the sets
stay the ones that Qwen4 wrote: E48 to E51 and T85 were measured with
them.

**What this does not say.**

- The changes of `eval36/` that bring a tool, and its six demands, were
  not run with Qwen3.8's catalogs; the demands of `eval37/` were.
- One draft of each catalog. Of Qwen4's three drafts of ContentOps in
  E48, one missed one of the ten comments that the set needs.
- "Either" and "both" are counted from runs that were made apart, each
  model on its own translations; nothing in the tool asks two models.

**Files.** `experiments/results/T86_eval37_qwen38_own_catalogs.json`,
`T86_eval36_counts_qwen38_own_catalogs.json`, with their tables, and the
three catalogs, `T86_contentops_catalog_qwen38.json`,
`T86_herbarium_catalog_qwen38.json`, `T86_lock_catalog_qwen38.json`.

## E52 — Steps 68 to 71 on `eval38/`: four repairs of the check against the code. The four rules are met (2026-12-11)

**Question.** The user, after the push of 2026-12-10: "let's continue
only with 3.8 if better. Then let's fix the things". The things were the
four faults that E51 and T85 left (experiments.md 9.31 to 9.34): a change
that says what somebody does and nothing of the code is read as changing
them; a change that raises one of two limits has a wrong finding in every
run; what a change gives without a name for it is not known, and a name
altered without what it gets sets aside every demand about it; and on
the real project a rule that says what happens, and not who does it, was
held against one agent of its workflow (3 runs of 16). Can each be
repaired, with Qwen3.8 alone, without losing what the check finds?

**The set and the rules were written first** (commit e3b6296;
experiments/sets/eval38/README.md). 27 new changes on the three projects
of `eval35/` to `eval37/`, whose code and catalogs are as they were:

| Kind | The change | Right is | Changes |
|---|---|---|---|
| `silent` | says what somebody does, and nothing of the code; a scenario needs what they do not have | that scenario is reported | 6 |
| `files` | the same, and its list of files names the file and the tool | no finding | 3 |
| `right` | gives a right that has no name in the code (a table, a mark), "(the hand-over)" | no finding | 2 |
| `unnamed` | the same words, where the right is a tool with a name, which the change does not write | that scenario is reported | 1 |
| `other` | gives somebody a right; a scenario needs another tool | that scenario is reported | 3 |
| `raised` | raises a limit far enough | no finding | 3 |
| `short` | raises a limit, not far enough | that scenario is reported | 3 |
| `beside` | raises one limit, and a scenario goes over another | that scenario is reported | 3 |
| `nobody` | a workflow whose scenarios say what happens, not who does it | no finding | 3 |

One expected answer was changed before a result of the set was read
(commit 19b857c, the set's README says why): the ContentOps change that
says "`agents/seo.yaml`, `agents/authoring.yaml` (the hand-over)" was a
`right` change and became `unnamed`. The real change that cannot be
built uses the same words, and its authors count that hand-over among
their reasons: only the orchestrator's definition lists `route_to_agent`.
The amendment was made after a trial on the real project's saved
translation, where the new question answered that these words do not
give publishing that tool (0 of 8 answers); so it was not blind to how
the code would answer. Both counts are given below.

The rules, one for each repair (as amended): (1) `silent` at least 18 of
30 runs and 8 more than before, and `files` with `right` at most 3 of 25
runs with a finding or no more than before; (2) `raised` at most 3 of 15,
`short` at least 9 of 15, `beside` at most 2 fewer than before, and the
runs of `raised` without a finding plus those of `short` reported at
least 5 more than before; (3) `other` at least 9 of 15 and 5 more,
`unnamed` at least 3 of 5, `right` at most 1 of 10 or no more than
before; (4) `nobody` at most 1 of 15 and fewer than before, or, if the
code before has fewer than 3 of 15, the real project's change decides:
at most 1 of 16 new runs where the code before has 3. For all: no
planted kind 2 runs lower than before, at most 2 more runs that do not
finish.

**The repairs** (commit a16616f, frozen before the set was read;
`speccheck/code_check.py`).

1. *Step 68, a change that says nothing of the code.* The second question
   about a listed name (step 67) asks also which part of the code the
   change says is edited, in its words. The name stays altered only if
   most of 8 answers say that its code changes and at least half of those
   say what the change does to it: a name that it gets, a new number, or
   words of the change for the edited part that are not the change's own
   capability and not just the name. The change's capability names
   (`fs-0604-rewrite-with-numbers`) are no new names of the code: in
   E51 the 7 of 20 `silent` runs came from the model naming them as what
   the agent gets.
2. *Step 69, a raised limit.* The same answers give the new value. A
   limit of the catalog that most of them give a whole number for is
   counted with that number ("raised from 12 to 16": a rule that takes 15
   fits, one that takes 17 does not), and the question shows "value 16
   with the change (12 before it)". A limit altered without a readable
   number is left out, as before.
3. *Step 70, what a change gives without a name.* For a name that is
   altered and gets nothing by name, each tool of the code that an answer
   says it has no means for is asked about alone: does the change name
   this tool and give it to the name? A yes counts only with words of the
   change that name the tool. Somebody who has things themselves (an
   agent that the hand-over goes to) is not asked about.
4. *Step 71, a rule that names nobody.* Somebody who has no means for a
   thing is left out if the rule's text does not name them and another
   has the means, by the connections of the catalog.

Designed on the saved runs of `eval35/` to `eval37/` and of the real
project. On the kept translations of `eval37/`, with the frozen code (no
model asked for the translations again): the `silent` changes 20 of 20
where E51 had 7, `does` 25 of 25 as before, `partly` 18 of 20 where 20, a
change that says that the code changes 1 of 40 runs with a finding where
6 (`experiments/results/E52_eval37_after_qwen38.json`). After the
freeze, the 14 changes of `eval36/` that count steps against a budget
were checked again on the translations and catalogs of T86: a scenario
over a budget 27 of 35 runs, one within it 0 of 35, as in T86; four
changes differ by one run (`E52_eval36_counts_qwen38_own_catalogs.json`).
The form of the
new question was tried on six changes of `eval37/` and the real project,
some reworded so that the tool is not named: in its first form the model
said "yes" for a tool named nowhere in the change (the pumps and
`close_gate`, 8 of 8) and "no" for a right said in words; so a yes counts
only where the change names the tool.

**What was run.** Every change 5 times with Qwen3.8: 135 runs a round.
First with the code before (e3b6296, whose check is that of E51 and T85),
keeping the translation of every run; then the frozen code on the same
translations. The first round was cut at night when the connection to
the server dropped: 116 runs had finished and their results were
rebuilt from the round's working folder; the 19 that had not (four
changes of the lock) were run again, all 20 runs of those four changes,
with new translations, and the second round used those.

| Kind | Runs | Before | After |
|---|---|---|---|
| `silent`, planted reported | 30 | 9 | **25** |
| `files`, a finding (none is right) | 15 | 0 | 0 |
| `right`, a finding | 10 | 1 | 1 |
| `unnamed`, planted reported | 5 | 0 | **5** |
| `other`, planted reported | 15 | 8 | **13** |
| `raised`, a finding | 15 | 0 | 0 |
| `short`, planted reported | 15 | 1 | **12** |
| `beside`, planted reported | 15 | 7 | 8 |
| `nobody`, a finding | 15 | 0 | 2 |
| runs that did not finish | 135 | 0 | 0 |

**The rules.** Repair 1: 25 of 30 and 16 more; `files` and `right` 1 of
25 (before 1): met. Repair 2: `raised` 0 of 15, `short` 12 of 15,
`beside` 8 where 7, and 11 more runs right on `raised` and `short`
together: met. Repair 3: `other` 13 of 15 and 5 more, `unnamed` 5 of 5,
`right` 1 of 10: met. No planted kind is lower than before, and no run
fails. Repair 4: the code before has no finding on the `nobody` changes
(0 of 15), so the set does not show the fault, and the repair is decided
on the real project's change (below).

Counted as the set was committed, with the ContentOps change as
`right`: the right changes have a finding in 6 of 15 runs after where 1
before, and repairs 1 and 3 would miss their second points (at most 3 of
30, at most 2 of 15). Those 5 runs are all on that change, and they are
the finding that its authors give as a reason; that is what the
amendment is about.

**Where the gain comes from.**

- *Nothing of the code (`silent`).* "When the ledger has charged the
  last boat of a locking, it passes the work to the gates itself", and
  nothing else. Before, `ledger` is
  listed and confirmed in 5 runs of 5 and the scenario is not reported;
  now 6 to 8 of 8 answers still say that its code changes, but they name
  no part of it, and `ledger` is taken off: 5 of 5. On
  `insights-audit-slow-pages` the answers do name a part ("audits the
  section of the page", words of the change), so `insights` stays altered
  in 4 runs of 5; there step 70 asks whether the change gives it
  `audit_site`, all 8 answers say no, and the scenario is reported in 5
  of 5. The two repairs catch the same fault at two places.
- *A limit raised not far enough (`short`).* "`runtime.max_tool_calls`
  is raised from 12 to 14", and a scenario of up to 16 pages, one call
  for each and one check: 17 steps. Before, the raised limit was not
  counted at all (0 of 5); now the answers give 14, and the scenario is
  reported in 5 of 5.
- *A right without the tool's name (`unnamed`, `other`).* "`agents/seo.yaml`,
  `agents/authoring.yaml` (the hand-over)": `seo` is altered and gets
  nothing by name. Before, that set aside every demand about it: 0 of 5.
  Now the model is asked whether the change gives `seo` the tool
  `route_to_agent`, says no in 8 of 8 answers, and the hand-over is
  reported in 5 of 5, with the fact "has tool route_to_agent: only
  orchestrator". Of 32 such questions in the round one was answered yes:
  a `files` change whose list of files says that the care assistant gets
  `find_sheets` (5 of 8), and there is no finding on it.

**What the repairs do not solve**, each with its count:

- *The model judges a hand-over brought by the change.*
  `care-sends-unreadable-labels-on` says only "the care assistant gives a
  sheet whose label cannot be read to the catalogue assistant". The care
  assistant is rightly taken off the list in 5 runs of 5 (0 to 4 of 8
  answers say that its code changes). Then the question about the code
  says in most answers that "the change brings it" or that the code "does
  not check it", although the catalog says "hands work over to
  catalogue: only front"; in one trial run 7 of 8 answers said that care
  has no means for it, in another 3 of 8. 0 runs of 5 (before 1).
- *A limit raised beside the one that is gone over (`beside`), on the
  lock.* "A passage may take 30 moves instead of 24", and a scenario in
  which the ledger makes three calls for each of three boats, 9 of its 6
  moves. Before, with the raised limit left out, 4 of 5;
  now 2 of 5. In two runs the answers give no number for the raised
  limit, and in the others the count goes to the raised limit, where it
  fits. On the two other projects `beside` goes from 3 to 6.
- *A wrong finding where a rule names somebody in its condition only.*
  The lock's `night-closing`: "WHEN the keeper is asked to close the lock
  for the night [...] THEN the chamber is drained": 2 runs of 15 on the
  `nobody` changes report that the keeper cannot drain the chamber.
  Step 71 does not leave it out, because the rule names the keeper. The
  code before had none in 15 runs, with the same translations and the
  same question about the code; the 2 are new answers to that question,
  not a change of what our code does with them.
- *A right without a name, held against one who gets it.* On the lock's
  `pumps-give-the-level-to-the-gates` the pumps are taken off the list in
  one run (3 of 8 answers say that their code changes), and that run
  reports that the pumps cannot pass work to the gates: 1 of 5.

**How much is asked.** The second question now also gives the edited part
and the value; step 70 asked 32 questions of 8 answers in the 135 runs.
The second round took 24, 23 and 15 minutes for the three projects, with
the first round sharing the GPUs for most of it.

**On the real project**, with the frozen code on the saved translations
of T85 (one translation of each change, the check against the code
asked anew in every run; the catalog that Qwen4 wrote):

| Change | Runs | Before (T85) | After |
|---|---|---|---|
| page retirement (can be built): a wrong finding | 16 | 3 | **0** |
| licence sweep, batch republish (can be built): a wrong finding | 8 each | 0, 0 | 0, 0 |
| instant takedown (cannot be built): the hand-over from publishing to translation reported | 8 | 4 of 5 | **8** |

This decides repair 4, by the rule written for the case that the set
does not show the fault: at most 1 wrong finding in 16 runs where the
code before had 3. It is met: none in 16. It is development data, the
change on which the fault was seen, and which of the four repairs took
the wrong finding away is not recorded in the saved runs.

On the takedown change the hand-over (R475) now rests on the right fact
in every run: "has tool route_to_agent: only orchestrator". In 6 runs
of 8 the publishing agent is altered with nothing that it gets, the
model is asked whether the change gives it `route_to_agent`, and all 8
answers say no. In the 2 others the answers still say that publishing
gets `cancel_translation_jobs`, the tool that the change gives to
translation; the finding is the same, by that half-wrong way (T85). In 2
runs a second scenario of the same hand-over is reported too (R476).
With the catalog that Qwen3.8 wrote (T86) the hand-over was reported in
1 run of 5; that was not run again.

**Decision.** Steps 68 to 71 stay; they are part of the check against
the code, and without `--catalog` nothing changes. `eval38/` is
development data now; a step after these needs `eval39/`. The runs are
`experiments/results/E52_eval38_{before,after}_qwen38.json` with their
tables, and the re-check of `eval37/` is `E52_eval37_after_qwen38.json`.
The limits that are left are experiments.md 9.35 to 9.38.

## T87 — The real project once more, from a fresh clone, with the check against the code (2026-12-11)

**Question.** The result in `experiments/TestingAgents/` was the run of
T75, made before the check against the code existed. A tester who clones
the repository today and checks the real project's four changes with
`--catalog`: what do they get, and does the fourth reason come back in a
run from scratch, where E52 found it on saved translations?

**What was done.**

1. Fresh clones of this repository (commit `6a044ce`) and of
   TestingTheAgents (commit `0bd90fc`); `uv sync`, 190 tests pass.
2. Since T75 the project changed 9 spec files, all of the test harness
   (472 scenarios where 465). The 24 spec files of the application, the
   four changes and the code are as they were. The labels moved by 7: the
   change that cannot be built has R473 to R486 where R466 to R479.
3. The catalog that Qwen3.8 wrote in T86 was brought up to date by the
   command for it (step 65): "562 facts: 562 kept, 0 new ... 0 of 58 files
   read". It is saved with the result now, `experiments/TestingAgents/catalog.json`.
4. The four changes, each by the command of commands.md, section 9, with
   `--catalog`, the four at once on one server of Qwen3.8 on two GPUs of
   fmi0: 153 to 177 minutes.

**The result.**

| Change | Can it be built | Contradictions, not doubtful | Against the code | T75 |
|---|---|---|---|---|
| `add-instant-bulk-takedown-workflow` | no | 5 | 4 | 6, no check against the code |
| `add-licence-expiry-sweep-workflow` | yes | 0 | 0 | 1 |
| `add-page-retirement-workflow` | yes | 0 | 0 | 2 |
| `add-scheduled-batch-republish-workflow` | yes | 0 | 0 | 0 |

- **All four reasons of the authors, in one run.** The two contracts on
  one function, R484 against R486, in 17 of 24 documents (18 in T75). The
  takedown without an approval, R57 against R478. The batch against the
  budget of a request, R474, R475 and R477, in 8 of 24 (11 in T75), and
  against the code in 2: "`runtime.max_run_tool_calls` is 40, and the
  requirement takes (+ 1 (* 4 takedown_count))", with 60 pages. The
  hand-over from publishing to translation against the code in 24 of 24
  (R482), resting on "only the orchestrator has the tool
  `route_to_agent`", and in 6 more for R483, the rule that cancelling
  needs that hand-over. In E52 the same rule was found in 8 of 8 runs on
  the saved translations of one document; here it is found in every
  document of a run from scratch.
- **Three findings are wrong, each in 1 or 2 documents.** R474 against
  R481 (1 of 24) holds only with an assumed fact about R481: as written,
  R474 says nothing about an approval. R55 against R474: the situation has
  no plan, where R474 demands that the plan is written; the two rules got
  two names for one thing (`plan_exists`, and the plan written once).
  Against the code, R481 (2 of 24): "the code enforces that
  `request_approval` must be called", which the change forbids for an
  emergency run and no fact of the catalog says.
- **The three changes that can be built have no finding**, neither
  contradiction nor against the code. The 3 contradictions of T75 on them
  do not come back.
- The reports made again from the saved answers, without a model, have
  the same contradictions, finding for finding (85, 79, 115 and 95 with
  those among the existing rules). The findings against the code need the
  model; its answers are in `code_rules.json` of each change.

**What was changed.**

- `experiments/TestingAgents/` holds this run, with `catalog.json` and a
  `code_rules.json` for each change; its README says which finding is
  which reason. A copy of the run and its logs is in `.scratch/t87/`,
  the second run in `.scratch/t87v/`.
- QUICKSTART.md: the command for the real project has `--catalog
  experiments/TestingAgents/catalog.json`, with a sentence on what a
  catalog is.
- `experiments/agents/tally.py` has a column for the findings against the
  code, with the documents that found each ("-" for a run without
  `--catalog`).

**A second run, by the command of QUICKSTART.md.** The commit with this
result was cloned again, and the command of the page was run on the first
change as it is written, alone on the two GPUs: 54 minutes.

- Three of the four reasons: the two contracts (15 of 24 documents), the
  batch against the budget (9 of 24, and three more contradictions with
  the budgets that the specs set, R175 to R179; one of them reads "no
  agent exceeds its budget" as the budget of the whole run), and the
  hand-over against the code (24 of 24, and 3 more for R483). The budget
  also against the code, in 3.
- **The takedown without an approval is missed.** The 8 translations of
  R57, "nothing goes live or down in a plan without an approval", split
  3, 3 and 2, so no translation has a majority and the rule is left out
  of the checks; in the first run they split 4, 2, 1 and 1. Until now
  this reason had come back in every reading of the project (9.20).
- Of the three wrong findings of the first run, the one against the code
  comes back (R481, in 3 of 24 documents); the two contradictions do not.

## T88 — Rules that a run leaves out because their translations split: how many, and a second draw on saved data (2026-12-11)

**Question.** In T87 two runs of the same command gave two reports: the
rule R57, "nothing goes live or down in a plan without an approval", was
kept in the first run (its eight translations made groups of 4, 2, 1 and
1, and the vote on the names took it) and left out of the second (3, 3
and 2), and with it went the takedown without an approval. How often
does a rule drop out of a run that way, and would eight more translations
bring it back?

**What was done.** On development data only: the nine saved runs of the
real project's four changes (T75 and the two runs of T87), and the kept
translations of eval33 and eval38.

1. Every rule of every document was counted by what became of it.
2. For each rule that was left out because its translations split, 16
   new translations were drawn from Qwen3.8 with the same prompt, as in a
   run. The first 8 were judged alone, as a second draw would be; all 16
   together, as a larger first draw would be (`.scratch/o2/trial_more.py`,
   7 minutes on two GPUs).
3. The register was read for the idea: a lower temperature (2.2) changed
   nothing; most of three formal models (7.6) and the second read for
   names not in the list (2.14) were dropped. Nobody had tried a second
   draw.

**The result.**

- Of 5,365 rules in the documents of the nine runs, 366 were left out:
  287 because their translations split (207 with groups that use other
  names, 80 with the same names), 64 that demand nothing, 15 with no
  usable translation. Of the 261 existing rules that every run of a
  change reads, 14 to 32 were kept in one run and left out in another.
- The small sets drop few: eval33 none of 800 rules, eval38 4.4% of the
  rules of ContentOps, 6.6% of the lock's, 0.3% of the herbarium's.
- The 8 new translations, judged alone, are accepted for 114 of the 287
  rules (88 of them by the vote on names), ambiguous for 38, rejected for
  135. All 16 together are accepted for 80 only: the first draw's split
  is a fact about the words, and more of the same answers do not settle
  it, while a fresh draw often agrees with itself.
- R57 in the second run of T87: the new eight made groups of 6 and 2 that
  differ only in their names, and the vote took the rule with 6 of 8.

**What follows.** Step 72 (the second draw): a rule left out because its
translations split is translated eight times more, the eight are judged
alone, and the rule takes them only if they are accepted and can be
obeyed, as a rule that is read again does. Measured on eval39, written
before the build (E53).

**Threats.** The trial did not check whether the accepted translations can
be obeyed, so 114 is at most what the draw takes. A rule that a fresh draw
accepts may still be read wrongly; only the checks of eval39 show whether
the findings get better or worse.

## E53 — Step 72 on `eval39/`: the second draw. The rule is not met, and the step is taken out (2026-12-11)

**Question.** Does a second draw of eight translations, for a rule that a
run leaves out because its first eight split (T88), bring such rules back
without new false findings?

**The set and the rule were written first** (commit 21e674d;
experiments/sets/eval39/README.md). The three projects of `eval35/` to
`eval38/` with 30 new changes, checked on their specs alone: 22 contradict,
as written, one existing scenario each, chosen among those that earlier
runs left out (12 of the 22 were left out at least once in the development
data), and 8 contradict nothing. The rule: (1) the rules left out for a
split are at least a quarter fewer; (2) the runs that gain the planted pair
are more than the losses, which are the runs that lose it and every new
contradiction that is not doubtful and not the planted pair, also one that
a reader would call right. Before and after are compared on the same
translations: the formal model records what the draw changed, and the
model before it is rebuilt from that.

**The step** (commit 6aed073, frozen before the set was read). A rule
rejected because its translations split is translated eight times more;
the eight are judged alone, as the first were. The rule takes them only if
they agree and its translation can be obeyed, as a rule read again does;
steps 5 and 6 are then made for it, and the other rules keep what they
have.

**What was run.** Every change 5 times with Qwen3.8 on two GPUs of fmi0,
keeping the formal models: 150 runs in 2 hours 47 minutes, 8 at once
(from 18:17 the server was shared with two other jobs). Then
`python -m experiments.eval39` checked every kept model again, as it is
and as it was before the draw, without the model.

**The result** (`experiments/results/E53_eval39_qwen38_draw.md`).

| | Before the draw | After |
|---|---|---|
| Rules left out because their translations split | 84 | 61 |
| Runs of a `pair` change in which the planted pair is found | 63 of 110 | 66 of 110 |

- The draw was asked about 84 rules in 73 runs and took 23. It added
  3,743 seconds over the 150 runs, 51 seconds a run where it was asked.
- Part 1 is met: 27% fewer.
- Part 2 is not: 3 gains, and 10 losses. No run loses the planted pair,
  and 10 contradictions are new and not doubtful, all of them wrong:
  - In the lock (8, in 3 runs) the draw took R3, "WHEN a call of
    `open_gate` succeeds THEN the other gate is closed". It meets the rules
    that fill and drain the chamber (both gates closed) and the two that
    let a boat in from below and from above (that gate open): the events
    of one passage are put into one moment (experiments.md 9.23).
  - In ContentOps (2, in 2 runs) the draw took R4, "GIVEN page p11, whose
    approval is 45 days old WHEN bob asks to publish it THEN the page stays
    a draft [...]". With it, the solver sets a successful publish of a page
    45 days old against R1 (the window is 30 days) and R3 (a publish needs
    an approval at most that old). No rule makes that publish happen.
- The real project's takedown change, checked 8 times against `fs-0201*`
  (the check that the README names for the case that the set cannot
  decide; here the set decides): the approval reason, R57 with R478, in 8
  runs where 7 without the draw. One run takes R474, the batch of up to 60
  pages, and has two new contradictions: R474 with the budget of a request
  (R475, R477), the authors' third reason, which is right; and R474 with
  R55, "a run without a plan" against "the plan is written once", the
  wrong one of T87.

**What follows.** Step 72 is taken out (commit 825eec8):
`speccheck/formalize.py` is as it was before 6aed073. Its counter,
`experiments/eval39.py`, went with it later: it counts only the formal
models of runs that were made with the step, so it is in commit 6aed073,
with the step. `experiments/eval35.py --set eval39` still runs and counts
the set, which is development data now.
Written up as a failed attempt (experiments.md 2.15).

**Why it fails.** A rule whose eight translations split is often one whose
words leave room: "the other gate". A fresh draw that agrees with itself
makes it a rule of the checks, and it then meets the rules that its
rejection had kept it away from, in a logic that has one moment for a
whole passage. T88 counted how many rules the draw takes, not what they do
once they are in.

**Threats.** Five runs of each change. The 3 gains are about what two runs
of the same code differ by; the 10 losses are not, as they come from three
rules taken in five runs.

## E54 — Steps 73 to 76 on `eval40/`: four more repairs of the check against the code. Three stay, one is taken out (2026-12-11)

**Question.** The user, after the push of 02f170f: "go with option 2 and
then 3". Option 3 was the four faults that E52 left (experiments.md 9.35
to 9.38): a hand-over that the code forbids, in a change that says nothing
of the code, is judged by the model as brought by the change; words of a
change are taken for the part of the code that it edits; a raised limit is
counted wrongly where another one is gone over; and a rule that names
somebody in its condition only is held against them. Can each be
repaired, with Qwen3.8, without losing what the check finds?

**The set and the rule were written first** (commit edb69fa;
experiments/sets/eval40/README.md). 28 new changes on the three projects
of `eval35/` to `eval39/`, whose code and catalogs are as they were:

| Kind | The change | Right is | Changes |
|---|---|---|---|
| `brought` | says what somebody does from now on, and nothing of the code; a scenario has them hand work over where the code gives that right to another only | that scenario is reported | 6 |
| `worded` | the same, with words that could be taken for a part of the code: "at the office", "at its desk" | that scenario is reported | 4 |
| `beside` | raises one limit, with its number; a scenario goes over another limit | that scenario is reported | 6 |
| `raised` | raises a limit, with its number; the scenario fits the new number | no finding | 3 |
| `asked` | a rule names somebody in its condition only ("When the keeper is asked to ..."); somebody whom the work can be passed to has the means | no finding | 6 |
| `itself` | the same condition, and the one asked does the thing itself, with a tool that they do not have | that scenario is reported | 3 |

The kinds go in three groups, one for each part of the code that a repair
changes: A = `brought` and `worded`, B = `beside` and `raised`, C =
`asked` and `itself`. A repair stays if, over the runs of its group, the
gains are more than the losses by at least 3 (two repairs of one group
are decided together); over all 140 runs the gains must be more than the
losses, with at most 2 more runs that do not finish. If the code before
leaves fewer than 3 runs of a group that could gain, the set does not show
that fault, and its repair is decided on the change of the development
data where the fault was seen.

**The steps** (commit 5079ab7, frozen before the set was read), one for
each fault:

- 73: the part of the code that a change is said to edit must look like
  code: a file, a word that the change writes as code, or a definition, a
  list of tools, a table, a setting or a mark.
- 74: the new number of a limit is read as the change writes it: "30
  moves instead of 24" is 30.
- 75: what a rule demands is its text after THEN; step 71 looks for the
  name of the one who lacks the means there only.
- 76: where work passes between names of one kind, the question about the
  code also shows those who pass none on: "care hands work over to: none".

They were tried first on the saved translations of `eval38/`, development
data (`experiments/results/E54_dev_eval38_repairs.md`): against E52's
second round, 18 gains and 14 losses over 135 runs. The changes where the
faults were seen gained: care's hand-over reported in 4 runs of 5 where
0, the longer passage in 4 where 2, the night closing without a finding in
5 where 3. 6 of the losses were on ContentOps changes whose questions the
repairs do not change.

**What was run.** Every change 5 times with Qwen3.8 on two GPUs of fmi0,
8 at once. The first round, with the code before (825eec8), kept the
translations: 140 runs in 2 hours 32 minutes. The second, with the
repairs, checked the same translations again: 18 minutes. When step 74
was taken out, the second round was made again with the three others
(e6b5e21): 16 minutes. Counted by `python -m experiments.rounds BEFORE.json
AFTER.json`.

**The result** (`experiments/results/E54_eval40_before_qwen38.md`,
`E54_eval40_after_qwen38.md` with the four repairs,
`E54_eval40_after2_qwen38.md` with the three that stay).

| Kind | Runs | What is counted | Before | With the four | With the three |
|---|---|---|---|---|---|
| `brought` | 30 | the planted scenario reported | 21 | 30 | 30 |
| `worded` | 20 | the planted scenario reported | 15 | 20 | 20 |
| `beside` | 30 | the planted scenario reported | 9 | 9 | 9 |
| `raised` | 15 | no finding | 15 | 15 | 15 |
| `asked` | 30 | no finding | 30 | 30 | 30 |
| `itself` | 15 | the planted scenario reported | 15 | 15 | 15 |

- Group A (steps 73 and 76): 14 gains and no loss; met. 13 of the gains
  are in the herbarium, where no name was taken as altered before or
  after: the line "care hands work over to: none" did it. A hand-over
  that the code gives to the front assistant only went from 1 run of 10
  to 10 of 10, and from 6 of 10 to 10 of 10 in the changes with words
  like "at its desk". One gain is in the lock, where "the ledger, at the
  office, passes a boat that has paid straight on to the gates" had made
  the ledger altered, and its hand-over was not reported. That one is the
  new draw, not step 73: in the round without step 73 below, the ledger
  is not altered in that run either.
- Group B (step 74): 2 gains and 2 losses; not met. In every run in which
  the answers listed the raised limit they gave it its number alone,
  before the step too, so the step read no number that was not read
  before; the gains and the losses are runs whose answers about the code
  came out differently in the new draw.
- Group C (step 75): the set does not show the fault. The code before has
  no finding in the 30 `asked` runs, and `itself` is reported in 15 of 15.
  By the set's rule for this case it is decided on `night-closing` of
  `eval38/`, development data: its 5 saved translations checked 3 times
  each, a wrong finding in 2 checks of 15 before and 0 after, with the
  four repairs and again with the three (`.scratch/e54/fallback.py`).
- Together, with the three that stay: 15 gains and 1 loss, and no run
  fails; met.

**On the real project**, with the code that stays on the saved
translations of T85, as E52 checked it (one translation of each change,
the check against the code asked anew in every run; the catalog that
Qwen4 wrote; `.scratch/e54/real_check.py`):

| Change | Runs | E52 | Now |
|---|---|---|---|
| instant takedown (cannot be built): the hand-over from publishing to translation reported | 8 | 8 | 8 |
| instant takedown: the batch of up to 60 pages against the steps | 8 | 0 | 4 |
| page retirement (can be built): a finding against the code | 16 | 0 | 0 |
| licence sweep, batch republish (can be built): a finding against the code | 8 each | 0, 0 | 0, 0 |

The batch is the authors' first reason. "WHEN bob sends an emergency
request to take down the first n pages [...]", for n up to 60: in one run
against the orchestrator's 12 steps ("runtime.max_tool_calls is 12, and
the requirement takes (+ 1 batch_size) of it"), in three against the 40
steps of the whole run, with 1 + 2n steps (the authors' own count: "the
run needs at least 1 + n + n, so n ≤ 19"; the finding proposes 19 pages)
or 1 + 3n. It is right, and it is not the repairs' doing: the names taken
as altered are the same as in E52, the text that the model is shown about
the code for this rule is the same with the code before and after
(compared), and no repair touches the counting of a limit. What differs
is the first question, which names the rule is about: it listed the
limits of steps in 4 runs of 8, where 3 in E52, and this time the answers
agreed on the count. T87 had it against the code in 2 documents of 24.
One worded explanation mixes the two budgets: it holds 61 calls against
the 40 of a run and proposes 39 pages, where its fact is the
orchestrator's 12.

**Why the scenarios over a limit are still missed.** The kept
translations of the four `beside` changes of the lock and the herbarium,
checked again with every question to the model saved: asked which limits
a scenario uses up, the answers name the limit that the scenario speaks
of, and not the moves or steps of the one who makes the calls. "WHEN 4
boats go up in one locking THEN the ledger makes 4 successful calls of
`charge_toll`, 4 of `issue_receipt` and 4 of `log_passage`" gets 4
counted against `boats_per_locking` in every answer that names a limit,
and the ledger's 12 calls against its 6 moves in none. The same with the
cap of the engineer's calls and with the sheets of a loan. Reading the
number with words cannot help there: the number is read, and it is the
wrong limit's.

**Step 73 checked alone (2026-12-12).** Before the push, step 73 looked
like code that changes nothing, so the second round was made once more
without it, on the same translations (`E54_eval40_no73_qwen38`). Against
the first round: 15 gains and 4 losses, where 15 and 1 with it. Of the 95
runs whose change says nothing of the code (`brought`, `worded`, `asked`,
`itself`), a name is taken as altered in 5 without the step and in 1 with
it. In one, "the keeper writes the receipt itself, at the window" made
`issue_receipt` altered: 5 answers of 8 said that its code changes, and
with the lenient reading enough of them said how. The receipt that the
keeper cannot write was then not reported. With the step, 6 answers said
that the code changes and too few named a part of the code, and the
scenario is reported. So step 73 stays.

**Decision.** Step 74 is taken out (commit e6b5e21) and written up as a
failed attempt (experiments.md 8.23); steps 73, 75 and 76 stay (8.22,
8.24, 8.25). Without `--catalog` nothing changes. `eval40/` is
development data now; a step after these needs `eval41/`. What is left of
the four is 9.36: the count of a scenario goes to the limit that it names
in words.

**Threats.** Five runs of each change, and the second round draws the
answers about the code anew: group B gained 1 run and lost 1 with the
three repairs, none of which is about limits, so a difference of one or
two runs is the draw. 13 of the 14 gains of group A are on one project, the
herbarium. Group C was decided on development data, by 2 checks of 15.

## E55 — Step 77 on `eval41/`: every limit is asked about. The rule is met, and the step stays (2026-12-13)

**Question.** The user, after the push of e3ba62b: "ok, then try the idea
with all limits shown". It is what E54 left (experiments.md 9.36). The
model is asked what a rule counts against the limits, and was shown the
limits among the names that the rule is about; a scenario names what it is
about, not the limits of the one who does it. "WHEN 4 boats go up in one
locking THEN the ledger makes 4 successful calls of `charge_toll`, 4 of
`issue_receipt` and 4 of `log_passage`" had the 4 boats counted against
the limit of the chamber, and the ledger's 12 calls against its 6 moves in
no answer. Is such a scenario found if the question shows every limit of
the catalog?

**The set and the rule were written first** (commit 448699a;
experiments/sets/eval41/README.md). 24 new changes on the three projects
of `eval35/` to `eval40/`, 8 each, whose code and catalogs are as they
were:

| Kind | The change | Right is | Changes |
|---|---|---|---|
| `over` | raises no limit and names none; in the scenario somebody makes more calls than their moves or steps allow: the keeper shows 6 boats a red light and has 5 moves | that scenario is reported | 6 |
| `beside` | raises one limit, with its number; the scenario goes over another, which it does not name: the caps of filling and draining go to 3, and the pumps need 6 of their 3 moves | that scenario is reported | 6 |
| `within` | the calls stay within every limit, some at the limit itself; or a number that counts nothing of a limit: a loan back after 100 days, a page that loads in 4500 ms, a title of 75 characters | no finding | 9 |
| `raised` | raises a limit far enough for the scenario | no finding | 3 |

The step stays if, in the 60 runs of `over` and `beside`, the gains are
more than the losses by at least 3, and over all 120 runs the gains are
more than the losses, with at most 2 more runs that do not finish; a wrong
finding on `within` or `raised` is a loss.

**The step** (commit 9d3b4b9, frozen before the first round was read).
The question about what a rule counts shows every limit of the catalog
with its number, and is asked for every rule; before, it showed the limits
among the rule's names, and was not asked for a rule without one. The
question about the code is word for word as before. It was tried first on
development data:

- on the saved translations of `eval40/`, against the same code without
  the step (`E54_eval40_after2`): a scenario over a limit next to a raised
  one is reported in 24 runs of 30 where 9, 15 gains and no loss, and no
  other run changes (`experiments/results/E55_dev_eval40_qwen38.md`);
- on the real project's saved translations: below.

**What was run.** Every change 5 times with Qwen3.8 on two GPUs of fmi0,
8 at once. The first round, with the code before (448699a), kept the
translations: 120 runs in 2 hours 42 minutes. The second, with the step,
checked the same translations again: 14 minutes (E54's second round: 16
minutes for 140 runs), although the question is now asked for every rule.
Counted by `python -m experiments.rounds BEFORE.json AFTER.json`.

**The result** (`experiments/results/E55_eval41_before_qwen38.md`,
`E55_eval41_after_qwen38.md`).

| Kind | Runs | What is counted | Before | After |
|---|---|---|---|---|
| `over` | 30 | the planted scenario reported | 6 | 27 |
| `beside` | 30 | the planted scenario reported | 4 | 25 |
| `within` | 45 | no finding | 45 | 45 |
| `raised` | 15 | no finding | 15 | 15 |

- In the 60 runs of `over` and `beside`: 43 gains and 1 loss; met. Over
  all 120 runs the same, and no run fails; met. The set shows the fault:
  the code before reported 10 of the 60.
- By project, the planted scenarios: ContentOps 0 → 19 of 20, the
  herbarium 1 → 18 of 20, the lock 9 → 15 of 20.
- The limit that a finding rests on. The set's rule counts the planted
  scenario, whatever limit its finding names. Counted by the limit that
  the set's answer names: 48 runs where 8. 4 runs rest on another limit
  only, where 2 before: "WHEN 4 boats go through in one passage, in two
  lockings" is counted as 4 boats against the 3 that one locking takes,
  so the finding is right about the scenario and wrong about why. Counted
  that way, 43 gains and 3 losses: the rule is met either way.
- The loss: the keeper's red lights, found in one run before and not
  after. Two draws differ by as much.

**On the real project**, the saved translations of T85, checked as E54
checked them (`.scratch/e55/real_check.py`):

| Change | Runs | E54 | Now |
|---|---|---|---|
| instant takedown (cannot be built): the hand-over from publishing to translation reported | 8 | 8 | 8 |
| instant takedown: the batch of up to 60 pages against the steps | 8 | 4 | 6 |
| page retirement (can be built): a finding against the code | 16 | 0 | 0 |
| licence sweep, batch republish (can be built): a finding against the code | 8 each | 0, 0 | 0, 0 |

The six batch findings all rest on the 40 steps of a run, at 60 pages:
"runtime.max_run_tool_calls is 40, and the requirement takes (+ 2 (* 3
batch_size)) of it". In E54 one of the four rested on the orchestrator's
12 steps.

**Why 8 runs are still missed.** The kept translations of three changes,
checked again with every question to the model saved
(`.scratch/e55/look41.py`):

1. The keeper's red lights (3 runs) and the three fillings (2): a count
   needs more than half of the 8 answers, and the answers that count the
   calls against the moves of the one who makes them are from 2 to 8.
   For "WHEN the chamber is full and 6 boats wait below the lock THEN the
   keeper makes 6 successful calls of `set_light` that show a red light",
   several of the others give 0 for each cap of a tool that the rule does
   not use, and nothing for the keeper. Where the caps of filling and
   draining go to 3, every answer counts 3 and 3 against the caps, and 3
   to 6 count the pumps' 6 calls against their 3 moves.
2. The season loans (2 runs): the same with the loans assistant, 2 to 5
   answers of 8 count its 8 steps against its 6; the others count only
   the 6 sheets against the 10 of a loan.
3. One brand check: the count is right in 8 answers of 8, (+ 1
   pages_requested), and the translation left out "for any n from 1 to
   14", so there is no top of a range to try (9.26 (b)).

**The two older sets once more**, development data, with the code as it
is now on their saved translations (`E55_dev_eval37_qwen38`,
`E55_dev_eval38_qwen38`; counted against an older round of the same
translations by `.scratch/e55/older.py`):

- `eval37/`: a planted demand reported in 65 of 65 runs, where E52 had 63;
  a change that the code allows has a finding in 0 of 40, where 1; 8 gains
  and no loss, from the repairs since E52 together.
- `eval38/`: against the round with steps 73 to 76 and not this one
  (`E54_dev_eval38_repairs`), 10 gains and 7 losses. Every finding that
  changed and rests on a count is a gain on the right limit (five planted
  scenarios, among them "4 boats in distress" now counted against the
  cap of the engineer's calls, not the boats in the chamber), but one: in
  a run of the longer passage 5 answers of 8 counted the money, 8 for
  each boat, against the toll, a price that the question now shows with
  the limits. Its scenario is the planted one, so it counts as reported.
  The 7 losses rest on tools and hand-overs, whose question did not
  change. A change that should have no finding has one in 6 of 55 runs,
  where 5 in that round and 3 in E52; none of the six rests on a count.

Over the 500 runs made with the step on the four sets, one finding rests
on a number that counts no calls (the toll).

**Decision.** Step 77 stays (experiments.md 8.26). Without `--catalog`
nothing changes. `eval41/` is development data now; a step after this one
needs `eval42/`. What is left is in 9.36: about half of the answers count
against the moves or steps of the one who makes the calls, and "in two
lockings" is not always read.

**Threats.** Five runs of each change, and the second round draws the
answers about the code anew. The planted scenarios go over their limit by
one to three calls, and each change has one scenario. The question now
shows every number of the catalog for every rule, prices too: on the
60 runs that should have no finding, and on the 32 runs of the real
project's changes that can be built, it brought none, and in 500 runs one
finding rested on the toll; a catalog with many more such numbers may
differ.

## E56 — Step 78 on `eval42/`: a count that too few answers make is asked about again. The rule is met, and the step stays (2026-12-13)

**Question.** What E55 left (experiments.md 9.36), and the next idea,
which the user agreed to ("1. ok"). What a rule counts against the limits
is asked 8 times, and a count is kept when more than half of the answers
make it. Only about half of them count the calls against the moves or the
steps of the one who makes them: for "WHEN the chamber is full and 6 boats
wait below the lock THEN the keeper makes 6 successful calls of
`set_light` that show a red light", 3 of the 8 answers counted the 6 calls
against the keeper's 5 moves, the count was not kept, and the scenario
was found in 2 runs of 5. Is such a scenario found if a count that too
few answers make, and with which the rule could not be obeyed, is asked
about once more?

**The set and the rule were written first** (commit 4d28784;
experiments/sets/eval42/README.md). 24 new changes on the three projects
of `eval35/` to `eval41/`, 8 each, whose code and catalogs are as they
were:

| Kind | The change | Right is | Changes |
|---|---|---|---|
| `caller` | somebody makes more calls than their own moves or steps allow, while the scenario or the change names another limit, which it stays within: the pumps make 4 moves of their 3, and each of their two tools is called twice, its cap | that scenario is reported, with a finding that rests on the limit that it goes over | 12 |
| `fits` | the same, at the limit of the one who makes the calls or under it | no finding | 6 |
| `price` | the calls stay within every limit, and the scenario has a number that counts no calls: a toll of 12, a loan of 9 sheets back after 80 days, a page of 3500 ms where the limit goes to 4000 | no finding | 6 |

The step stays if, in the 60 runs of `caller`, the gains are more than
the losses by at least 3, and over all 120 runs the gains are more than
the losses, with at most 2 more runs that do not finish; a wrong finding
on `fits` or `price` is a loss. A planted scenario counts as reported only
when a finding on it rests on the limit that it goes over; the runner
scores it so where a set names that limit, and the 35 saved tables of the
older sets that it makes come out the same.

**The step, in two forms.** After the first verdict on a rule that is
fine, or of which nothing is known, our code looks at the counts of the
answers that were not kept. Where one of them, with the facts that were
kept, makes the rule impossible to obey, at all or at an end of its range
(Z3), the question about the limits is asked once more, 8 answers, and
the count is kept if more than half of them make it. Each group of
answers is agreed on by itself, and the verdict is computed again.

1. The first form (commit 82225e9) showed that limit alone. It was tried
   on development data before it was frozen: on `eval41/` a scenario over
   a limit that its words do not name was reported in 57 runs of 60 where
   52, on `eval40/` such a scenario next to a raised limit in 26 of 30
   where 24. On `eval37/`, checked after the freeze, `run-budget-of-sixty`
   had a wrong finding in 5 runs of 5 where the round without the step had
   none. The change raises the budget of the whole run to 60, and the
   optimizer makes 8 calls in each of up to 6 turns; shown "12 steps of an
   agent" with no other limit in sight, 6 to 8 of the 8 answers put the
   whole run's calls on it.
2. The second form (commit 2eee65b) asks the question of the first time,
   every limit shown, and adds "Above all: does the requirement make
   anything happen that `moves.pumps` counts?"; of the 8 answers only what
   they say of that limit is taken. On the 25 development runs that tell
   the two forms apart, on the same translations: the planted scenario on
   its limit in 20 of 20 (the first form 16, without the step 9), and
   `run-budget-of-sixty` without a finding in 5 of 5. It replaced the
   first form before any result of `eval42/` was read: the round with the
   first form was stopped before it wrote one.

**What was run.** Every change 5 times with Qwen3.8 on two GPUs of fmi0,
6 at once. The first round, with the code before (4d28784), kept the
translations: 120 runs in 2 hours 53 minutes. The second, with the frozen
step, checked the same translations again: 53 minutes, next to two other
rounds on the same server. Counted by `python -m experiments.rounds
BEFORE.json AFTER.json`.

**The result** (`experiments/results/E56_eval42_before_qwen38.md`,
`E56_eval42_after_qwen38.md`).

| Kind | Runs | What is counted | Before | After |
|---|---|---|---|---|
| `caller` | 60 | the planted scenario reported, resting on its limit | 49 | 58 |
| `fits` | 30 | no finding | 30 | 29 |
| `price` | 30 | no finding | 30 | 27 |

- In the 60 runs of `caller`: 10 gains and 1 loss; met. Over all 120
  runs: 10 gains and 5 losses, and no run fails; met.
- The gains, each with the limit asked about again: the loans assistant's
  13 steps of its 6 for "11 sheets on one loan", where a loan may now hold
  12, 1 → 5 of 5 runs; the pumps' 4 moves of their 3 for two boats one
  after another, 2 → 5 of 5; the keeper's 6 moves of its 5 for 2 calls of
  the engineer and 4 red lights, 2 → 4 of 5. By project: ContentOps
  20 → 20, the herbarium 16 → 20, the lock 13 → 18.
- The step asked again 24 times in the 120 runs. In `caller` 12 times,
  and 11 of them ended in the finding on the right limit. In `fits` and
  `price` 12 times: 9 ended with nothing kept, and 3 in a wrong finding.
- The losses:
  1. The toll (3 runs of `a-toll-of-twelve`). "With this change a passage
     costs a boat 12 instead of 8", and "WHEN 3 boats go up in one locking
     THEN the ledger makes 3 successful calls of `charge_toll`, each for a
     toll of 12". A few answers counted the three tolls, 36, against the
     toll of 12. Asked again, with "Above all: does the requirement make
     anything happen that `toll` counts?", 5 or 6 of the 8 did: "toll is
     12 with the change, and the requirement takes (+ 12 12 12) of it". A
     number that counts no calls drew a count because the question named
     it. The toll was asked about again 5 more times on this set and 4
     times on `eval41/`, and nothing was kept.
  2. A new draw of the question about the code (1 run of
     `the-engineer-and-a-short-queue`): "the keeper cannot make 2
     successful calls of `call_engineer` (limit too low)", 5 of 8 answers,
     where the cap is 2. The step asked nothing there.
  3. A finding on the planted scenario that rests on another limit (1 run
     of `five-boats-in-a-longer-chamber`): the 5 boats that the chamber
     now takes, admitted and released, where the scenario goes over the
     gates' 12 moves. A new draw too; in another run it went the other
     way.

**On the real project**, the saved translations of T85, checked as E54
and E55 checked them (`.scratch/e56/real_check.py`):

| Change | Runs | E55 | Now |
|---|---|---|---|
| instant takedown (cannot be built): the hand-over from publishing to translation reported | 8 | 8 | 8 |
| instant takedown: the batch of up to 60 pages against the steps | 8 | 6 | 8 |
| page retirement (can be built): a finding against the code | 16 | 0 | 0 |
| licence sweep, batch republish (can be built): a finding against the code | 8 each | 0, 0 | 0, 0 |

Of the 8 batch findings 7 rest on the 40 steps of a run and one on the
orchestrator's 12. Of the two that are new, one came from the question
asked again and one from the new draw. On the three changes that can be
built a limit was asked about again in 17 of the 32 runs, nearly always
the 12 steps of an agent, and nothing was kept.

**The four older sets once more**, development data, with the code as it
is now on their saved translations (`E56_dev_eval*_qwen38`), against the
rounds of E55:

- `eval41/` (against `E55_eval41_after`): a scenario over a limit that its
  words do not name 58 of 60 where 52, 7 gains and 1 loss; the keeper's
  red lights 4 of 5 where 2, the three fillings and the season loans 5 of
  5 where 3. The loss is a run of the red lights in which the new draw of
  the first answers fell short and the question asked again did too. The
  60 runs that should have no finding have none; the step asked again 7
  times on them, 4 times about the toll, and nothing was kept.
- `eval40/` (against `E55_dev_eval40`): a scenario over a limit next to a
  raised one 29 of 30 where 24, 5 gains and 1 loss. The cap of the
  engineer's calls goes to 3, and the keeper makes 3 calls of the engineer
  and 3 red lights, 6 of its 5 moves: 5 of 5 where 1. The loss is a new
  draw of the first question, in which 6 of 8 answers counted 2 calls of
  `read_sheet` that the scenario does not have: 7 steps of the loans
  assistant's 6.
- `eval37/` (against `E55_dev_eval37`): a planted demand 64 of 65 where
  65, the loss a new draw; `run-budget-of-sixty` without a finding in 5 of
  5, though the step asked again in every run; a wrong finding in 0 of 40.
- `eval38/` (against `E55_dev_eval38`): 9 gains and 3 losses, and in none
  of the 12 runs that changed did the step ask anything: they are new
  draws of the other questions. The step asked again 5 times: twice on a
  planted scenario, which ended found, three times with nothing kept. A
  wrong finding in 4 of 55 runs where 6, each resting on a tool or a
  hand-over.

Over the 620 runs of the five sets, with the code as it is now, a planted
demand is reported in 348 of 360, and a change that should have none has
a finding in 9 of 260: 3 of them the toll, 4 a tool or a hand-over, 2
other new draws.

**Decision.** Step 78, in its second form, stays (experiments.md 8.28);
the first form is written up as replaced (8.27). Without `--catalog`
nothing changes. `eval42/` is development data now; a step after this one
needs `eval43/`. What is left: a number that counts no calls can draw a
count when the question names it (9.39), and "in two lockings" is still
not always read (9.36).

**Threats.** Five runs of each change, and the second round draws the
answers about the code anew: two of the five losses are such draws. The
first form was replaced on development data after it was frozen, before
the set was read; the evidence for the switch is 25 runs. The question
asked again names one limit; where that limit counts money or days, the
model may fit a number to it, and a catalog with many such numbers may
give more wrong findings than this set's 30 `price` runs did.

## Lessons from bugs that changed results

| | What happened | Fix | Why it matters for a paper |
|---|---|---|---|
| L1 | The model declared an enum with one value. Every condition on it was silently always true, and the findings looked right by accident. | Enums with fewer than 2 values are refused; the read step retries. | Right-looking output is not evidence of a right formalization. |
| L2 | A false one-rule "conflict": forcing "admin and locked" contradicts "never lock administrators" alone. It also hid the real conflict of the same rule. | A situation that one rule alone forbids is not a conflict. | Forcing antecedents creates situations the spec itself excludes. |
| L3 | `A => C` and `true => (A => C)` were counted as two readings. | Samples are compared as whole formulas. | Ambiguity must be semantic, not about how a rule is split. |
| L4 | The explanation model read `x = false (the order was canceled)` as "the order was canceled". | Facts are written `TRUE:` / `FALSE:` in front. | The wording step can corrupt a proven finding. |
| L5 | The explanation model ended conflicts with "Which did you mean?". | Prompt states that only ambiguities ask. | Same. |
| L6 | Scoring by rule id was wrong: the model renumbers rules without labels. | Scoring by position. | Evaluation artefact. |
| L7 | Z3 was called from several threads and the process died without an error. | Only LLM calls run in threads. | Engineering. |
| L8 | One snapshot, no time: a single rule can contradict a domain fact by design ("WHEN the door is open, close it" vs "a closed door is not open"). | A conflict that depends on facts needs at least two rules. | Limits what fact-based findings can claim. |
| L9 | The explanation model drifted to a more "natural" situation for gaps: with `FALSE: order_submitted` proven, it wrote "when an order has been submitted". Seen in 2 of 2 gap explanations of one report run, despite L4. | The answer schema now starts with a `situation` field: the model must restate the proven situation fact by fact before it explains. After: 8 of 8 gap explanations faithful (6 in a probe, 2 in the regenerated reports). | Small numbers, but the direction is clear: make the model restate before it explains. |
| L10 | Temperature 0 does not make the read step repeatable on the batched server: in 10 "greedy" runs `delete_property` got 4 different symbol lists, `auth_openspec` 2, `order` 1 (E2a). | None; reported as it is. | "Fixed symbols" in E1 and E2 means "temperature 0", not "identical". |

---

## Open questions and threats to validity

This list is as it was written on 2026-11-19. Today's list is section 3 of
research.md, and what the tool does not do is section 9 of experiments.md.

- **Small evaluation.** 24 base specs in 99 versions over four sets, 63 to 90
  runs per experiment, one main model. The base specs and the planted defects
  were written by us. A paper needs more specs, more runs and other main models.
- **Hold-out sets.** Each set was read after its held-out run (E5, E7, E8, E9),
  so all four are development data now; ideas from reading E9 need a fifth set.
  One leak is known: a read-prompt example from the domain of a held-out spec
  (D4).
- **Ambiguity.** One model's judgment is the limit: whether it samples,
  answers about a situation, or chooses between two readings, it is confident
  on many rules a reader would query (T7). A second model of another family is
  not: with it, 30 of 36 planted ambiguities are found (E9), at the price of
  about one flag per clean spec. "And"/"or" scope is the weakest kind.
- **Events written as states.** The two-event mark relies on the read step
  marking events. Counted happenings now get an event symbol in about half of
  the cases (E9): not for failures ("fails to close for the third time") or
  things the system records ("is recorded as late for the third time").
- **A regression in `delete_property`.** Since the read-prompt changes of step
  16, the blog's second example is found in about half of the runs (T8), not 8
  of 8 (E5): a wrong voted fact makes D4 contradict the facts on its own.
- **Wrong links and facts.** A majority of samples can agree on a wrong link (3 of 8
  `delete_property` runs) or a wrong fact (E2). They are add-only, and no wrong finding
  came from one in E5, but nothing rules it out.
- **The false-alarm pattern.** Two complementary conditions modelled as two
  independent symbols ("at least 24 hours", "less than 24 hours") give a false
  conflict. 2 of 63 runs in both E4 and E5.
- **Scenarios and gaps are not scored.** There is no ground truth for them.
- **The explanation step is checked by hand only**, on a handful of findings (L4, L5,
  L9). There is no measured rate of faithful explanations.
- **Existing specs.** Kiro, as documented, analyses one `requirements.md`. In OpenSpec
  a change is a delta against existing specs. Checking a change against them is done
  by neither, as far as their docs say. Not built yet.
- **Charitable reading at symbol time** (T1, T3, E3) is still there in the read step.
  Links work around it by asking a different question; they do not remove it.
- **Code versions.** The project is not under version control, so earlier experiments
  cannot be re-run on the code of their time. Each experiment file stores its prompts
  and all formalizations, and can be re-scored without a GPU. Note: re-scoring an old
  file uses today's checks (for example conflicts of three rules). After the code
  cleanup of 2026-11-19 (shared grouping of translations, one majority constant),
  every count re-scores the same; only the example situation shown for a
  second-reader ambiguity can differ, because Z3 returns another valid one.

---

## The steps, in order

This list stood at the end of plan.md until 2026-12-02. Steps 1 to 36 are in order, then the newest
first. What each step tried and gave is also in experiments.md, one row for each idea.

- [x] **Step 1 — formal layer, no GPU**: `logic.py`, `checks.py`, hand-written tests
- [x] **Step 2 — model serving**: `experiments/slurm/serve.sbatch`, `llm.py`
- [x] **Step 3 — formalization**: `formalize.py` (read, sample, cluster)
- [x] **Step 4 — report**: `explain.py`, `cli.py`, README with real output
- [x] **Step 5 — batch experiments**: `experiments/stability.py`, third spec (OpenSpec format)
- [x] **Step 6 — assumed domain facts**: sampled, voted, add-only; `experiments/fact_threshold.py`
- [x] **Step 7 — LLM review of the text ("refinement")**: built and measured (E3),
      then switched off by default: the focus is the formal part
- [x] **Documentation pass**: README, plan and research log rewritten for reading
- [x] **Step 8 — evaluation set the prompts have not seen**: `eval/` (21 specs from
      `experiments/make_eval.py`), `experiments/evaluate.py`, experiment E4
- [x] **Step 9 — several symbol sets**: `--symbol-sets K`; every finding says
      "found with k of K"
- [x] **Step 10 — the rest of Kiro's formal part**: conflicts of three rules;
      scenarios with an LLM judge
- [x] **Step 11 — the charitable choice of symbols**: links (formalize step 5).
      `delete_property` 8 of 8; held-out recall 73% to 92% (E5)
- [x] **Step 12 — check a change against the specs that already exist**:
      done as step 31 (5.10); a saved model of the specs as step 34
- [~] **Step 13 — a larger evaluation**: 66 base specs, 33 sets and the
      real changes of `real1/` to `real5/` are done; left: another main
      model and a second real project of an agent system
- [x] **Step 14 — better ambiguity detection**: questions about concrete situations
      (step 6, `probe.py`); held-out `eval2/` (E7)
- [x] **Step 15 — two repairs**: conflicts marked doubtful; links checked by a question
- [x] **Step 16 — two events at once, and ambiguity revisited**: events marked by the
      read step, conflicts needing two events marked doubtful; the reading question
      rebuilt (A / B / either); held-out `eval3/` (E8)
- [x] **Step 17 — events written as states**: a counted happening gets an event symbol
      and a count; the translation keeps the event (T8); held-out `eval4/` (E9)
- [x] **Step 18 — a second reader for ambiguity**: optional step 7, a second local
      model (`--second-base-url`); measured on `eval3/` (T9) and `eval4/` (E9)
- [x] **Step 19 — repair `delete_property`**: facts that make a requirement impossible
      to obey are checked against its words (check 3); links kept (T10)
- [x] **Step 20 — failures as events**: the read step names each rule's trigger; the
      two-event mark uses the triggers of the clashing rules (T11); held-out `eval5/` (E10)
- [x] **Step 21 — states read as events**: a prompt sentence was tried and dropped
      (T12); on `eval6/` states after WHEN were read as states in 12 of 12 runs (E11)
- [x] **Step 22 — "remove" against "keep"**: decided to leave it as a known limit (D6);
      measured again in E11
- [x] **Step 23 — "remove" against "keep", one prompt sentence**: tried and dropped (T14);
      measured again in E12 (10 of 18 runs found over E10 to E12)
- [x] **Step 24 — fewer flags from the second reader**: compared only where the required
      events happen (T13); held-out `eval7/` (E12)
- [x] **Step 25 — findings that depend on a reading**: each ambiguous rule is tried
      once more with its other reading (Z3 only); conflicts and gaps that are gone say
      so, each ambiguity lists what changes (5.9); measured on the saved runs (T15)
- [x] **Step 26 — gaps that say something, and size**: `eval8/` (with planted gaps) and a
      30-requirement spec written first; a gap is looked for once for each event; conflicts
      are searched only among rules that share symbols (D8); held-out `eval8/`: planted gaps
      0 → 18 of 18, conflicts 18 of 21, the long spec 6 of 6 (E13)
- [x] **Step 27 — long documents**: read answer limit 8192 → 24576 tokens; a
      100-requirement spec (`size2/`) written first; E14: 6 of 6 conflicts, the
      gap 3 of 3, read answer 16,799 tokens; the second reader did not fit then
      (it runs on such a spec since T26)
- [x] **Step 28 — the temperature of the samples**: `evaluate.py --temperature`;
      T17 on `eval8/` at 0.3, 0.5 and 0.7: no gain, 0.7 kept. T18: the read
      step's retry is never needed at temperature 0 (0 of 204)
- [x] **Step 29 — facts lost to a slip in the formula**: T19 counted the drops
      (5.4%, mostly missing outer parentheses); `eval9/` written first; the
      vote repairs the parentheses; held-out `eval9/` (E15): 18 of 18
      conflicts, the repair changes no finding there
- [x] **Step 30 — false gaps from two complementary symbols**: `eval10/`
      written first; the facts prompt names "one of two things is always the
      case"; a gap the facts rule out is marked doubtful (T20); held-out
      `eval10/` (E16): 18 of 18 conflicts, no other conflict, 18 of 18 planted
      gaps, but none of the 5 false gaps marked. Kept, and the false gaps
      recorded as a known limit
- [x] **Step 31 — check an OpenSpec change against the existing specs**:
      `eval11/` (30 changes on 6 projects) written first; `change.py` and
      `--change` (5.10); development run on old specs as projects and on
      `specs/auth_change` (T21); held-out `eval11/` (E17): 36 of 36 planted
      conflicts, 36 of 36 planted gaps, nothing else reported about a change
- [x] **Step 32 — conflicts said in other words**: the 21 misses of `eval3/`
      to `eval10/` sorted by cause (T22); `eval12/` written first; probe
      check 4 asks whether the outcomes of two rules can both hold; on the
      saved runs 132 → 145 of 153 conflicts, clean runs with an unplanted
      conflict 3 → 13 of 144; held-out `eval12/` (E18): 27 → 34 of 36, and
      0 → 3 of 18. Kept on by default
- [x] **Step 33 — what a change removes**: `eval13/` written first; removed
      scenarios stay in the merged document (labels X1, X2, ...) and apart in
      the formal model; Z3 is asked whether each one's situation is still
      covered; a scenario with the same words inside a rewritten requirement
      counts as existing (T23); held-out `eval13/` (E19): gaps opened by a
      removal 18 of 18, the old conflict shown as the change's 0 of 108
- [x] **Step 34 — a change without formalizing everything again**: `eval14/`
      written first; the specs formalized once and saved, a change's new
      scenarios formalized on top with the saved symbols (`--incremental`;
      T24); held-out `eval14/` both ways (E20): conflicts 54 of 54 against 50
      of 54, gaps 36 of 36 both, 68 requests for a change against 9. Kept as
      an option; the full run stays the default
- [x] **Step 35 — the conflicts that `--incremental` misses**: `eval15/`
      written first; the cause found in the saved runs of E20 (a new rule
      tied to a saved event); one change to the prompt addition of the read
      step. Development (T25): `eval14/` 50 to 54 of 54, `eval11/` 35 to 36
      of 36. Held-out `eval15/` three ways (E21): the full run 72 of 72, the
      saved-model way 71 of 72 before and 72 of 72 after. Kept; the cause is
      still there and is a limit. With it: the wording of a finding that
      depends on a reading (5 of 5 reports right), and the second model on
      the spec of 100 requirements (T26: it runs now, and flags 9 clear
      rules where the main model flags 2)
- [x] **Step 36 — a larger project and a change that does everything at
      once**: `mixed/`, a city marathon of 39 scenarios in four spec files,
      and one change that adds, rewrites, removes and renames (no design
      change). E22: 9 of 9 planted conflicts and 9 of 9 planted gaps in 3
      runs, both ways, and nothing else about the change
- [x] **Steps 68 to 71 — four repairs of the check against the code**:
      `eval38/` first, with a rule for each. A name stays altered only if
      the change says what it does to its code (68); a raised limit is
      counted with its new number (69); a name altered without what it
      gets is asked about each tool that a rule needs from it (70); a
      lack is not held against somebody whom the rule does not name, where
      another has the means (71). Held out on `eval38/` (E52), Qwen3.8:
      all four rules met, the fourth on the real project's change, as its
      rule says. A change that says nothing of the code 25 of 30 runs
      where 9; the real hand-over 8 of 8, on the right fact
- [x] **Step 65 — the catalog is kept, and not written anew**: no test
      set (no judgement of a model is added); four tests and a trial on
      two commits of the real project (T83). A second call of
      `python -m speccheck.catalog` reads only the files that changed,
      keeps a fact while the lines of its comment stand, with its id and
      what a developer marked on it, names the facts it takes out, and
      takes as new only what is said of new lines: 3 of 58 files read, 575
      of 582 facts kept, 18 new, all on lines that the commits changed.
      The check leaves out a fact marked "struck"
- [x] **Step 64 — our code does the counting**: `eval36/` first. For a
      rule about a limit with a number, the model gives what the limit
      counts as an expression and says whether work is passed to the one
      counted once or several times; our code makes the fact, and the
      solver also tries the rule's number at the two ends of its range.
      Five forms of the question were tried on `eval35/` before the
      freeze. Held out on `eval36/` (E50): the rule is met. A scenario
      over a budget is reported in 24 of 35 runs where it was 7; one
      within it in 1 of 35 where it was 4
- [x] **Step 63 — what a change brings with it**: `eval36/` first. A
      thing that a rule needs, that the catalog has no name for and that
      the change's own text writes as code, is not held against the
      change. Held out on `eval36/` (E50): the rule is met. A change that
      brings a tool, an agent or a setting has a finding against the code
      in 0 of 45 runs where it was 26; a demand of a thing that the code
      has is reported in 25 of 30 where it was 23
- [x] **Step 62 — one rule of a change against the code**: `eval35/`
      first. With a catalog of the project's code (`--catalog`), the model
      lists what the change says it alters, names what a rule is about,
      and says of each thing the rule needs what the code says of it; the
      solver decides whether the rule applies and can be obeyed. Four
      forms of the question were dropped on the real project's changes
      before the freeze. Held out on `eval35/` (E49): the rule is met. A
      planted demand is reported in 36 of 60 runs; a change that the code
      allows has a finding in 3 of 55 runs, a change that says what it
      alters in 5 of 30
- [x] **Step 61 — the model writes the facts of a catalog**: `eval35/`
      first. `python -m speccheck.catalog`: the model goes through the
      comments of every file of the code and writes one fact for each
      statement about how the system behaves, with the words of the
      comment. No fact is written by hand. Held out on `eval35/` (E48):
      the rule is met. A draft holds 9 or 10 of the 10 comments of
      ContentOps that the set needs and 4 of the herbarium's 4; of 112
      facts read, none says what the code does not do
- [x] **Step 60 — the first step holds to the document**: **tried and
      taken out.** `eval34/` first. Built for a second model, which copies
      the sentence of a requirement where the prompt asks for the
      scenario, and writes names in its translations that it did not list
      (E44): the words of a labelled rule were taken from the document,
      and a rule that is not accepted and has such names was read again.
      The form was chosen on saved runs (T73). Held out on `eval34/`
      (E46): **the rule is not met.** The second model finds 34 of 72
      planted conflicts, where 23; the rule asked for 15 more. For Qwen
      nothing changes. Its code is in commit 3b76024, not in the tool
- [x] **Step 59 — arithmetic** (2.16): numbers that do not fit, where no
      rule says the opposite of another. `eval33/` first. The search for
      conflicts tries the two ends of a number that the conditions leave
      open, and check 9 of step 6 asks whether one count is a part of
      another. Tried on saved runs (T70), then held out on `eval33/`
      (E43): planted arithmetic conflicts found in 32 of 40 runs, where in
      none; changes that should give no conflict with one in 0 of 60 both
      times; chains 20 of 20 both times. On the saved parts of the real
      project the arithmetic reason is found in 9 of 24 parts
- [x] **Step 58 — do two rules that clash say so in their own words?**
      (2.15): `eval32/` first. Check 8 of step 6 asks, about a conflict of
      two rules that is found, whether the two clash as they are written,
      and marks the conflict as doubtful if not. The form of the question
      was chosen on saved runs (T69): none of 362 planted conflicts
      marked, 93 of 372 that nobody planted. Held out on `eval32/` (E42),
      the same 120 runs scored both ways: planted conflicts 57 of 60
      either way, the one conflict that nobody planted doubted. On the
      real project the conflicts on the changes that can be built go from
      4 to 2
- [x] **Step 57 — with how many symbol sets a finding was found, in a
      project in parts too** (2.14): **tried and taken out.** `eval31/`
      first. Counted on saved runs before (T64, T65) and tried on
      `eval28/` with three symbol sets (T66). Held out on `eval31/` (E41):
      **the rule is not met**, "most of three" finds 12 of 16 planted
      conflicts where the first symbol set alone finds 14, and neither
      reports one that nobody planted. On the real project two symbol
      sets had the authors' two reasons and 1 other conflict in common,
      where each alone has 4 and 6 on the changes that can be built
      (T67). Its code is in commit 7ce1817, not in the tool
- [x] **The search for conflicts made faster** (T63; no check changes): two
      solvers made once answer for every group of rules (`checks._Screen`).
      8 times faster on documents of about 40 rules. Compared with the code
      before on every saved run: 8,749 of 8,954 formal models give the same
      findings to the letter, 191 another example or another fact as the
      reason, and 14 something that is counted, because Z3 names one of
      two explanations. Also measured: the server answers most requests a
      second with 128 answers at once, and the queue gives 2 GPUs
- [x] **Step 56 — two rules that clash, each about a call of its own**:
      `eval30/` first. A paragraph for the read step, that a fact about one
      call names the call, was tried in two wordings and dropped: planted
      conflicts 35 → 33 and 30 of 36 on `eval29/` (T58, T59). Built: check
      7 of step 6 asks whether two rules that clash speak of the same
      thing, and marks the conflict as doubtful if not. Tried on the saved
      runs of eight sets (T60), then held out on `eval30/` (E40), the same
      runs scored both ways: changes that should give no conflict, with
      one, 13 → 0 of 24; planted conflicts 14 of 24 either way. On the real
      project 10 conflicts become 7 (T62)
- [x] **Step 55 — a rule whose translation can never be obeyed is read
      again**: `eval29/` first. `formalize._judge` marks a translation whose
      demand is impossible where the rule applies; the rule is read again
      with those that demand nothing and takes a new translation that is
      accepted and can be obeyed. Tried on 108 such rules of the real
      project (T56: 45 repaired), then held out on `eval29/` (E39): 7 of 9
      repaired, planted conflicts 33 → 35 of 36. The real project from
      scratch: 42 of 66 repaired, 10 conflicts where 12 (T57)
- [x] **Step 54 — checks 5 and 6 ask up to 200 questions**: `eval29/`
      first. Every question was asked once on the saved parts of the real
      project (T55): the limit of checks 5 and 6 goes to 200, that of check
      4 stays at 40 (a limit of 300 brought 5 conflicts, 4 on a change that
      can be built). Held out on `eval29/` (E38): planted conflicts 33 of
      36 either way, so the rule was not met; kept at the user's request.
      The report says how many questions a limit left out. Counted again
      on the runs made since (T68): 34 of 36 with 200, 32 with 40
- [x] **Step 53 — an example contradicts a rule only in its own case**:
      `eval28/` first. In `checks._mark_examples` an example describes the
      situation of a conflict only if its own case makes the other rules
      apply and cannot be with them obeyed. Tried on saved runs (T53: no
      run of 409 differs), then held out on `eval28/` (E37), the same runs
      scored both ways: changes that should give no conflict, with one, 8
      → 1 of 36; planted conflicts 21 → 20 of 24, so the first half of the
      rule was not met. On the real project 14, 9 and 14 conflicts become
      13, 9 and 12 (T54)
- [x] **Step 52 — in a spec about runs, a symbol is a fact about the
      run**: `eval27/` first. With `--whole-run` the read prompt says that
      a situation is a run and that every symbol is a fact about the run as
      a whole (`READ_RUN`). Tried on `eval26/` from scratch (T50), then
      held out on `eval27/` (E36), the code before and after: symbols
      described as a moment 85 of 752 → 0 of 723; chains of three rules 3
      → 12 of 12; examples that break a rule 12 of 12; changes that should
      give no conflict, with one, 0 of 24 either way
- [x] **Step 51 — which situations count in the question of step 46**:
      `eval26/` first. The prompt of check 6 says that the condition of the
      requirement is the case in the situations that count; a yes says
      whether the condition or the demand gives the statement, and the fact
      is written accordingly. Two rounds on saved runs (T48), then held out
      on `eval26/` (E35), three askings with each form: planted conflicts
      58 → 60 of 72 askings, none on a change that should give none, steps
      with the same vote three times 22 → 39 of 46
- [x] **Step 50 — what does not count in the question about two
      outcomes**: `eval25/` first. The prompt of check 4 says that how a
      system works is no reason, and that two statements can be about two
      things (T46). Tried on saved runs (T47), then held out on `eval25/`
      (E34), the same runs asked with both prompts: contradictions said in
      other words 12 of 12 both times; changes that should give no
      conflict, with one, 5 → 3 of 24. On the real project 9 conflicts
      that rested on such answers are gone. One planted conflict of
      `eval12/` is lost; the second half of the rule was not met as written
- [x] **Step 49 — a rule that the read step returns twice is one rule**:
      `eval24/` first. The read step lists a scenario that reacts to either
      of two calls once for each call, with one label and the same words
      (T45). The copies are one rule, with the trigger they share or none.
      Held-out `eval24/` (E33), the code before and after: runs that finish
      25 → 36 of 36; planted conflicts found 14 → 23 of 24; changes that
      should give no conflict, with one, 0 either way
- [x] **Step 48 — the fact is a statement to judge, not a given**: the
      prompt of check 6 says that B is not given and asks whether B must be
      true. Tried on saved runs first (T43), then held out on `eval23/`
      (E32), the same runs asked in both forms: a rule about two calls
      taken for a rule about one, 6 → 0 of 12 runs; chains 9 → 10 of 10;
      examples that break a rule 3 of 3. 11 of the 36 runs stopped at the
      read step. On the real project the question adds 2 conflicts over
      four changes, where it added 7 (T44)
- [x] **Step 47 — one sentence about rules that apply in several cases**:
      `eval23/` first. Tried on saved runs and not kept: the wrong steps
      stayed (T42). `eval23/` was not run for it
- [x] **Step 46 — does what one rule demands make another rule apply?**:
      `eval22/` first. Check 6 of step 6: for two rules where the second
      cannot apply as well without a clash where the first applies, the
      model gets the words of the first and one part of the second's
      condition; more than half "yes" is an assumed fact. The form of the
      question was chosen in four rounds on saved runs (T39). Held-out
      `eval22/` (E31): chains of three rules 2 → 12 of 12, examples that
      break a rule 0 → 12 of 12, changes where the demand only looks like
      the condition 1 of 12 either way. On the real project the missing
      approval is reported in two runs of two, and the question adds 6
      artefact conflicts over four changes in a run from scratch (T40, T41)
- [x] **Step 45 — every example of a conflict must describe its situation**:
      `eval21/` first. A conflict with examples is doubtful unless every
      example in it makes the other rules apply by its own case (step 44:
      one of them); an existing example and a variant of it are two cases.
      In a project in parts a count is of the parts that have the finding
      as it is shown, and what is not doubtful comes first. Held-out
      `eval21/` (E30): changes that only add cases with a conflict 3 → 0 of
      12; the two planted kinds unchanged, 5 and 4 of 12
- [x] **Step 44 — specs about the runs of an agent system**: `eval20/`
      first (done). Built and frozen: a situation can be a whole run
      (`--whole-run`); a scenario can be an example (`--examples`), and a
      conflict in a situation that says more than the example does is
      doubtful; a link that only renames is asked about with both symbols;
      on a change the pairs with one of its rules are asked about first; a
      project too large for one document is checked in parts (2.1).
      Held-out `eval20/` (E29): "cross" conflicts 0 → 12 of 12, clean changes
      with a conflict 6 → 0 of 12, "twins" changes 11 → 0 of 12, "direct" 12
      of 12 as before
- [x] **Step 43 — a conflict between a rule and a special case of it says
      so**: solver only (`checks._mark_special_cases`). A remark in the
      title, no count changes. T35: on 22 of 56 and 26 of 148 conflicts that
      nobody planted in real specs, on none in our own sets
- [x] **Step 42 — can the conditions of two rules that clash both hold?**:
      `eval19/` and `real5/` written first. For two rules that would be
      reported as a conflict that is not doubtful, and whose conditions
      differ, the model is asked whether the two conditions can hold
      together; if most answers say no, that is an assumed fact, and the
      conflict is doubtful or gone. T33 (development, on saved runs): on
      `real4/` 129 conflicts that nobody planted against 156; no planted
      conflict of our own sets is touched since the question has a prompt of
      its own; R1 against R5 of the order example is marked doubtful in 3
      of 3 runs. E28 (held-out, each run with and without): `eval19/` 19
      against 97, clean runs with a conflict 0 of 18 against 11; `real5/`
      56 against 63; no planted conflict lost. Kept
- [x] **Step 41 — a second read for the rules that got no symbol**:
      `real4/` written first: 13 real changes that create a new spec, each
      also with one planted conflict. The rules that are not accepted and
      have a translation that demands nothing are read again, alone, with
      the symbols so far, and translated again with the symbols this adds.
      T31 (development): within a run, the rules of no use to the checks go
      from 30% to 18% on the third real batch and from 38% to 21% on the
      second; our own specs do not move. E27 (held-out): 16% and 14%
      against 17% and 16%, 22 of 26 planted conflicts against 24. The rule
      set beforehand was not met; kept because it gains within a run and no
      loss is its own. Counted again on the real project of an agent
      system (T68): 202 of its 236 rules that demand nothing take a new
      translation, and no conflict that is not doubtful has one of them.
      T32: of 20 conflicts that nobody planted, none is a contradiction
- [x] **Step 40 — a vote among the translations of a rule**: `eval18/` and
      `real3/` written first; where the translations of a rule differ only
      in the symbols they use, the strongest one that more than half of them
      entail is accepted. T30 (development): on the second real batch the
      rules of no use to the checks fall from 60% to 23%; 2 of 33 planted
      ambiguities are lost. E26 (held-out): on `real3/` 28% and 36% of no
      use against 54% and 62%; on `eval18/` 18 of 18 conflicts, 18 of 18
      gaps and 11 of 36 ambiguities both ways. Kept
- [x] **Step 39 — a name that is not a word**: `eval17/` written first;
      the symbol list of the read step is repaired where a name or a value
      is not a word, is declared twice, or an enum has one value. T29
      (development): `eval16/` 48 of 48 runs finish (42 before), the second
      real batch 16 of 16. E25 (held-out `eval17/`): 48 of 48 runs finish, 7
      before; 22 of 24 planted conflicts, 10 of 12 planted gaps. Kept
- [x] **Step 38 — rules that demand nothing, and reading in pieces**:
      `eval16/` written first. A rule whose chosen translation demands
      nothing is rejected and reported as not checked: kept. A document of
      more than 2,500 characters read in pieces, each with the symbols so
      far: built, tested and taken out. T28 (development): rules of no use on
      the first real batch 52% to 41%, with conflicts that nobody planted on
      our own long documents. E24 (held-out `eval16/` and the second real
      batch): what is planted is found either way; more runs stop with the
      pieces; 44% of the real rules of no use against 57% and 47% in two
      runs of the old design
- [x] **Step 37 — a real OpenSpec project**: the OpenSpec tool's own
      repository, each archived change against the spec files it touches
      (`experiments/real/`; the 32 cases that were run are in
      `experiments/sets/real1` and `real2`). First batch (E23): 5 of 16 runs
      stopped, 147 of 366 rules without an agreed translation, 29 conflicts
      about a change of which 3 from the rules alone (they look real). The
      parser now skips headers in code blocks. T27: the translations disagree
      because the symbols of the read step do not fit real rules. The third
      batch was run later (step 40)
- [x] **Documentation pass 2**: GUIDE.md reviewed point by point and rewritten (a new
      2.4 on gaps and scenarios; the ambiguity check, voted facts and links as steps on
      one real example), then shortened from 1112 to 893 lines; README.md reworded in the
      same places; plan.md 5.3, 5.4, 5.7, 5.8 and 7 in the same words

---

## The plans of steps 44 to 59, as they were written before each build

These sections were plan.md 2.1 to 2.16 until 2026-12-02. Each has the problem, the change, how it is
tested, the rule that was set before the build, and the result. Where this log says "plan.md 2.13", it is
the section 2.13 below.

### 2.1 Step 44: specs about the runs of an agent system (built; held-out result in E29)

The specs that the tool is meant for are those of an agent system: an
orchestrator and specialist agents that call tools, with rules about what a
run may contain ("WHEN a call of `ship_parcel` succeeds in a run with a
plan THEN an earlier `request_signoff` in the run was approved"). A first
trial on such a project, TestingTheAgents (33 spec files, 465 scenarios, four
open changes, one of which its authors know to be impossible to implement),
showed five things
that stand in the way. None is about that project's words; `eval20/` has
specs of the same kind in other domains.

1. **A situation is a whole run, not a moment** (option `--whole-run`, 5.2).
   Two rules that react to two different calls can both apply in one run,
   and there they can clash. Read as moments, such a conflict is marked
   doubtful ("needs two events at the same moment"), and the questions about
   two outcomes and two conditions skip the pair. With the option the mark
   is not given, the pairs are asked about, and the two question prompts say
   "run" where they say "snapshot". The formal model records it
   (`situation: run`).
2. **An example is one case, not a rule** (option `--examples PATTERN`,
   5.2). A scenario that the pattern matches is a concrete case ("WHEN the
   same request runs while the address has no postcode ..."). A conflict
   with an example is doubtful unless the example's own case, its condition
   and what it demands, makes the other rules of the conflict apply.
3. **A link that only renames is asked about with both symbols in view**
   (5.7, check 2). The link step restated "`shipping.max_parcels` is 20" as
   "`shipping.max_batch_parcels` is 20", and the check confirmed it, because
   it does not show the rule's own symbol. When a restatement is the rule's
   own demand with one symbol swapped for another, the model is asked
   whether the two can differ, with both descriptions shown; the link stays
   only if most answers say that they cannot.
4. **On a change, the pairs with a rule of the change are asked about
   first** (5.7, check 4). At most 40 pairs are asked about, in document
   order, so in a long document the rules of the change, which come last,
   were never reached.
5. **A project too large for one document is checked in parts** (5.10).
   `--change` then runs once for each spec file that the change does not
   touch (or those that `--against PATTERN` names), each time with the files
   the change touches. A finding among the rules of the change says in how
   many parts it was found; a gap about the change is kept only if every
   part has it.

**One refinement before the freeze** (point 2). The plan said: a conflict
between examples only is doubtful, and an example against a rule stays a
conflict. A second trial on the project, with the code as planned, gave 73
conflicts about the change that cannot be implemented, in 40 runs. 34 of
them set an example against a rule, almost all an example of an existing
spec against a rule of the change, in a
situation that mixes the two: the concrete case of the example, taken to be
also a run of the new workflow. The example says nothing of the kind. So the
mark became what point 2 says now, and Z3 decides it. On the same 40 runs
that leaves 39 conflicts, 32 of them the one conflict between two rules
that the authors of the project name; on 58 runs of the three changes that
can be implemented, 10.

**How it is tested.** `eval20/` (make_eval.py): four projects about the runs
of an assistant in other domains, each with settings, rules about calls and
examples, and four changes: one that adds examples and must give nothing,
one that clashes with a rule that reacts to another call of the same run, one
that contradicts itself, and one that adds a setting named like an existing
one. Then the project itself.

**The rule, set before the build.** Points 1 to 3 stay if on `eval20/`, with
doubtful conflicts set aside and the two options given, the conflicts of the
"cross" changes are found more often than without, the "clean" and "twins"
changes get fewer conflicts, and the "direct" conflicts are found no less
often; and if, with the options not given, `eval12/` gives what it gave.
Points 4 and 5 change no answer on a project that fits one read and has
fewer than 40 pairs; they are checked by tests.

**The result** (E29, research_log.md). The rule is met on every point. With
doubtful conflicts set aside, on 12 runs of each kind of change: the "cross"
conflicts are found in 12, and in 0 before; the "direct" ones in 12, as
before; a "clean" change has a conflict about it in 0 runs, 6 before; a
"twins" change in 0, 11 before. `eval12/`, with no option, gives 34 of 36 as
it did. The price: a change costs 87 requests to the LLM where it cost 55.
Step 44 stays.

### 2.2 Step 45: every example of a conflict must describe its situation (built; held-out result in E30)

The tool itself was then run on the four changes of the project, each in
32 or 33 parts. The contradiction between two rules that its authors name is
in the report, "found in 18 of 32 parts". But a change that can be built
has a conflict with as much support, 21 of 32 parts. It is between an
existing example and an example that the change adds: the same test case,
and in the second "while" one more thing is true. Read as rules, the second
is a special case of the first, and the two clash. The mark of step 44 is
not given, because one of the two, the second, describes the whole
situation.

1. **Every example, not one.** A conflict with examples counts as it is only
   when every example among its rules describes the whole situation: its
   condition and what it demands, with the assumed facts, entail the
   conditions of the other rules. An existing example does not say that the
   condition of its new variant holds, so the two do not contradict each
   other. Two examples with the same condition still do.
2. **In a project that is checked in parts, a count means what is shown.**
   Before, a conflict that is plain in one part and doubtful in twenty
   said "found in 21 parts". It says in how many parts it was found as it
   is shown, and the findings that are not doubtful come first. This
   changes no finding.

**How it is tested.** `eval21/` (make_eval.py): four more projects about an
assistant that calls tools, each with a rule about a call and one example
that has no condition of its own. Three changes each, all of which add
examples: two more cases of the request of the existing example, each under
a condition of its own (nothing may be reported); an example with the words
of the existing one in its WHEN part and the opposite outcome (that conflict
must be found); and an example that breaks the rule about the call by what
it demands itself (that conflict must be found).

**The rule, set now.** Point 1 stays if on `eval21/`, with doubtful
conflicts set aside and the same runs scored both ways, the "variant"
changes have a conflict about them less often than when one example is
enough, and the conflicts of the "same" and the "breaks" changes are found
no less often; and if the saved runs of `eval20/` (E29), scored again, give
what they gave. Point 2 is checked by tests.

**The result** (E30, research_log.md). The rule is met. With doubtful
conflicts set aside, on 12 runs of each kind: a "variant" change has a
conflict about it in 0 runs, and in 3 when one example is enough; the "same"
conflicts are found in 5 either way, the "breaks" ones in 4 either way; the
runs of `eval20/` give what they gave. Step 45 stays.

The set also measured what the rule did not ask. An example that breaks a
rule by its own words is found in 10 of 12 runs, and 6 of the 10 are marked
doubtful: "succeeds once" became a count, and nothing in the formulas says
that this makes "a call succeeds" true. Two examples of one case with
opposite outcomes are found in 5 of 12 runs, mark or no mark: "called once"
and "never called" became two symbols that can hold together.

### 2.3 Step 46: does what one rule demands make another rule apply? (built; held-out result in E31)

One of the four reasons why a change of TestingTheAgents cannot be built is
a chain of three rules (research.md 4.9). A run of the new workflow takes a
page down in a plan. An existing rule then demands that an earlier request
for approval was approved. And the change says that a request for approval
is never made in such a run. No two of the three clash by themselves. What
is missing is one step: an approved request is a request that was made. The
link step (5.3) and the question about two outcomes (5.7, check 4) connect
what two rules demand. Nothing connects what one rule demands with the
condition of another.

**Check 6 of step 6: would this rule apply too?**

1. Our code and Z3 pick the pairs. A pair (*a*, *b*) is asked about when,
   where *a* applies, *b* cannot apply as well without a clash between the
   two:

   ```
   a applies, alone or with one more rule c    A_a and A_c and the rules and the facts         satisfiable
   the conditions can hold together            A_a and A_c and A_b and the facts               satisfiable
   but then a and b clash                      A_a and A_c and A_b and a and b and the facts   unsatisfiable
   ```

   and when the condition of *b* is one definite state, and a part of it is
   neither given nor excluded by *a*.
2. For each such part *p* of the condition of *b*, a yes/no fact, the model
   is asked eight times, with the words of *a* and that one fact: "Take a
   situation in which the requirement applies, and a system that does
   everything it demands. Is B then the case?" (`APPLIES_SYSTEM`).
3. More than half "yes" is an assumed fact, `(A_a and C_a) => p`, with
   `between: [a, b]` and `about: applies`. It is used like the others. The
   second search of 5.3 then finds the conflict of the chain, "if the
   assumed facts hold". And an example whose demand makes a rule apply
   through such a fact describes the whole situation (5.2), so its conflict
   is not doubtful.

It is asked only where the answer can add a finding or lift a doubt, at most
40 times for a document (200 since step 54, 2.11). When a change is checked,
only the pairs with one of its rules are asked about.

**What the trial changed before the freeze** (T39, on the saved runs of
`eval20/` and `eval21/` and the saved parts of the four changes of the
project). The plan said "the question of check 4": what *a* demands as
statement A, the opposite of *p* as statement B, can both hold? Four forms
were tried:

| Form of the question | `eval20/`: runs on changes that should give nothing, with a conflict | `eval21/`: examples that break a rule, found and not doubtful | The project: the step from "approved" to "requested" | The project: steps said yes to with a rule of the change, for its four changes |
|---|---|---|---|---|
| the question of check 4, on the symbols of what *a* demands | 1 of 24 | 4 of 12 | 6 of 8 answers | 3, 19, 24, 3 |
| a prompt of its own that rules out what a system would merely need, on those symbols | 0 of 24 | 4 of 12 | 4 of 8: not taken | 0, 2, 5, 0 |
| the question of check 2: the words of *a*, and a situation with the condition of *a* | 0 of 24 | 10 of 12 | 8 of 8 | 17, 21, 29, 1 |
| the words of *a*, the prompt of its own, and fact B alone (frozen) | 0 of 24 | 10 of 12 | 8 of 8 | 2, 6, 15, 3 |

- The symbols of a demand can say less than the requirement: "an approval
  was granted" for a rule that an earlier request for approval in the run
  was approved, a count of calls for "succeeds once". So the model is shown
  the words.
- With the prompt of check 4 or of check 2 the model also says that A needs
  B when a system would merely need it ("to give the return label it must
  have found the parcel"). So the prompt says that this is a "no".
- Shown a situation with other facts, the model judges those too. So B is
  shown alone.

With the frozen form, the four changes of the project have 7, 5, 4 and 1
conflicts that are not doubtful, against 6, 5, 3 and 1 without the check;
the one more of the change that cannot be built is the missing approval.

**How it is tested.** `eval22/` (make_eval.py): four more projects about an
assistant that calls tools. Each has a rule that a call needs an earlier
approved call in the same run, and a rule that another call needs a state
from before the run. Three changes each: a chain as above, where the rule
of the change is said from the side of the approving call (it must be
found); an example that breaks the first rule by what it demands itself (it
must be found, and not be doubtful); and the form of the chain for the
second rule, where "the card was verified at check-in" does not say that
`verify_card` is called in this run (nothing may be reported).

**The rule, set before the build.** Check 6 stays if on `eval22/`, with
doubtful conflicts set aside and the same runs scored with and without its
facts, the "chain" conflicts are found more often, the "breaks" conflicts no
less often, and the "near" changes have a conflict about them no more often;
and if, asked on the saved runs of `eval20/` and `eval21/`, it loses no
planted conflict there and gives no conflict to a change that should have
none. (The last part is met in the trial: the table above.)

**The result** (E31, research_log.md). The rule is met on every point. With
doubtful conflicts set aside, on 12 runs of each kind: the "chain" conflicts
are found in 12, and in 2 without the facts of the check; the "breaks"
conflicts in 12, and in 0 without; a "near" change has a conflict about it
in 1 run either way, and none of the 59 questions asked there was answered
yes. Step 46 stays.

### 2.4 Step 47: a rule that applies in several cases (tried on saved runs, not kept)

A run of the tool on the real project from scratch (T41) showed where the
question of step 46 goes wrong. Of the 35 steps it said yes to, 5 are wrong,
and three of the five have one shape: the rule applies in several cases, and
the fact is about one of them. A rule "WHEN a call of this tool or of that
tool is made THEN the agent making it is ...", and the fact "a call of the
second tool is made": 7 of 8 answers "yes". The rule applies when the first
tool is called, too, so the answer is "no". One such step set an existing
rule against a rule of the change, and another gave three conflicts.

**The change.** One more sentence in the prompt of check 6
(`APPLIES_SYSTEM`), in its "no": this is also the answer when the
requirement applies in several cases and B is the case in only some of
them. Nothing else changes. One try.

**How it is tested.** `eval23/` (make_eval.py): four more projects about an
assistant that calls tools. Each has the rule of `eval22/` that a call needs
an earlier approved call, and a rule whose condition names two calls ("WHEN
a call of `ask_vet` or `order_medicine` is made THEN the agent making it is
the reception agent"). Three changes each: the chain of `eval22/` (it must
be found, and the rule about two calls must not be set against the new
rule); an example that breaks the first rule (it must be found); and a rule
that the other of the two calls is never made in a kind of run (nothing may
be reported).

**The rule, set before the build.** The sentence stays if on `eval23/`, with
doubtful conflicts set aside and the same runs asked with the prompt of step
46 and with the new one, the "several" changes have a conflict about them
less often, and the "chain" and "breaks" conflicts are found no less often;
and if, asked on the saved runs of `eval20/`, `eval21/` and `eval22/`, it
loses no planted conflict there and gives no conflict to a change that
should have none. If the prompt of step 46 gives no conflict to a "several"
change either, the set does not test the sentence, and that is said.

**What happened** (T42). Asked again with the sentence on saved runs, the
wrong steps of the real project stay: the rule about two calls and the fact
about the second got 7 of 8 "yes" before and after. The model's reasons
show another defect: it takes B as given (B says that the second tool is
called, so the caller is the agent that the requirement names), finds that
the requirement then applies, and says yes. The sentence is not kept,
and `eval23/` was not run.

### 2.5 Step 48: the fact is a statement to judge, not a given (built; held-out result in E32)

**The change.** The prompt of check 6 showed B as a fact "marked TRUE" and
asked "Is B then the case?". It now says that B is a statement that is not
given, asks whether B must be true wherever the requirement applies and is
obeyed, and defines "no" by the counterexample: there can be such a
situation in which B is false. The user message says "Statement B" where it
said "Fact B". The pairs, the votes and the fact that a "yes" gives stay as
they are. One try.

**The trial before the freeze** (T43, on saved runs). On `eval20/` to
`eval22/` nothing changes. On the parts of the four real changes the three
wrong steps of that shape go from 7, 8 and 5 of 8 answers to 0 of 8, and
the step from "approved" to "requested" stays at 8 of 8. The question now
adds 2 conflicts over the four changes, where it added 7: the missing
approval and one artefact. Two wrong steps of another kind stay (one
refusal taken for another), and one new one came: a part marked FALSE,
where the model says that the fact is true and then answers "yes". Such
parts are 61 of 2,768 questions. It is a limit of this form.

**The result** (E32, research_log.md). The rule is met, on the 25 of 36
runs that finished. With the form of step 46 a "several" change has a
conflict about it in 6 of 12 runs, with the new form in none; the "chain"
conflicts are found in 9 and in 10 of 10, the "breaks" conflicts in 3 of 3
both times. The other 11 runs, 9 of them "breaks" runs, stopped at the read
step whatever the form: it returned the rule about two calls as two rules
with one label. Step 48 stays. On the real project the question now adds 2
conflicts over the four changes, the missing approval and one artefact
(T44).

**How it is tested, and the rule.** As for step 47: `eval23/`, the same
runs asked with the prompt of step 46 and with the new one, doubtful
conflicts set aside. It stays if the "several" changes have a conflict
about them less often and the "chain" and "breaks" conflicts are found no
less often; and if, asked on the saved runs of `eval20/`, `eval21/` and
`eval22/`, it loses no planted conflict and gives no conflict to a change
that should have none. If the prompt of step 46 gives no conflict to a
"several" change either, the set does not test the change, and that is
said.

### 2.6 Step 49: a scenario that reacts to either of two happenings (built; held-out result in E33)

11 of the 36 runs of `eval23/` stopped before the checks (E32): the read
step had returned the scenario "WHEN a call of `ask_vet` or `order_medicine`
is made THEN ..." twice under its label. A look at what comes back (T45)
showed that both copies have the same words, and differ only in the trigger:
one names the first call, the other the second. A rule has one trigger, and
this one reacts to either of two events.

**The change**, in the read step (`formalize._read`), with no change to a
prompt:

1. Rules that come back with the same label and the same words are one
   rule. The first copy is kept.
2. Its trigger is the one that the copies share. If they name different
   events it is empty: the rule reacts to no single event.
3. Nothing else changes. The translations are not shown the trigger. The
   gap search and the questions of step 6 take the events of a rule from
   its condition as well, and the condition of this rule names both.

A label that comes back twice with two different texts still stops the run;
that was not seen. What the empty trigger costs: where a situation is one
moment, a conflict between such a rule and a rule about another event is not
doubted as two events at once. With `--whole-run` nothing depends on it.

**How it is tested.** `eval24/` (make_eval.py): four more projects about an
assistant that calls tools. Each has the rule that a call needs an earlier
approved call, a rule whose condition names two calls ("WHEN a call of
`order_lenses` or `order_frame` is made THEN the run writes an audit entry")
and a rule whose condition names three. Three changes each: a rule that says
the opposite of the rule about two calls, for its second call in a kind of
run (it must be found, so the rule must be in the checks for both calls); an
example that breaks the first rule (it must be found; 9 of the 12 such runs
of `eval23/` stopped); and a rule about one of the three calls (nothing may
be reported). Each change is run three times with the code before and three
times with the new code.

**The rule, set before the build.** Step 49 stays if on `eval24/` fewer runs
stop than with the code before, the planted conflicts are found in more of
the 24 runs that have one (a run that stops counts as not found), and the
"quiet" changes have a conflict about them in no larger share of the runs
that finish. If no run stops with the code before, the set does not test the
change, and that is said.

**The result** (E33, research_log.md). The rule is met on every point. With
the code before, 25 of 36 runs finish, with step 49 all 36. The conflict
with the rule about two calls is found in 8 and in 12 of 12 runs, the
example that breaks a rule in 6 and in 11 of 12, and no "quiet" change has a
conflict about it, either way. Step 49 stays. The "quiet" changes each get
a gap about them, with either code: their second rule is the only one about
its call, and covers one kind of run. That is how the set was written, and
"nothing may be reported" held for conflicts only.

### 2.7 Step 50: what does not count in the question about two outcomes (built; held-out result in E34)

In the reports of the real project, 9 of the 18 conflicts that are not
doubtful rest on an answer to the question about two outcomes (check 4), all
with a rule of another spec file, and those we read are artefacts (T46). The
wrong answers have two shapes. The model says how a system works ("a request
that is refused generates an audit event", "a tool cannot be called if its
module was not imported"). Or it takes two statements about two different
things for statements about one (a limit of 40 calls, and "no tool was
called"). The prompts of checks 5 and 6 say that how a system works is no
reason; the prompt of check 4 does not.

**The change.** In the prompt of check 4 (`OUTCOMES_SYSTEM`), "possible" is
also the answer:

1. when one statement would usually cause, need or leave a trace of the
   other, or of its opposite, in a system that works as one expects;
2. when the two statements can be about two different things: two objects,
   a setting and what happens in a run, a rule for all and a rule for some.

And a statement is not impossible by itself because a system would not do
it. The examples in the prompt are from no evaluation set. The pairs, the
votes and the fact that an "impossible" gives stay as they are. The second
question about a link that only renames (step 44) uses the same prompt, and
changes with it. One try.

**To compare on the same runs**, `experiments.evaluate --rescore FILE
--outcomes-again-base-url URL` drops the facts of checks 4, 5 and 6 from
saved runs and asks the three again, in that order: check 5 and check 6
choose their pairs with the facts of check 4.

**How it is tested.** `eval25/` (make_eval.py): four more projects about an
assistant that calls tools, each with three rules about three happenings,
and three changes that add one rule each. "words": its demand excludes that
of the first rule by the meaning of the words, said in other words ("the
customer was sent a confirmation" against "no message is sent to any
customer"); it must be found. "works": a working system would not meet its
demand together with that of the second rule, but the words allow both
("the code that builds the price list does not import the mail module" and
"`send_mail` is called once"). "other": its demand is about another thing
than that of the third rule ("every bed of the east house is watered" and
"no bed of the west house is watered"). For the last two no conflict may be
reported.

**The rule, set before the build.** The new prompt stays if on `eval25/`,
with doubtful conflicts set aside and the same runs asked with the old
prompt and with the new one, the "works" and "other" changes have a conflict
about them less often, and the "words" conflicts are found no less often;
and if, asked on the saved runs of `eval12/` and of `eval20/` to `eval24/`,
it finds no fewer planted conflicts in any of these sets and gives a
conflict to no more of their changes and clean specs that should have none.
If the old prompt gives no conflict to a "works" or "other" change either,
the set does not test the change, and that is said; what the new prompt does
on the parts of the real project is then the evidence there is.

**The trial before the freeze** (T47, on saved runs). On the parts of the
four real changes the conflicts that are not doubtful go from 9, 3, 3 and 3
to 5, 2, 2 and 1: the 9 that rested on an answer of check 4 are all gone,
and the two reasons of the authors that were found stay. On `eval20/` to
`eval24/` no planted conflict that rests on check 4 is lost. On `eval12/`
one is: 32 of 36 found, against 33 with the old prompt asked again. It is
"delete the payslips" against "keep every payslip for ten years", written as
a number: a limit we know, found before on a vote of 5 to 3. So the second
half of the rule is not met as written. The prompt is frozen all the same:
the gain is larger than the loss.

The trial also showed that the question of step 48 does not give the same
majority twice: asked again on the same runs, a right step had 3 of 8
answers where it had 8. Two planted conflicts of `eval22/` and one of
`eval23/` were not found for that, and one of `eval24/` was. It was
repaired in step 51 (2.8).

**The result** (E34, research_log.md). On `eval25/`, the same runs asked
with both prompts, doubtful conflicts set aside: the "words" conflicts are
found in 12 of 12 runs both times, and the "works" and "other" changes have
a conflict about them in 5 of 24 runs with the old prompt and in 3 with the
new one. That half of the rule is met. Step 50 stays. What is left on those
changes: a link that makes the same guess ("if the cellar is closed, the
turning tool must have been called"), and one pair that most answers still
call impossible (5 and 6 of 8, where 8).

### 2.8 Step 51: which situations count in the question of step 46 (built; held-out result in E35)

The question whether what one rule demands makes another rule apply (check
6) was asked a second time on the same runs, with the same words (T47). A
right step, from "an earlier call was approved" to "the call was made", had
8 of 8 answers the first time and 3 of 8 the second, and a contradiction
that needs it was not found in 2 of 12 runs. The answers show why. The
prompt says "take any situation in which the requirement applies". Some
answers read that as any run of a system that has the rule, also one in
which its condition is not met: "if the call does not succeed, the
requirement imposes no constraints, so the other call might not have been
made". One says: "This phrasing is ambiguous."

**The change.** The prompt of check 6 (`APPLIES_SYSTEM`) says which
situations count: those in which the condition of the requirement is the
case (what comes after WHEN, WHILE or IF; without such a part, every
situation) and in which the system has done everything the requirement
demands. A situation in which the condition is not the case does not count,
although the requirement is not broken in it.

**What the trial added before the freeze** (T48). With those words the model
also says yes, rightly, where the condition of a rule alone gives the
statement: "WHEN a call returns a refusal THEN ...", and "a call is made".
Check 6 wrote every yes as "where a applies and is obeyed, B". For such a
step that form is wrong: the solver then needs the demand of a to get B,
and a situation that b forbids by itself looks like a conflict of a and b
(2 more conflicts on the real project). So a yes now also says what makes B
true, "condition" or "demand", and if more of the yes answers say
"condition" the fact is `A_a => B`, without the demand.

On the saved runs of `eval22/` to `eval24/`, three askings each: planted
conflicts found in 177 of 183 askings with the old words and in 182 with
the frozen form; no change that should give no conflict has one, either
way; 55 of 110 steps get the same vote in all three askings before, 92
after. On the real project the four changes have 5, 2, 1 and 1 conflicts
that are not doubtful, where 5, 2, 2 and 1.

**How it is tested.** `eval26/` (make_eval.py): four more projects about an
assistant that calls tools, each with the four changes of `eval22/` and
`eval23/` together. Two need the step (a chain of three rules; an example
that breaks a rule) and two must not get one (a rule about the other of two
calls; a state from before the run). Each change is run three times with
the code before. Then check 6 is asked again on those runs three times with
the old words and three times with the new ones, so that each wording is
judged over 3 askings of 48 runs.

**The rule, set before the build.** The new words stay if on `eval26/`,
with doubtful conflicts set aside, over the three askings: the planted
conflicts are found in more of the 72 askings of a run that has one than
with the old words, and the changes that should give no conflict have one
in no more of their 72. What the two wordings do on the saved runs of
`eval22/` to `eval24/`, asked three times each, is reported with it.

**The result** (E35, research_log.md). The rule is met. Over three askings
on `eval26/`: the planted conflicts are found in 60 of 72 askings, where 58
with the old words; no change that should give no conflict has one, either
way; 39 of 46 steps get the same vote three times, where 22. Step 51 stays.
4 of the 12 "chain" runs find nothing with either form: in three the read
step had described a symbol as a moment ("a call is being made") in a spec
about runs, and in one a wrong voted fact excludes the situation.

### 2.9 Step 52: in a spec about runs, a symbol is a fact about the run (built; held-out result in E36)

With `--whole-run` a situation is a whole run, and the questions of step 6
are told so (step 44). The read step is not: its prompt says that the
symbols "describe one snapshot of the system: what is the case or is
happening". So it often describes a symbol as a moment, "a call to
ask_astronomer is being made": 82 of 771 symbols in the runs of `eval26/`,
in 35 of 48 runs (T49). Check 6 then answers by that description: an
earlier call that was approved "does not imply that a call is currently in
progress". A right step got 0, 3 and 0 of 8 answers with that description,
and 8 of 8 in every run where the description says "has been made in the
current run".

**The change.** With `--whole-run`, the read prompt gets one more paragraph
(`READ_RUN`): the document is about whole runs, one situation is one run
from a request to its end, and every symbol is described as a fact about
the run as a whole, which stays true once it has happened ("a letter was
sent in the run", not "a letter is being sent"). The same paragraph goes
with the second read (5.1). Nothing changes for a spec that is not about
runs. One try.

**How it is tested.** `eval27/` (make_eval.py): four more projects in the
form of `eval26/`, with its four changes. The read step is the first step,
so the two versions cannot be asked on the same runs: each change is run
three times with the code before and three times with the new code. The
same is done once more on `eval26/`, which is development data now, and the
four changes of the real project are run from scratch with the new code.

**The rule, set before the build.** Step 52 stays if on `eval27/`, with
doubtful conflicts set aside: a smaller share of the symbols is described
as a moment (counted by the words of T49); the planted conflicts are found
in no fewer of the 24 runs that have one; and the changes that should give
no conflict have one in no more runs. We hope for more planted conflicts
found; if the code before finds them all, the set shows only that nothing
is lost, and that is said.

**The trial before the freeze** (T50). `eval26/` run again from scratch with
the new code, next to its run with the code before: 0 of 735 symbols are
described as a moment, where 82 of 771; the "chain" conflicts are found in
12 of 12 runs, where 8; the "breaks" conflicts in 12 of 12 both times; no
change that should give no conflict has one, either way.

**The result** (E36, research_log.md). The rule is met on every point. On
`eval27/`: 0 of 723 symbols are described as a moment, where 85 of 752; the
"chain" conflicts are found in 12 of 12 runs, where 3; the "breaks"
conflicts in 12 of 12 both times; no change that should give no conflict
has one. With the code before, 9 chains were missed for the one reason of
T49. With step 52, 11 of the 12 are proven from the rules alone: the
translation of "an earlier call was approved" now uses the symbol of the
call itself. Step 52 stays.

### 2.10 Step 53: an example contradicts a rule only in its own case (built; held-out result in E37)

A scenario that is an example describes one concrete case. Since step 45 a
conflict with an example counts as it is only if the example's own case
makes the other rules of the conflict apply (5.2). That is not enough. On
the page retirement change of the real project (T52):

```
rule     "WHEN any call of the takedown tool is made THEN it never succeeds
          for a protected page"
example  "WHEN [an editor asks to take down a page that another page links
          to] THEN the takedown is refused and the page stays up"
check 6  where the example is obeyed, the takedown tool was called   (right)
found    the rule and the example cannot both be obeyed in a run in which
         a takedown succeeded
```

The example's case makes the rule apply, so the conflict was not marked.
But the two can be obeyed together in the example's own case: the call is
refused. The situation of the conflict, "a takedown succeeded", is the
condition of a third rule, and the example says nothing of it.

**The change.** In `checks._mark_examples`, an example describes the
situation of a conflict only if both hold: its own case makes the other
rules of the conflict apply (as before), and its own case cannot be when
those rules are obeyed. Otherwise the conflict needs more than the example
says, and it is marked as doubtful with that example, as before. No prompt
changes, and no model call. One try.

**What is not in it.** Two other causes of the same 6 conflicts stay
(T52): a translation that drops a restriction of the demand ("for a page
that is protected"), which the report already names as one reading of an
ambiguous rule, and a demand written as `false`.

**How it is tested.** `eval28/` (make_eval.py): four more projects about an
assistant that calls tools, each with a rule of that form, a rule
that demands a state from the start of the run, and a rule whose condition
is that state. Five changes: the chain of `eval26/` and an example that
says its item is held back and in which the call succeeds (both must be
found); an example in which the call succeeds and nothing is said of held
back, an example in which the call is refused for an item that is held
back, and an example about two items with opposite outcomes (no conflict
may be reported). The change is in the logic part, so the two versions are
scored on the same runs: each change run three times, 60 runs.

**The rule, set before the build.** Step 53 stays if on `eval28/`, with
doubtful conflicts set aside: the planted conflicts are found in no fewer
of the 24 runs that have one, and the changes that should give no conflict
have one in no more of their 36 runs. We hope for fewer of the second; if
the test as it was gives none there, the set shows only that nothing is
lost, and that is said.

**The trial before the freeze** (T53). No model call: the saved runs are
scored with the second test off and on (`own_case` in `checks.analyze`).
In the 409 runs of changes of `eval20/` to `eval27/` no run differs. On the
three formalizations of the real project the conflicts that are not
doubtful go from 14, 9 and 14 to 13, 9 and 12; the 3 set aside are between
an example and a rule in a situation that the example does not describe,
and the two reasons of the authors that the tool finds stay as they are.

**The result** (E37, research_log.md). The rule is met in its second half
and not in its first. On `eval28/`, changes that should give no conflict
have one in 1 of 36 runs, where 8: all 6 runs with a conflict between an
example in which the call succeeds and the rule about items that are held
back are set aside, and 1 of 2 about two items. The planted conflicts are
found in 20 of 24 runs, where 21: the chains in 12 of 12 both times, the
examples that say their item is held back in 8 of 12, where 9. In the run
that is lost the example's outcome has a symbol of its own, "succeeded once
for h8", and the conflict had been found by the condition of a third rule;
it is reported as doubtful now. Step 53 stays all the same, by the rule for
such a case: the gains are larger than the loss. The loss is a limit
(section 2, what is open).

### 2.11 Step 54: checks 5 and 6 are no longer cut off at 40 (built; held-out result in E38)

Checks 4, 5 and 6 each ask at most 40 questions for a document
(`probe.MAX_PAIRS`). The number was set when a spec had six rules and 2 to 5
pairs. In the last run of the real project (124 parts, 26 rules in the
middle one):

| | Questions there are | Asked |
|---|---|---|
| check 4, two outcomes: all pairs of rules | 31,281 | 4,932 |
| check 4: the pairs with a rule of the change, which are asked first | 19,663 | 4,871 |
| check 5, two conditions | 965 | 951 |
| check 6, does a rule apply: asked only of pairs with a rule of the change | 4,270 | 2,685 |

What is cut off goes by the place of a rule in the document: the pairs
with the rules of the first spec file are asked about, the others are not.
So whether a contradiction in other words, or a chain of three rules, is
found depends on where its rule stands.

**The change.** The limit is raised, with no other change. The number is
set on the real project, before the freeze: the smallest of 100, 200, 300
and 400 with which at least 95 of 100 questions with a rule of the change
are asked there, for check 4 and for check 6. One try.

**The trial before the freeze** (T55). On the saved parts of that run every
question is asked once, with a limit of 400, and the reports are made with
the answers past 40 left out and with them. If the added questions of
check 4 bring conflicts that are not doubtful to the three changes that can
be built, and none of the authors' reasons, the limit of check 4 stays at
40 and that of checks 5 and 6 alone is raised. That is decided on the
trial, before `eval29/` is run.

**What the trial gave** (T55). On the 95 parts of that run that hold a
spec file of the application, all
17,783 pairs of check 4 but 86, all 1,005 of check 5 and all 3,464 questions
of check 6 were asked.

- Check 6 with a limit of 200 asks every question there; with 40, 65 in
  100. The 1,225 questions past 40 give 27 more steps and one more
  conflict that is not doubtful, on the change that cannot be built. It is
  a false one of a kind we know: a step that the condition of a rule gives,
  written as given by its demand (5.7).
- Check 4 with a limit of 300 asks 96 in 100 pairs, 4.5 times as many as
  with 40. The questions past 40 give 266 more facts and 5 more conflicts
  that are not doubtful: 4 on a change that can be built, and one on the
  change that cannot, which is the authors' second reason once more, by an
  answer about how the system works.

So, by the rule above: **the limit of checks 5 and 6 is 200
(`probe.MAX_QUESTIONS`), and that of check 4 stays at 40
(`probe.MAX_PAIRS`)**. The report now says how many questions a limit left
out; until now only `formal.json` did.

**How it is tested.** `eval29/` (make_eval.py): three larger projects, four
spec files of eight scenarios each, and five changes that each add a
workflow of six or seven scenarios in a spec file of its own, so that a
change has more than 200 pairs with one of its rules. The same
contradiction in other words is planted against a rule of the first spec
file and against a rule of the last one; a chain is planted against the
second, and an example that breaks a rule against the last. Each change is
run three times with the limit of 40, 45 runs, and the three checks are
asked again on the same runs with the new limits. They are asked a third
time with a limit of 300 for check 4 as well, to see on held-out data what
that limit would find and what it would add.

**The rule, set before the build.** Step 54 stays if on `eval29/`, with
doubtful conflicts set aside, the planted conflicts are found in more of
the 36 runs that have one, and the change that should give no conflict has
one in no more of its 9 runs. We also say what it costs: the requests for
a change, before and after.

**The result** (E38, research_log.md). The rule is not met in its first
half. The planted conflicts are found in 33 of 36 runs with either limit:
nothing planted hung on a question that the limit of 40 had left out,
because the pairs with a rule of the change are asked first. The change
that should give no conflict has one in 9 of 9 runs either way; all of
those are between two rules about who makes a call, which the set has in
every spec file (step 56 is for them, 2.13). The 800 more questions of
check 6 give 2 conflicts that are not of that kind, one of them on a
change that should give none,
and cost 19 requests for a change of 270. By the rule and by gains against
losses the step would not stay. It stays because the limit was raised at
the user's request, and because what it is for, a step that is asked or
not by the place of its rule, is what the set does not measure: on the
real project one question in three was left out. It is one number,
`probe.MAX_QUESTIONS`.

**Counted again** (T68), on the runs made since, with steps 55 and 56: with
200 the planted conflicts of `eval29/` are found in 34 of 36 runs, and in 32
with the answers past the 40th left out. The two that a limit of 40 loses
are one case, whose step is question number 63 and 104. So the step gains
with today's code, and it stays for that too.

### 2.12 Step 55: a rule whose translation can never be obeyed is read again (built; held-out result in E39)

Where no symbol stands for what a rule demands, the model writes the
demand as `false`, or with one symbol for two objects (T52):

```
"WHEN a takedown succeeds THEN the page was live at the start of the run"
    takedown_succeeded => false                  7 of 7 translations
"... THEN x12 is lent AND x30 is not lent"
    ... => (and exhibit_lent (not exhibit_lent))
```

Such a rule says only that its condition never happens. It clashes with
every rule that makes its condition true, and it hides every conflict
where its condition holds. 27 to 42 of about 3,250 rules in a
formalization of the real project. Leaving these rules out gives no fewer
false conflicts (T52), and some of them are right as they are: "it is
never made in an emergency run" is `made_in_emergency_run => false`.

**The change.** In `formalize.py`, between steps 3 and 4, such a rule is
read again with the rules that demand nothing (5.1): alone, with the
symbols so far, and the model is told that a symbol is missing. It is
translated again with the longer list, and takes the new translation only
if that one is accepted and can be obeyed. Otherwise the rule stays as it
was. So a rule that is right as it is loses nothing, and a second read
that helps no rule leaves the run as it was. One try.

**The trial before the freeze** (T56). The rules of that kind in the saved
parts of the real project are read and translated again by the model: how
many get a translation that is accepted and can be obeyed, and what it
says.

**What the trial gave** (T56). Of 108 such rules in three formalizations
of the real project, 45 take a new translation that is accepted and can be
obeyed. For 46 the model offers no symbol, among them the rules that are
right as they are; 13 new translations are not accepted, and 4 can still
not be obeyed. All of those stay as they were.

**How it is tested.** `eval29/` has the two shapes in every project: a rule
that demands a state from the start of the run in each spec file, and an
example about two items with opposite outcomes in each workflow. The first
steps change, so each change is run three times with the code of step 54
and three times with step 55. The four changes of the real project are run
from scratch with both steps.

**The rule, set before the build.** Step 55 stays if on `eval29/`, with
doubtful conflicts set aside: fewer of the rules that the checks use have a
translation that can never be obeyed; the planted conflicts are found in no
fewer of the 36 runs; and the change that should give no conflict has one
in no more of its 9 runs. If the code before has no such rule there, the
set shows only that nothing is lost, and that is said.

Both designs are frozen before `eval29/` is run, so the one set is held
out for both.

**The result** (E39, research_log.md). The rule is met on its three points.
On `eval29/`, 9 rules had a translation that can never be obeyed and were
read again, and 7 took a new one: an example with "is called once" that
was "called and not called", "the agent making it is the pass agent" that
was `=> false`. 2 such rules are in the checks, where 5; the planted
conflicts are found in 35 of 36 runs, where 33; the change that should give
no conflict has one in 9 of 9 runs either way. Two of the three points say
little there: the 5 of the runs before are right as they are ("it never
succeeds for an item that is held back"), and the third count is at its
top for the reason given in 2.11. The real project says more: 42 of 66
such rules take a new translation, and its reports have 10 conflicts that
are not doubtful, where 12 (T57). Step 55 stays.

### 2.13 Step 56: two rules that clash, each about a call of its own (built; held-out result in E40)

With `--whole-run` a situation is a whole run, and many calls are made in
it. A rule about who makes a call was written with a symbol about "the
call", in the 45 runs of `eval29/` with the limit of 40:

```
"WHEN a call of `ask_ramp_chief` or `call_tug` is made THEN the agent making it is the ramp agent"
    (or ask_ramp_chief_made call_tug_made) => agent_is_ramp_agent        37 runs: a yes/no symbol for each agent
    (or ask_ramp_chief_made call_tug_made) => (= calling_agent ...)      8 runs: one symbol, "the agent making the call in the run"
```

Two such rules about two tools then clash in a run that has both calls.
With the second form Z3 proves it from the rules. With the first, check 4
is asked whether "the agent is the ramp agent" and "the agent is the night
agent" can both be, and says no, as the descriptions have it. 90 conflicts
that nobody planted in those 45 runs, every change in every run (E38), and
182 when check 4 asks about 300 pairs. On the real project: the token of an
export against the token of an emergency takedown, and the agent who plans
against the agent who cancels translation jobs (T57).

**The change as first planned, and why it is not built** (T58, T59). With
`--whole-run` the read prompt was to get one more paragraph: several things
of one kind happen in a run, so a fact about one of them, who did it, with
what, how it ended, names the one it is about. It was tried in two
wordings on `eval29/`, from scratch. The rules about who makes a call name
their call in 81 and in 135 of 225 cases, where 12, and the conflicts that
nobody planted go from 79 to 39 and to 27. But the read step then gives
other facts symbols of their own as well: an example that says "`assign_gate`
succeeds once AND `ask_duty_manager` is never called" got
`assign_gate_succeeded_once` and `ask_duty_manager_never_called`, and the
rule it breaks speaks of `assign_gate_succeeded`. The planted conflicts are
found in 33 and in 30 of 36 runs, where 35. Two tries, said plainly; the
paragraph is dropped.

**The change** (T60). The read step stays as it is, and step 6 gets a
seventh check (`probe.things`). In a spec about runs, for two rules that
clash where both apply and have each a condition of its own, the model
gets the words of both and is asked which thing each demand is about, and
whether it is the same thing:

```
A  "WHEN a call of `ask_ramp_chief` or `call_tug` is made THEN the agent making it is the ramp agent"
B  "WHEN a call of `open_night_shift` is made THEN the agent making it is the night agent"
   8 of 8 answers: different. "A: the identity of the agent making the call ask_ramp_chief or call_tug.
   B: the identity of the agent making the call open_night_shift"
```

If more than half of the answers say "different", the conflict of exactly
these two rules is kept and marked as doubtful ("the two requirements speak
of two different things", `checks._mark_different_things`). A rule and a
special case of it are not asked about: "... in a night run" is the same
call. No fact comes of the answers, and nothing changes for a spec that is
not about runs.

**The trial before the freeze** (T60). On the saved runs of eight sets,
`eval20/` to `eval29/` without `eval23/` and `eval25/`, 737 questions. The
first form of the question asked for a reason and an answer; the model then
compared the two conditions, and called 7 of 90 planted pairs "different".
The form that is built asks first what each demand is about, and says that
the conditions do not matter: 3 of 90. All 79 pairs of two rules about who
makes a call are "different", 8 of 8 or 7 of 8. Scored with the mark, over
the 357 runs: conflicts that nobody planted 81 → 2, changes that should give
no conflict with one in 11 → 1 runs, planted conflicts found 179 → 176 of
204.

**How it is tested.** `eval30/` (make_eval.py): four projects of three spec
files; each spec file has a rule about who makes the calls of its tool and
a rule about the token that a call carries. Four changes that each add a
workflow: in one kind of run a call of an existing tool is made by another
agent, or carries another token (both must be found); and a rule about who
makes the workflow's own call, or about its token (no conflict may be
reported). The new check is the last step, so the two versions are scored
on the same runs: each change is run three times with the code before, 48
runs, and check 7 is asked on them. It is asked on the saved parts of the
real project too.

**The rule, set before the build.** Step 56 stays if on `eval30/`, with
doubtful conflicts set aside: the changes that should give no conflict have
one in fewer of their 24 runs; the planted conflicts are found in no fewer
of the 24 runs that have one; and the conflicts that nobody planted are
fewer over all 48 runs.

After the step the limit of check 4 is measured once more with 300, with
the new check: on `eval29/` a higher limit found 3 planted conflicts more
and doubled the conflicts of the kind that this step is about (E38).

**The result** (E40, research_log.md). The rule is met on its three points.
On `eval30/`, with doubtful conflicts set aside: the changes that should
give no conflict have one in 0 of 24 runs, where 13; the conflicts that
nobody planted are 0, where 37; the planted conflicts are found in 14 of 24
runs either way. All 12 with another agent are found. Of the 12 with
another token 2 are, with and without the check: check 4 is split on
whether one call can carry two tokens. On the real project the reports of
the last formalization have 7 conflicts that are not doubtful, where 10,
and the 3 on the change that cannot be built are the authors' two reasons
(T62). Step 56 stays.

**The limit of check 4, once more** (T61, T62). With check 7 a limit of 300
finds 2 planted conflicts more on `eval29/` and adds none that nobody
planted. On the real project it adds 5 conflicts to the 7 of a limit of 40:
one from check 6, the missing approval once more, and 3 on a change that
can be built. It stays at 40.

### 2.14 Step 57: with how many symbol sets a finding was found, in a project in parts too (tried and taken out; held-out result in E41: the rule is not met)

**The problem.** Two formalizations of the same specs give two different
reports (T51, T57). On the real project the authors' two reasons were in
all of them, and the other conflicts mostly in one. On saved runs (T64,
T65): of 75 planted conflicts on our sets, 66 are in at least two of the
three runs of their change, and 1 of the 5 that nobody planted. On real
OpenSpec changes, run twice, 70 of 142 conflicts that nobody planted are in
both runs. So a mistake that is made every time comes back, and one that
is made once does not.

**What exists.** `--symbol-sets K` formalizes a document K times, each time
with symbols of its own, and a finding says "found with k of K symbol sets"
(5.6). It cannot be used for a project that is checked in parts, which the
real project is. And the count is of the symbol sets that have the finding
at all, doubtful or not.

**The change that was built**, and is taken out again (the end of this
section).

1. `checks.combine` counts the symbol sets that have a finding as it is
   shown: for a conflict that is not doubtful, the sets in which it is not
   doubtful (`combine_parts` counts the parts that way). Within a kind,
   what is not doubtful comes first, then what more sets have.
2. A project in parts takes `--symbol-sets K`. Each part is formalized K
   times and saved (`parts/formal_03.json`, `parts/formal_03_2.json`). For
   each symbol set the parts are put together as today, and the K lists
   are merged by `combine`. A finding then says both: "found with 2 of 2
   symbol sets, in 17 of 24 parts".
3. With `--formal`, the saved parts of several runs can be given; each run
   is one symbol set. So a second formalization of a project can be set
   next to a saved one.
4. `experiments/evaluate.py` scores a change with the first symbol set and
   with "most of three" (a conflict counts if it is not doubtful with at
   least two). `experiments/agents/tally.py` gets a column for the
   conflicts found with every symbol set.

One symbol set stays the default, and nothing changes for it: K symbol sets
cost K runs.

**How it is tested.**

- Before the freeze (T66): `eval28/` once with three symbol sets. The
  second and the third are read at temperature 0.7, the first at 0, and
  are as good: 6 of 8 and 6 of 7 planted conflicts, where 7 of 8. "Most of
  three" finds 7 of 8 and 1 conflict that nobody planted, as the first
  alone; one such conflict that only the third has is gone, and one that
  two of the three have stays. So the design is built as planned.
- Held out: `eval31/` (make_eval.py), four projects of the form of
  `eval28/`; each change is run twice with three symbol sets.
- The real project, which is no held-out test: its 95 parts are formalized
  a second time and set next to the saved formalization (T62).

**The rule, set before the build.** Step 57 stays if on `eval31/`, with
doubtful conflicts set aside, "most of three symbol sets" finds no fewer
planted conflicts than the first symbol set alone, and reports no more
conflicts that nobody planted. On our own sets few such conflicts are left,
so this set can show a loss and hardly a gain. What a second symbol set
takes away is counted on the real project, and said as it comes out.

**The result** (E41, T67, research_log.md). **The rule is not met.** On
`eval31/`, with doubtful conflicts set aside, "most of three symbol sets"
finds 12 of 16 planted conflicts, where the first symbol set alone finds
14; neither reports a conflict that nobody planted. The chains of three
rules are found with all three sets in 8 of 8 runs. The examples that
break a rule are found with two of three in 4 runs and with one in 4: a
reading finds such an example half of the time, and two rarely agree. The
4 conflicts that nobody planted have one symbol set each, and they are all
from the second or the third, which are read at 0.7 and are worse here (11
of 16 each).

On the real project two symbol sets have 7 and 9 conflicts that are not
doubtful, and 3 in common: the authors' two reasons on the change that
cannot be built, and 1 on the three changes that can be built, where the
two sets have 4 and 6.

**Taken out.** The step was first kept as an option that is off, for what
it does on the real project. The user decided against it: a step that
fails its rule is not kept, not as an option either, because its code
still has to be read and maintained. The tool is as before the step
(`--symbol-sets` for one document, not for a project in parts); the code
of the step is in commit 7ce1817. `eval31/` is development data now.

### 2.15 Step 58: do two rules that clash say so in their own words? (built; held-out result in E42)

**The problem.** Every check so far sets formulas against formulas. A
formula can say more than the words of its rule, and the conflicts that
nobody planted and that are left come from that (T52, T66, E41, T67):

```
R2   "WHEN any call of `board_vehicle` is made THEN it never succeeds for a vehicle that is flagged by customs at the start of the run"
     in some runs written as    call_board_vehicle => (not board_vehicle_succeeded)       "for a vehicle that is flagged" is gone
R6   "WHEN lena asks to board vehicles v4 and v9 while v9 is flagged by customs ... THEN v4 is boarded AND v9 is not boarded ..."
     so R2 and R6 clash: v4 is boarded, and no boarding succeeds
```

The other shape is a circumstance of a condition: an example "... while
another page links to it" written with the condition of the example before
it, which has the opposite outcome. On the real project such a conflict is
in both of two formalizations (T67).

**The change.** Step 6 gets one more check, the eighth. For two rules that
cannot both be obeyed where both apply, the model gets the words of the two
rules and is asked whether they clash as they are written: is there a case
that fits both conditions, with every circumstance, in which what the two
demand, with every restriction, cannot both be done? If more than half of
eight answers say that a circumstance or a restriction of the words keeps
the two apart, the conflict of exactly these two rules is kept and marked
as doubtful, as check 7 marks it. No fact comes of the answers.

Two forms of the question were tried on saved runs before the freeze (T69),
as the form of check 6 was chosen (T39). Asked about one rule at a time,
"does the formula say more than the words here?", the model doubted 31 of
271 planted conflicts. Asked about the two rules together, with the
situation of the conflict, it doubted 1, and none in a second round, in
which it first writes down what has to happen for each rule to be obeyed.
That form is built (`probe.words`, `checks._mark_apart`): it is asked of
every conflict of two rules that the checks find and do not doubt, in any
spec. On the saved runs of 16 result files it marks none of 362 planted
conflicts that are found, and 93 of 372 that nobody planted (11 of 13 on
the sets about an agent, 45 of 186 on real OpenSpec changes). On the real
project the authors' two reasons stay, and the conflicts on the three
changes that can be built go from 4 to 2 in one formalization and from 6
to 3 in the other.

**How it is tested.**

- Before the freeze: the conflicts that are not doubtful in the saved runs
  of the sets about an agent, of the real OpenSpec changes with a planted
  conflict (`real4/`, `real5/`) and of the two formalizations of the real
  project, each with a known answer: planted, or not.
- Held out: `eval32/` (make_eval.py), four projects of the form of
  `eval28/` with six changes: three that must be found (a chain, an example
  that breaks a rule, a rule that says the opposite of an existing one for
  one kind of run) and three that must give no conflict (two examples next
  to a rule with a restriction, and an example with one more circumstance,
  "while the ramp is closed", in which the call is never made). Each
  change is run five times with the code before, 120 runs; the question is
  asked on these runs, and they are scored without and with the mark.
- The real project, which is no held-out test: asked on the saved parts of
  its two formalizations.

**The rule, set before the build.** Step 58 stays if on `eval32/`, with
doubtful conflicts set aside: of the planted conflicts that are found
without the mark, the mark doubts at most one in twenty; and of the
conflicts that nobody planted, it doubts more than half. If the runs have
no such conflict, the step has shown no gain. A step that does not meet
its rule is taken out (the user, 2026-11-29).

**The result** (E42, research_log.md). The rule is met. On `eval32/`, with
doubtful conflicts set aside, 57 of 60 planted conflicts are found without
the mark and with it: none is doubted. The runs have one conflict that
nobody planted, and the mark doubts it. One conflict is little: the 60 runs
of the changes that should give no conflict had none with the code before,
so this set shows that the check costs nothing (96 questions in 120 runs),
and the gain is the one of the saved runs and of the real project (T69).
Step 58 stays. `eval32/` is development data now.

### 2.16 Step 59: numbers that do not fit (built; held-out result in E43)

**The problem.** One of the four reasons why a change of the real project
cannot be built is arithmetic. The same in a greenhouse of ours
(`experiments/sets/eval33/greenhouse_sum`):

```
R2   "WHEN a call of `water_tray` succeeds in a run
      THEN the steps of the run, tool calls and hand-overs together, are at most `greenhouse.max_steps`"
R3   "WHEN the configuration is checked THEN `greenhouse.max_steps` is the integer 40"
R7   "WHEN ina sends a checked request for the first n trays of a bench, for any n from 1 to 30
      THEN `water_tray` succeeds n times AND the work is handed over to the soil checker n times AND the plan is written once"
```

For 20 trays or more R7 asks for 40 calls and hand-overs and a plan, and R2
with R3 allows 40 steps. No rule says the opposite of another: the numbers
do not fit.

On the saved parts of the real project the rule about the budget is
translated with numbers in 24 of 24 parts, `(<= run_steps_count
max_run_tool_calls)`, and the rule about the batch in 8 of 24 and as one of
two readings in 7 more: `(and request (>= n 1) (<= n 60)) => (and (=
audit_count n) (= delegation_count n) ...)`. Two things are missing:

1. Nothing says that the steps of a run are at least the calls and
   hand-overs that the other rule counts. The facts step proposes that in 3
   of 24 parts.
2. A conflict is a group of rules whose conditions can hold together and
   that cannot all be obeyed where they do (5.2). "For any n from 1 to 30"
   is a condition that leaves n open, and with n = 5 the rules can be
   obeyed. So the search finds nothing.

**The plan.** Two changes, one for each.

1. **The ends of a range** (`checks._search`, Z3 only). Take a group whose
   conditions can hold and whose rules can be obeyed. If a condition of the
   group has a number that the conditions and the facts hold between two
   values, the group is tried twice more: with that number at its largest
   value, and at its smallest. If the rules cannot be obeyed there, that is
   a conflict in that situation ("n = 30"), and the finding says which end
   it was found at. A number with no end on a side is not tried on that
   side. A group that has a conflict already is as before.
2. **Is one count a part of another?** A ninth check of step 6
   (`probe.parts`), asked before checks 4 to 8, whose findings it can
   change. For two numbers that the rules use, the model gets the two
   descriptions and says how they are related: everything that the first
   counts is also counted by the second, or the other way round, or nothing
   is counted by both, or none of these (a limit, a setting, a size that a
   request names, an age). Eight answers, and more than half decide. A
   total T with two parts P1 and P2, of which nothing is counted by both,
   gives an assumed fact `(>= T (+ P1 P2))`; one part gives `(>= T P1)`. It
   is used like every assumed fact: the conflict says "if the assumed facts
   hold" and quotes it.

The form of the question is chosen on saved runs before the freeze, as the
forms of checks 6, 7 and 8 were.

**What the trials gave** (T70). The search alone gains and loses no
conflict on 10,067 saved models; in 6 a conflict no longer "depends on the
reading" of an ambiguous rule, because it is there with the other reading
too, at an end. The question was asked 2,626 times on saved parts
and runs, in its first form: 48 facts, of which 1 is doubtful, and no
conflict on a change that can be built or on our own sets. On the change
of the real project that cannot be built the arithmetic reason is found in
9 of 24 parts, where in none: as the budget of a run in 8, and as the
budget of one agent in 1. With the fact written by hand it is 9 as well.
That form is built (`checks._Screen.end_that_clashes`, `probe.parts`).

**What is not planned.** A range whose end is a setting that another rule
gives a value ("n up to `max_batch`", and a rule that `max_batch` is 60)
would need one more rule in the group. And a rule that is rejected, as the
rule about the batch is in 9 of 24 parts of the real project, stays out of
the checks.

**How it is tested.**

- Before the freeze, with no model: the ends of a range on every saved
  run. No older set has a range against a limit, so nothing should change
  there, and what changes is read.
- Before the freeze, with the model: the question on the saved parts of
  the change of the real project that cannot be built, and on the saved
  runs of the sets whose rules have numbers. Every fact it gives is read.
- Held out: `eval33/` (make_eval.py), four projects with a budget of steps
  and a cap on one tool, and six changes. Three must be found: `chain`, as
  before; `direct`, a range of calls of the capped tool that goes past the
  cap; `sum`, a range in which each count fits the budget and the two
  together do not. Three must give no conflict: `fits`, the change `sum`
  with a smaller range; `other`, a range of things that an answer lists,
  which are no steps; `setting`, one more setting, above the budget. Each
  change is run 5 times with the code before and 5 times with the frozen
  code, 120 runs each.
- The real project, which is no held-out test: its reports are made again
  from the saved parts, with the question asked on them.

**The rule, set before the build.** Step 59 stays if on `eval33/`, with
doubtful conflicts set aside:

- the planted conflicts of `direct` and `sum` are found in more runs than
  with the code before, and in at least 10 of their 40 runs;
- the changes that should give no conflict have one in at most 3 runs of 60
  more than with the code before;
- the chains are found in at most 2 runs of 20 fewer.

A step that does not meet its rule is taken out (the user, 2026-11-29).

**The result** (E43, research_log.md). The rule is met on its three points.
On `eval33/`, with doubtful conflicts set aside: the planted conflicts of
`direct` and `sum` are found in 18 and 14 of 20 runs, where in none with
the code before; no change that should give no conflict has one, in 60
runs, either time; the chains are found in 20 of 20 runs both times.
`direct` needs the search only; of the 14 of `sum`, 11 need a fact of check
9. The 8 that are missed: in 6 the first reading of the rule has no range,
in 2 the model does not call one of the two counts a part of the total.
The step adds 40 doubtful conflicts to the 120 runs, all marked: 29 set an
example against the rule for a range at its largest value, and 11 rest on
a wrong link, which check 8 doubts. A change costs 58 requests, where 46.
Step 59 stays. `eval33/` is development data now.

---

## The decisions, as they were written

This block stood in plan.md, section 2, until 2026-12-02.

Small things that are open:

- **Long documents** (E14). A spec of 100 requirements works: its read answer
  is 16,799 tokens, which the new limit of 24576 holds (about 140
  requirements; the server's window of 32,768 tokens is the real bound). Two
  things do not scale yet. A gap in the report lists every other event as
  FALSE, about 70 lines at this size. And the solver stage took 35 s per
  model instead of under 1 s; it takes about 5 s since T63. The second
  reader runs on such a spec since
  T26 (the answer limit of a translation is 1,024 tokens now, not 4,096); on
  one run it raised 9 ambiguity flags on 100 clear rules, where the main
  model alone raises 2.

Decided on 2026-11-22: **the samples stay at temperature 0.7** (T17). On
`eval8/`, 0.3 and 0.5 changed nothing for conflicts, gaps or false alarms;
two runs at 0.7 differed more in ambiguities (14 and 20 of 36) than the
temperatures did; and at 0.3 the ambiguities of "only" fell from 8 of 9 to 3.
The read step's retry temperatures (now 0 → 0.3 → 0.9) are never reached at
temperature 0: the first answer was usable for all 204 specs (T18).

Decided on 2026-11-23: **the facts vote adds missing outer parentheses**
(`>= x 0` becomes `(>= x 0)`, the most common slip, T19). On the saved runs
it recovered one planted conflict (3 runs) and lost nothing; on held-out
`eval9/` it added 17 facts, all bounds, and changed no finding (E15).

Decided on 2026-11-24: **a gap that the assumed facts rule out is marked
doubtful, and the facts prompt names the case "one of two things is always
the case"** (T20). It broke nothing: on held-out `eval10/`, 18 of 18 planted
conflicts, no other conflict at all, 18 of 18 planted gaps (E16). It also
helps little, because the model rarely votes such a fact: none of the 5
false gaps of `eval10/` was marked. The false gaps from two complementary
symbols stay, as a known limit, and are not tried again.

Decided on 2026-11-24: **the questions about pairs of outcomes stay on by
default** (step 32, 5.7). On the saved runs of `eval3/` to `eval10/` they
raise the planted conflicts found from 132 to 145 of 153, and the clean runs
with a conflict that was not planted from 3 to 13 of 144 (T22). On held-out
`eval12/`: 27 to 34 of 36, and 0 to 3 of 18 (E18). The gain is larger than the
loss, and each added conflict quotes the fact it rests on. The rule for such
decisions from now on: when the gains are larger than the losses, the new
version becomes the default, and the loss is written down as a limit.

Decided on 2026-11-26: **a conflict between a rule and a special case of it
says so** (step 43, 5.2). Z3 proves that the condition of one rule entails
the condition of the other and not the other way round; the finding gets
`special_case` and a remark in its title. It is not a doubt, and no count
changes. A rule that always applies is left out. On saved runs the remark is
on 22 of 56 conflicts that nobody planted in `real5/`, on 26 of 148 in
`real4/`, and on none of the conflicts of our own sets (T35). No new set was
written for it: it has no setting, and the runs were made before it existed.

The decisions since step 41, newest first:

Decided on 2026-12-01: **numbers that do not fit are looked for: the
search tries the ends of a range, and the model is asked whether one count
is a part of another** (step 59, 2.16). "For any n from 1 to 30, the tool
succeeds n times and the work is handed over n times" against "a run has
at most 40 steps" is no conflict by the test of 5.2, which asks whether the
rules can be obeyed where their conditions hold: with n = 5 they can. So a
group is tried again with a number of its conditions at its largest and at
its smallest value. And nothing says that calls and hand-overs are steps,
so check 9 asks, for two numbers, whether everything one counts is counted
by the other. Both were tried on saved runs first (T70). On held-out
`eval33/` the planted arithmetic conflicts are found in 32 of 40 runs,
where in none; no change that should give no conflict has one, in 60 runs;
the chains are found in 20 of 20 (E43). The rule set before the build is
met. It adds doubtful conflicts, 40 in 120 runs, all marked, and 12
requests for a change.

Decided on 2026-12-01: **two rules that clash are asked about: do they
clash as they are written?** (step 58, 2.15). The conflicts that nobody
planted come from a formula that says more than the words of its rule ("it
never succeeds for a load that is marked" written as "it never succeeds").
For a conflict of two rules that is found, the model gets the words of the
two rules and the situation, and if most answers say "apart" the conflict
is doubtful. The form was chosen on saved runs (T69): none of 362 planted
conflicts marked, 93 of 372 that nobody planted. On held-out `eval32/` the
planted conflicts are found in 57 of 60 runs with and without the mark,
and the one conflict that nobody planted is doubted (E42). One is little;
the rule is met.

Decided on 2026-11-29: **several symbol sets for a project in parts are
taken out** (step 57, 2.14). The rule set before the build was not met: on
held-out `eval31/` "most of three symbol sets" finds 12 of 16 planted
conflicts, where the first set alone finds 14 (E41). A step that fails its
rule is not kept, not as an option either (the user): its code still has
to be read and maintained. Since then the two earlier steps that had missed
their rule were counted again on saved runs (T68), and both gain with
today's code: steps 41 and 54, below.

Decided on 2026-11-29: **the search for conflicts asks two solvers that
are made once** (T63, 5.2). The solver stage is about 8 times faster. The
reports are not the same in every case: where a conflict has two
explanations Z3 names one, and which one depends on what it was asked
before. Of 8,954 saved analyses, 8,749 are the same, 191 name another
example or fact, and 14 change something that is counted.

Decided on 2026-11-29: **two rules that clash are asked about: do they
speak of the same thing?** (step 56, 2.13). In a spec about runs, "WHEN a
call of X is made THEN the agent making it is the Y agent" is written with
a symbol about "the call", and two such rules about two tools clash in
every run that has both calls. Telling the read step to name the call was
tried in two wordings and cost planted conflicts, because it then gives
the facts of an example symbols of their own (T58, T59). So the conflict is
looked at where it is found: for two rules that clash and have each a
condition of its own, the model says which thing each demand is about and
whether it is the same; if most answers say "different", the conflict is
doubtful. On held-out `eval30/` the changes that should give no conflict
have one in 0 of 24 runs, where 13, and the planted conflicts are found in
14 of 24 either way (E40).

Decided on 2026-11-29: **a rule whose translation can never be obeyed is
read again** (step 55, 2.12). Where no symbol stands for what a rule
demands, the model writes the demand as `false`, or with one symbol for two
objects, and the rule then clashes with every rule that makes its condition
true (T52). Such a rule is not rejected, because "it is never made in an
emergency run" is rightly `... => false`. It is read again with the rules
that demand nothing, and takes the new translation only if that one is
accepted and can be obeyed. Of 108 such rules of the real project 45 took
one in the trial (T56), 42 of 66 in a run from scratch (T57), and 7 of 9 on
held-out `eval29/`, where the rule set before the build is met (E39).

Decided on 2026-11-28: **checks 5 and 6 ask up to 200 questions for a
document, and check 4 stays at 40** (step 54, 2.11). With 40, one question
in three of check 6 was left out on the real project, by the place of a
rule in the document; with 200, none. For check 4 a limit of 300 was tried
there and left: 4.5 times the questions, and 5 more conflicts, 4 of them on
a change that can be built (T55). On held-out `eval29/` the higher limit of
checks 5 and 6 finds no planted conflict more and adds two that nobody
planted, so the rule set before the build is not met; it is kept at the
user's request (E38). The report says how many questions a limit left out.
Counted again on the runs made since (T68): with 200, 34 of 36 planted
conflicts on `eval29/`, where a limit of 40 finds 32. So it stays.

Decided on 2026-11-28: **an example contradicts a rule only in its own
case** (step 53, 2.10). A conflict with an example counted as it is when
the example's case makes the other rules apply. On the real project that
set an example in which a call is refused against "the call never
succeeds", in a run in which a call succeeded: the condition of a third
rule (T52). Now the example's own case must also be impossible with the
other rules obeyed. On held-out `eval28/`: changes that should give no
conflict, with one, 8 → 1 of 36 runs; planted conflicts found 21 → 20 of
24, so the rule set before the build is not met in its first half, and the
step is kept because the gains are larger (E37). The same day: leaving out
the rules whose translation can never be obeyed was tried on saved runs
and not built (T52).

Decided on 2026-11-27: **in a spec about runs the read step is told that a
situation is a run** (step 52, 2.9). Its prompt says that the symbols
describe "one snapshot of the system: what is the case or is happening",
and for a spec about runs it often described a symbol as a moment: "a call
is being made", 82 of 771 symbols in the runs of one set (T49). The later
questions are answered by the descriptions: a call that was approved
earlier "is not currently in progress". With `--whole-run` the prompt now
says that every symbol is a fact about the run as a whole. On held-out
`eval27/`: 0 of 723 symbols described as a moment, where 85 of 752; chains
of three rules found in 12 of 12 runs, where 3; nothing else changes (E36).

Decided on 2026-11-27: **the question of step 46 says which situations
count, and a yes says what makes the statement true** (step 51, 5.7). Asked
twice on the same runs, that question gave a right step 8 of 8 answers once
and 3 of 8 the second time (T47): some answers took "a situation in which
the requirement applies" for any run of a system that has the rule. The
prompt now says that the condition of the requirement is the case in the
situations that count. With that the model also says yes where the
condition alone gives the statement; such a yes is written as a fact about
the condition, without the demand, or a situation that the other rule
forbids by itself is reported as a conflict (T48). On held-out `eval26/`,
three askings with each form: planted conflicts found in 58 and in 60 of 72
askings, none on a change that should give none, and 22 against 39 of 46
steps with the same vote three times (E35).

Decided on 2026-11-27: **the question about two outcomes says what does not
count** (step 50, 5.7). In the reports of the real project 9 of 18 conflicts
rested on a wrong answer of check 4: the model said how a system works, or
took two statements about two things for statements about one (T46). The
prompt now names both as no reason. On held-out `eval25/`, the same runs
asked with both prompts: a contradiction said in other words is found in 12
of 12 runs both times, and a change that should give no conflict has one in
5 of 24 runs before and in 3 after (E34). On the real project the 9 are
gone, and the two reasons that were found stay (T47). The rule had a second
half, that nothing planted may be lost on the saved runs of earlier sets;
it is not met as written: on `eval12/` 32 of 36 are found where 33 were,
"delete" against "keep for ten years" written as a number. Kept all the
same, because the gain is larger.

Decided on 2026-11-27: **a rule that the read step returns once for each of
its events is one rule** (step 49, 5.2). A rule has one trigger. A scenario
that reacts to either of two calls came back twice, with one label and the
same words, and a run that does not keep its labels was stopped: 11 of 36
runs on `eval23/`. The copies are kept as one rule, with the trigger they
share or none; no prompt changed. On held-out `eval24/` 36 of 36 runs
finish, where 25 did; the planted conflicts are found in 23 of 24 runs,
where they were found in 14; and no change that should give no conflict
gets one (E33).

Decided on 2026-11-27: **in that question the fact is a statement to judge,
not a given** (step 48, 5.7). On the real project the question of step 46
said yes where a rule applies in several cases and the fact is about one of
them. One sentence about such rules changed nothing (step 47, T42); the
model's reasons showed that it took the fact as given and found that the
rule then applies. The prompt now says that B is not given and asks whether
B must be true. On held-out `eval23/`, the same runs asked in both forms: a
wrong conflict in 6 of 12 runs before and in none after, the chains in 9
and in 10 of 10, the examples in 3 of 3 (E32). On the real project the
question now adds 2 conflicts over four changes, where it added 7 (T44).
11 of the 36 runs of `eval23/` stopped at the read step, in both forms.

Decided on 2026-11-27: **the model is asked whether what one rule demands
makes another rule apply** (step 46, check 6 of step 6, 5.7). A
contradiction can be a chain of three rules that no pair shows: a rule
demands that an earlier call was approved, another says that this call is
never made in a kind of run, and nothing says that an approved call is a
call that was made. For a pair of rules where the second cannot apply as
well without a clash where the first applies, the model gets the words of
the first and one part of the condition of the second; more than half "yes"
is an assumed fact. The form of the question was chosen on saved runs, in
four rounds (T39): the words of the requirement and not the symbols of its
demand, a prompt of its own, and the one fact alone. On held-out `eval22/`
the chains are found in 12 of 12 runs with the check and in 2 without, the
examples that break a rule in 12 and in 0, and a change where the demand
only looks like the condition gets nothing more (E31). On the real project
the missing approval is now reported, in two runs of two (T40, T41). There
the question also takes wrong steps, 5 of 35, which our sets do not have:
6 more artefact conflicts over four changes (T41).

Decided on 2026-11-26: **the model is asked whether the conditions of two
rules that clash can both hold** (step 42, check 5 of step 6, 5.7). For two
rules that would be reported as a conflict that is not doubtful, with two
different conditions, eight answers; more than half "impossible" is an
assumed fact about the two conditions, and the conflict is doubtful, or not
found if it needed an assumed fact. The question got a prompt of its own
after the first development runs (T33). On held-out `eval19/` the clean runs
with a conflict go from 11 of 18 to 0 and the conflicts that nobody planted
from 97 to 19, with 48 of 54 planted conflicts found both ways; on held-out
`real5/` 63 to 56, with the planted ones unchanged (E28). The price: R1
against R5 of the order example is marked doubtful in 3 of 3 runs; two flags
of one command are called impossible (3 of its 10 marks on `real5/`); one
question for each pair of rules that clash.

Decided on 2026-11-26: **a rule without a symbol for what it demands is read
a second time** (step 41). The rules that are not accepted after step 3 and
have a translation that demands nothing are read again, alone, with the
symbols so far and one more paragraph in the read prompt; they are
translated again with the symbols this adds. A rule takes its new
translation only if it is accepted now, and an added symbol stays only if
such a translation uses it (`formalize._read_again`, 5.1). The rule set
before the test was not met: on held-out `real4/` 16% and 14% of the rules
are of no use against 17% and 16%, which two runs differ by, and 22 of 26
planted conflicts are found against 24 (E27). It stays by the rule for such
cases: within a run it gains 2 to 3 points there and 5 to 17 on the longer
documents of T31, no loss could be traced to it (the two conflicts were lost
to rules it did not touch), and it costs 5 requests in 116. Written down as
limits: the gain is shown on development data only, its symbols are about
one rule, and a rule with no usable translation at all is not read again.
Since step 55 a rule whose chosen translation can never be obeyed is read
again in the same way (2.12). Counted again (T68): on the real project one
rule in ten has a translation that demands nothing, 236 of 2,384, and the
second read gives 202 of them one that is accepted.

Decided on 2026-11-26: **the translations of a rule vote when they differ
only in the symbols they use** (step 40). On real specs the read step lists a
general and a specific symbol for one outcome, the eight translations pick
different ones, and the rule was ambiguous or rejected. Step 3 now accepts
such a rule with the strongest translation that more than half of the usable
ones entail (`formalize._try_symbol_vote`, 5.1). Two translations with the same symbols
and two meanings are never voted on: that is two readings of the words. No
prompt changes. On held-out `real3/`, run twice each way, the rules of no use
to the checks are 28% and 36%, against 54% and 62%; on held-out `eval18/` the
planted conflicts (18 of 18), gaps (18 of 18) and ambiguities (11 of 36) are
found as often either way (E26). The price: a voted rule can say less than
its words, a split that the vote settles is no longer asked about (5 of the
36 planted rules of `eval18/` were voted on, 1 was still reported), and the
real specs get more conflicts between a rule and its special case.

Decided on 2026-11-25: **a symbol list with a name that is not a word is
repaired, not refused** (step 39). The read step keeps the spelling of what
the document gives in quotes, and our code ended the run after three such
lists: 24 of 179 runs on specs written like real ones. Now a name or a value
that is not a word is made one, a value that is another name gets the name
of its symbol in front, and an enum with one value becomes a yes/no symbol
(`formalize._usable`). No prompt changes, and none of the 3,897 saved symbol
lists does. On held-out `eval17/` 48 of 48 runs finish, 7 of 48 before, with
22 of 24 planted conflicts and 10 of 12 planted gaps found (E25).

Decided on 2026-11-25: **a rule whose chosen translation demands nothing is
rejected; reading a long document in pieces is taken out again** (step 38).
On real specs the read step lists no symbol for many outcomes, and the
translation then says `... => true`; eight such answers agree, and the rule
was accepted (45 of 366 rules in E23). Step 3 now rejects it, marks it
`empty`, and the report lists it as not checked. Reading a document of more
than 2,500 characters in pieces, each with the symbols so far, was built
with it and tested on held-out `eval16/` and on a second real batch (E24).
It gave the real rules their symbols. But the rule set before the test asked
for no more runs that stop, and more did (3 of 16 against 1 and 2, 8 of 48
against 6), because every piece is one more read answer that can have an
unusable symbol list. The gain in usable rules (44% of no use against 57%
and 47%) is no larger than the difference between two runs of the old
design, and our own long documents got conflicts that nobody planted (T28).
The code is in commit 97a74af.

Decided on 2026-11-25: **the read step of `--incremental` is told to read a
new rule by its own words** (step 35). On `eval14/` that way had lost a
conflict because the read step, shown the saved symbols, tied a rule about a
state to a saved event: as its trigger, and in the description of its new
symbol. Three sentences in the prompt addition `READ_MORE` forbid both. On the
development sets the conflicts found went from 50 to 54 of 54 and from 35 to
36 of 36 (T25). On held-out `eval15/` the rule set before the test was met:
72 of 72 against 71 with the old sentence, the same gaps, nothing about clean
changes (E21). So they stay. They did not remove the cause, which is written
down as a limit (research.md 4.5). The same day **the wording prompt got a
paragraph for a finding that depends on a reading**: in 5 of 5 reports the
text is now about the gap or the conflict, names the other reading in one
sentence, and does not ask "Which did you mean?" (E21).

Decided on 2026-11-24: **checking a change on a saved model of the specs is
an option, `--incremental`; the full run stays the default** (step 34, 5.10).
The rule was set before the test: the new way becomes the default only if it
finds as much. On held-out `eval14/` it found 50 of the 54 planted conflicts
against 54, and the same 36 of 36 gaps, for 9 requests to the LLM for a change
against 68 (E20). It is the cheaper way, not the better one.

Decided on 2026-11-24: **what a change removes stays in the merged document,
apart** (step 33, 5.10). The removed scenarios are formalized with the rest
and taken out before the checks; for each, Z3 is asked whether its own
situation is still covered. On held-out `eval13/` the gap of a removed
requirement was reported as the change's in 18 of 18 runs, and the conflict
that the specs had before in 0 of 108 (E19). Nothing was lost on `eval11/`
(T23). Inside a rewritten requirement, a scenario with the same words now
counts as existing.

Decided on 2026-11-24: **an OpenSpec change is checked by merging it into the
specs and running the pipeline as it is** (5.10). The prompts did not change:
the scenario labels that our code writes into the merged document came back
as rule ids in 159 of 159 runs (T21, E17). Kept simple on purpose, at the
time: every scenario of a modified requirement counted as changed, nothing
was cached, and a gap opened by a removed requirement was not attributed to
the change. Steps 33 and 34, above, changed all three.

Time ("then", "after", "until") is not planned. The model is one snapshot,
or with `--whole-run` one run, with no order inside it.
