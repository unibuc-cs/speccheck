"""Tests for the vote among a rule's translations that differ in their symbols. No LLM, no GPU.

The vote is formalize._try_symbol_vote, which _judge calls.
"""

from speccheck.formalize import _judge
from speccheck.logic import Vocabulary

from shared import symbols

SYMBOLS = symbols("move_succeeds", "message_shown", "summary_shown", "specs_updated", "failed_attempts",
                  "account_locked", numbers=("failed_attempts",))
VOCAB = Vocabulary(SYMBOLS)


def answers(*counted: tuple) -> list[dict]:
    """Return the translations of one rule, from (how often, antecedent, consequent) tuples."""
    return [{"reading": "", "antecedent": antecedent, "consequent": consequent}
            for count, antecedent, consequent in counted for _ in range(count)]


def test_translations_that_differ_in_symbols_vote_for_what_they_share():
    judged = _judge(VOCAB, answers((3, "move_succeeds", "message_shown"),
                                   (2, "move_succeeds", "(and message_shown summary_shown)"),
                                   (1, "move_succeeds", "(and message_shown specs_updated)"),
                                   (1, "move_succeeds", "(and message_shown specs_updated summary_shown)")))
    # Four meanings: without the vote the rule would be "rejected". All seven entail the first one.
    assert judged["clusters"] == [3, 2, 1, 1]
    assert (judged["status"], judged["consequent"], judged["voted"]) == ("accepted", "message_shown", "7/7")
    assert "alternative" not in judged


def test_the_strongest_translation_with_a_majority_is_chosen():
    # 5 of 8 say both outcomes. That has a majority by itself, and it's the stronger one.
    judged = _judge(VOCAB, answers((5, "move_succeeds", "(and message_shown summary_shown)"),
                                   (3, "move_succeeds", "message_shown")))
    assert (judged["status"], judged["consequent"], judged["voted"]) == ("accepted", "(and message_shown summary_shown)", "5/8")
    # 4 of 8 isn't more than half, so the vote takes what all eight entail: the message alone.
    judged = _judge(VOCAB, answers((4, "move_succeeds", "(and message_shown summary_shown)"),
                                   (4, "move_succeeds", "message_shown")))
    assert (judged["status"], judged["consequent"], judged["voted"]) == ("accepted", "message_shown", "8/8")


def test_two_readings_with_the_same_symbols_stay_a_question():
    judged = _judge(VOCAB, answers((5, "(= failed_attempts 5)", "account_locked"),
                                   (3, "(>= failed_attempts 5)", "account_locked")))
    assert judged["status"] == "ambiguous" and "voted" not in judged
    assert judged["alternative"]["antecedent"] == "(>= failed_attempts 5)"
    # Also when a third translation uses another symbol: the two readings are still there.
    judged = _judge(VOCAB, answers((4, "(= failed_attempts 5)", "account_locked"),
                                   (3, "(>= failed_attempts 5)", "account_locked"),
                                   (1, "(= failed_attempts 5)", "(and account_locked message_shown)")))
    assert judged["status"] != "accepted" and "voted" not in judged


def test_without_a_majority_nothing_changes():
    judged = _judge(VOCAB, answers((4, "move_succeeds", "message_shown"), (4, "move_succeeds", "summary_shown")))
    assert judged["status"] == "ambiguous" and "voted" not in judged


def test_a_vote_for_a_translation_that_demands_nothing_rejects_the_rule():
    judged = _judge(VOCAB, answers((5, "move_succeeds", "true"), (3, "move_succeeds", "message_shown")))
    assert judged["status"] == "rejected" and judged["empty"] is True and judged["voted"] == "8/8"


def test_translations_that_agree_do_not_vote():
    judged = _judge(VOCAB, answers((7, "move_succeeds", "message_shown"), (1, "move_succeeds", "summary_shown")))
    assert judged["status"] == "accepted" and "voted" not in judged
