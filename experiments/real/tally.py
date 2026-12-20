"""Show what the conflicts about the real changes rest on, and list those proven from the rules alone.

    python -m experiments.real.tally experiments/results/E23_real_batch1.json

As in `speccheck --change`, only the findings that involve the change count. The script prints
- what the conflicts rest on,
- how many changes have a conflict, a gap or an ambiguity about them,
- every conflict proven from the rules alone, with its rules and their formulas,
- every gap.
"""
import json
import sys
from collections import Counter
from pathlib import Path

from experiments.evaluate import DEFAULT, findings_of, merged_of
from speccheck.change import about_change, after_model, changed_rules
from speccheck.checks import is_doubtful


def main() -> None:
    data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    # per_case, not_accepted: by spec; plain: the conflicts that rest on no assumed fact
    rest, per_case, not_accepted, plain, gaps, rules_n, changed_n = Counter(), {}, {}, [], [], 0, 0
    for run in data["runs"]:
        if "models" not in run:
            continue
        merged = merged_of(data["specs"][run["spec"]])
        changed = [changed_rules(model, merged) for model in run["models"]]
        after = [after_model(model, merged) for model in run["models"]]
        models, findings = findings_of({**run, "models": after}, DEFAULT)
        rules = {rule["id"]: rule for rule in models[0]["rules"]}
        facts = {fact["id"]: fact for fact in models[0].get("background", [])}
        rules_n += len(rules)
        changed_n += len(changed[0])
        found = Counter()
        for finding in findings:
            if not about_change(finding, models, changed):
                continue
            found[finding["type"]] += 1
            if finding["type"] == "conflict":
                # A fact is a link (formalize._links), the answer to a question about two rules (it has
                # "between": probe.ask_demands_together, probe.ask_conditions_together,
                # probe.ask_demand_meets_condition), or a voted fact (formalize._agreed_facts).
                kinds = {"link" if "restates" in facts[fact] else "pair question" if "between" in facts[fact]
                         else "voted fact" for fact in finding.get("facts", [])}
                rest[" + ".join(sorted(kinds)) or "the rules alone"] += 1
                if not finding.get("facts"):
                    plain.append((run["spec"], finding, rules))
            if finding["type"] == "gap":
                gaps.append((run["spec"], finding))
        per_case[run["spec"]] = dict(found)
        not_accepted[run["spec"]] = sum(rule["status"] != "accepted" for rule in rules.values())
    print("runs:", len(per_case), "| rules:", rules_n, "| rules of the changes:", changed_n)
    print("conflicts about the change rest on:", dict(rest))
    print("changes with at least one conflict about them:", sum("conflict" in found for found in per_case.values()),
          "| with a gap:", sum("gap" in found for found in per_case.values()),
          "| with an ambiguity:", sum("ambiguity" in found for found in per_case.values()),
          "| with nothing:", sum(not found for found in per_case.values()))
    print("rules not accepted (ambiguous or rejected), all rules:", sum(not_accepted.values()))
    for spec, finding, rules in plain:
        print(f"\n-- from the rules alone: {spec} {finding['rules']} doubtful {is_doubtful(finding)} "
              f"| when {str(finding['when'])[:160]}")
        for rule_id in finding["rules"]:
            print(f"     {rule_id}: {rules[rule_id]['text'][:260]}")
            print(f"         {rules[rule_id]['antecedent'][:120]} => {rules[rule_id]['consequent'][:150]}")
    print()
    for spec, gap in gaps:
        print(f"gap in {spec[:44]} | event {gap.get('event')} | opened_by {gap.get('opened_by')} "
              f"| doubtful {is_doubtful(gap)} | when {str(gap['when'])[:170]}")


if __name__ == "__main__":
    main()
