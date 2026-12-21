"""Tests for the prompts of a spec about whole runs (formalize.READ_RUN, FACTS_RUN). No LLM, no GPU."""

from speccheck.formalize import (FACTS_RUN, FACTS_SYSTEM, READ_AGAIN, READ_MORE, READ_RUN, READ_SYSTEM, _read,
                                 _read_again, formalize)
from speccheck.probe import READINGS_SYSTEM

from shared import symbols


class FakeLLM:
    """A stand-in for llm.LLM that keeps the system prompt of every call, and answers with one rule and one symbol."""

    def __init__(self):
        self.systems = []

    def ask(self, system, user, schema, samples=1, temperature=0.0, max_tokens=4096):
        self.systems.append(system)
        return [{"rules": [{"id": "R1", "text": "WHEN a call of ask_keeper is made THEN ...", "trigger": "ask_keeper_called"}],
                 "symbols": symbols("ask_keeper_called", events=("ask_keeper_called",))}]


def test_a_spec_about_moments_is_read_as_before():
    llm = FakeLLM()
    _read(llm, "the document")
    assert llm.systems == [READ_SYSTEM] and "whole runs" not in READ_SYSTEM


def test_a_spec_about_runs_is_told_that_a_symbol_is_a_fact_about_the_run():
    llm = FakeLLM()
    _read(llm, "the document", whole_run=True)
    assert llm.systems == [READ_SYSTEM + READ_RUN]
    assert "a fact about the run as a whole" in READ_RUN and "is being sent" in READ_RUN


def test_the_second_read_is_told_too():
    llm = FakeLLM()
    known = symbols("join_group_succeeded", events=("join_group_succeeded",))
    _read_again(llm, [{"id": "R1", "text": "WHEN ..."}], known, whole_run=True)
    _read_again(llm, [{"id": "R1", "text": "WHEN ..."}], known)
    assert llm.systems == [READ_SYSTEM + READ_RUN + READ_MORE + READ_AGAIN,
                           READ_SYSTEM + READ_MORE + READ_AGAIN]


class OrderLLM:
    """A stand-in for llm.LLM for a spec of one rule about an order: keeps the system prompt of every call."""

    def __init__(self):
        self.systems = []

    def ask(self, system, user, schema, samples=1, temperature=0.0, max_tokens=4096):
        self.systems.append(system)
        if system.startswith(READ_SYSTEM):
            return [{"rules": [{"id": "R1", "text": "WHEN a letter is sent THEN the payment was made before it",
                                "trigger": "letter_sent"}],
                     "symbols": symbols("letter_sent", "payment_before_letter", events=("letter_sent",))}]
        if system.startswith(FACTS_SYSTEM):
            return [{"facts": []}] * samples
        if system == READINGS_SYSTEM:
            return [{"readings": []}]
        return [{"reading": "", "antecedent": "letter_sent", "consequent": "payment_before_letter"}] * samples


def test_a_spec_about_runs_is_asked_for_the_facts_of_an_order():
    for whole_run, facts in ((False, FACTS_SYSTEM), (True, FACTS_SYSTEM + FACTS_RUN)):
        llm = OrderLLM()
        formalize(llm, "the document", whole_run=whole_run)
        assert [system for system in llm.systems if system.startswith(FACTS_SYSTEM)] == [facts]
    assert "before" in READ_RUN and "only once" in FACTS_RUN
