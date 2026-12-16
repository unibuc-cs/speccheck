"""Tests for probe.words: does a conflict of two rules hold in the words of the two?
No LLM, no GPU: the LLM is a stand-in with fixed answers.
"""

from speccheck.checks import Switches, analyze, is_doubtful
from speccheck.explain import evidence, render
from speccheck.probe import WORDS_SYSTEM, words

NAMES = ("board_called", "board_succeeded", "asks_v4_and_v9", "v9_flagged", "v4_boarded", "night_run", "deck_named")

# The formula of the guard has lost "for a vehicle that is flagged": it forbids every boarding.
GUARD = {"id": "R2", "antecedent": "board_called", "consequent": "(not board_succeeded)",
         "text": "WHEN any call of board_vehicle is made THEN it never succeeds for a vehicle that is flagged by customs"}
PAIR = {"id": "R6", "antecedent": "(and asks_v4_and_v9 v9_flagged)", "consequent": "(and board_called board_succeeded v4_boarded)",
        "text": "WHEN lena asks to board vehicles v4 and v9 while v9 is flagged by customs THEN v4 is boarded AND v9 is not boarded"}
DECK = {"id": "R7", "antecedent": "(and board_succeeded night_run)", "consequent": "deck_named",
        "text": "WHEN a call of board_vehicle succeeds in a night run THEN the answer names the deck"}


def formal(rules: list[dict]) -> dict:
    return {"symbols": [{"name": name, "sort": "Bool", "values": [], "description": f"about {name}", "event": False}
                        for name in NAMES],
            "background": [],
            "rules": [{"status": "accepted", **rule} for rule in rules]}


class FakeLLM:
    """Stands in for llm.LLM: every answer is `answer`."""

    def __init__(self, answer: str):
        self.answer, self.prompts = answer, []

    def ask(self, system, user, schema, samples=1, temperature=0.0):
        assert system == WORDS_SYSTEM
        self.prompts.append(user)
        return [{"a_says": "no boarding succeeds for a flagged vehicle", "b_says": "v4 is boarded, v9 is not",
                 "together": "v4 is not flagged, so boarding it obeys both", "answer": self.answer}] * samples


def conflicts(model: dict, **options) -> list[dict]:
    return [f for f in analyze(model, use=Switches(**options)) if f["type"] == "conflict"]


def test_a_conflict_of_two_rules_is_asked_about_and_is_doubtful_if_the_words_keep_them_apart():
    model = formal([GUARD, PAIR])
    (conflict,) = conflicts(model)
    assert conflict["rules"] == ["R2", "R6"] and not is_doubtful(conflict)
    llm = FakeLLM("apart")
    words(llm, model, temperature=0.7)
    assert llm.prompts == [f"Requirement A:\n{GUARD['text']}\n\nRequirement B:\n{PAIR['text']}\n\n"
                           "The situation in which the program says they cannot both be obeyed:\n"
                           "- TRUE: asks_v4_and_v9 (about asks_v4_and_v9)\n"
                           "- TRUE: v9_flagged (about v9_flagged)"]
    assert model["word_pairs"] == [{"rules": ["R2", "R6"], "answers": {"clash": 0, "apart": 8, "unclear": 0},
                                    "said": "v4 is not flagged, so boarding it obeys both"}]
    (conflict,) = conflicts(model)
    assert is_doubtful(conflict) and conflict["apart_in_words"]["answers"] == "8/8"
    assert ("the model says that they do not (8/8 answers): v4 is not flagged, so boarding it obeys both"
            in evidence(conflict, model))
    assert "doubtful: as they are written, the two requirements do not clash" in render([conflict], [model], "t")
    # Without the answers of probe.words.
    (conflict,) = conflicts(model, words=False)
    assert not is_doubtful(conflict)


def test_answers_that_say_clash_leave_the_conflict_as_it_is():
    model = formal([GUARD, PAIR])
    words(FakeLLM("clash"), model, temperature=0.7)
    assert model["word_pairs"][0]["answers"] == {"clash": 8, "apart": 0, "unclear": 0}
    (conflict,) = conflicts(model)
    assert not is_doubtful(conflict) and "apart_in_words" not in conflict


def test_asked_again_the_earlier_answers_do_not_decide_what_is_asked():
    model = formal([GUARD, PAIR])
    words(FakeLLM("apart"), model, temperature=0.7)
    llm = FakeLLM("clash")
    words(llm, model, temperature=0.7)  # the conflict is doubtful by now, and is asked about all the same
    assert len(llm.prompts) == 1 and model["word_pairs"][0]["answers"]["clash"] == 8


def test_for_a_change_only_the_conflicts_with_one_of_its_rules_are_asked_about():
    model = formal([GUARD, PAIR])
    llm = FakeLLM("apart")
    words(llm, model, temperature=0.7, first={"R99"})
    assert llm.prompts == [] and model["word_pairs"] == []
    words(llm, model, temperature=0.7, first={"R6"})
    assert len(llm.prompts) == 1


def test_no_conflict_no_question():
    model = formal([DECK, PAIR])
    llm = FakeLLM("apart")
    words(llm, model, temperature=0.7)
    assert conflicts(model) == [] and llm.prompts == [] and model["word_pairs"] == []


def test_a_conflict_draws_as_many_answers_as_are_set(counting):
    model, llm = formal([GUARD, PAIR]), counting(FakeLLM("clash"))
    words(llm, model, temperature=0.7, samples=4)
    assert [count for _, count in llm.drawn] == [4]
