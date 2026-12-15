"""What the test files share."""

import pytest


class Counting:
    """Wraps a stand-in for llm.LLM and notes how many answers each request asks for."""

    def __init__(self, llm):
        self.llm, self.drawn = llm, []  # drawn: (the system prompt, the count) of each request

    def ask(self, system, user, schema, samples=1, *more):
        self.drawn.append((system, samples))
        return self.llm.ask(system, user, schema, samples, *more)


@pytest.fixture
def counting():
    """The class Counting, to wrap the stand-in of a test file."""
    return Counting
