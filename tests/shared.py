"""Helpers for the test files: symbol entries, the frame of a formal model, examples, and a stand-in that counts."""

from speccheck.change import with_examples


def symbols(*names: str, events: tuple = (), numbers: tuple = ()) -> list[dict]:
    """Return yes/no symbol entries (whole numbers for those in `numbers`), marking those in `events` as events."""
    return [{"name": name, "sort": "Int" if name in numbers else "Bool", "values": [],
             "description": f"about {name}", "event": name in events} for name in names]


def formal_model(names: tuple, rules: list[dict], facts: tuple = (), events: tuple = (),
                 situation: str | None = None) -> dict:
    """Return a formal model over yes/no symbols: every rule accepted, the assumed facts as formulas (F1, F2, ...).

    situation  "run" for a spec about whole runs, as formalize(whole_run=True) sets it
    """
    model = {"symbols": symbols(*names, events=events),
             "background": [{"id": f"F{n}", "text": fact, "formula": fact} for n, fact in enumerate(facts, start=1)],
             "rules": [{"status": "accepted", "text": "", **rule} for rule in rules]}
    return {**model, "situation": situation} if situation else model


def marked(model: dict, examples: tuple) -> dict:
    """Return the model with the rules named in `examples` marked as examples, as `--examples` marks them."""
    class Merged:  # stands in for change.Merged, of which only the scenarios are looked at
        scenarios = {rule["id"]: {"example": True} for rule in model["rules"] if rule["id"] in examples}

    return with_examples(model, Merged)


class Counting:
    """A wrapper around a stand-in for llm.LLM that notes how many answers each request asks for."""

    def __init__(self, llm):
        self.llm, self.drawn = llm, []  # drawn: (the system prompt, the count) of each request

    def ask(self, system, user, schema, samples=1, *more):
        self.drawn.append((system, samples))
        return self.llm.ask(system, user, schema, samples, *more)
