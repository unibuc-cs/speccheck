"""Tests for the questions of probe.py (formalize step 6) and the marks on doubtful conflicts.

They also check the findings that depend on the reading of an ambiguous rule. No LLM, no GPU:
a stand-in that answers by a fixed policy replaces the LLM, so the tests check what the code
does with the answers.
"""

from speccheck.checks import Switches, analyze, settled
from speccheck.explain import evidence, render
from speccheck.logic import Vocabulary
from speccheck.probe import FACT_SYSTEM, LINK_SYSTEM, QUESTION_SYSTEM, READINGS_SYSTEM, _examples, ask_about_each_rule

from shared import Counting, symbols

def ambiguities(findings):
    """Return only the ambiguity findings (a one-rule spec also has gaps)."""
    return [f for f in findings if f["type"] == "ambiguity"]


def conflicts(findings):
    return [f for f in findings if f["type"] == "conflict"]


class FakeLLM:
    """A stand-in for llm.LLM that answers by a fixed policy.

    readings      the other readings it proposes for every rule
    prefer        the reading text it says the words support, or None for "either"
    link_answers  its answers to link questions, in order
    fact_answers  fact sentence -> its answer about that fact ("agrees" if not listed)
    """

    def __init__(self, readings=(), prefer=None, link_answers=(), fact_answers=None):
        self.readings = list(readings)
        self.prefer = prefer
        self.link_answers = list(link_answers)
        self.fact_answers = fact_answers or {}

    def ask(self, system, user, schema, samples=1, temperature=0.0):
        if system == READINGS_SYSTEM:
            return [{"readings": self.readings}]
        if system == LINK_SYSTEM:
            given, self.link_answers = self.link_answers[:samples], self.link_answers[samples:]
            return [{"reason": "", "answer": answer} for answer in given]
        if system == FACT_SYSTEM:
            sentence = user.split("Statement:\n")[1]
            return [{"reason": "", "answer": self.fact_answers.get(sentence, "agrees")}] * samples
        assert system == QUESTION_SYSTEM
        # The readings are shown as A and B, in both orders: answer with the
        # label of the preferred one, wherever it stands.
        if self.prefer is None:
            answer = "either"
        else:
            answer = "A" if f"Reading A: {self.prefer} [" in user else "B"
        return [{"reason": "", "answer": answer}] * samples


# ------------------------------------------------------------ doubtful conflicts


def test_a_conflict_the_facts_call_impossible_is_marked_doubtful():
    """A conflict that the facts call impossible is kept, but marked doubtful.

    "At least 24 hours" and "less than 24 hours" are two yes/no symbols here,
    and the solver can make both true, so it finds a situation where both
    rules apply. The fact that they exclude each other doesn't remove the
    conflict (facts never remove findings), but marks it as doubtful.
    """
    formal = {
        "symbols": symbols("at_least_24h", "less_than_24h", "fee"),
        "background": [{"id": "F1", "text": "", "formula": "(not (and at_least_24h less_than_24h))"}],
        "rules": [
            {"id": "B3", "antecedent": "at_least_24h", "consequent": "(not fee)"},
            {"id": "B4", "antecedent": "less_than_24h", "consequent": "fee"},
        ],
    }
    assert conflicts(analyze(formal)) == [
        {"type": "conflict", "rules": ["B3", "B4"],
         "when": {"at_least_24h": True, "less_than_24h": True}, "doubted_by": ["F1"]},
    ]


def test_a_conflict_that_needs_two_events_at_once_is_marked_doubtful():
    """A clash between a visitor signing up and a subscriber changing an address is marked doubtful.

    These are two events at once. One snapshot allows that, so the solver proves the clash.
    It's kept but marked, because requirements are written for one event at a time.
    """
    formal = {
        "symbols": symbols("signup", "address_changed", "email_sent", events=("signup", "address_changed")),
        "rules": [
            {"id": "R1", "antecedent": "signup", "consequent": "(not email_sent)"},
            {"id": "R5", "antecedent": "address_changed", "consequent": "email_sent"},
        ],
    }
    (conflict,) = conflicts(analyze(formal))
    assert conflict["simultaneous_events"] == ["address_changed", "signup"]

    # The same clash with one event and one state isn't marked.
    formal["symbols"] = symbols("signup", "address_changed", "email_sent", events=("signup",))
    (conflict,) = conflicts(analyze(formal))
    assert "simultaneous_events" not in conflict


def test_a_trigger_counts_even_when_the_translation_leaves_it_out():
    """A rule's trigger counts even when its translation is the count alone.

    "A connection attempt fails for the third time", translated as a count, looks like a state,
    so its clash with another event seems to need one event only. formalize._read named the event
    the rule reacts to (its trigger), so the conflict is marked: it needs two events at once.
    """
    formal = {
        "symbols": symbols("failed_connections", "connection_failed", "unblock_pressed", "blocked",
                           events=("connection_failed", "unblock_pressed"), numbers=("failed_connections",)),
        "rules": [
            {"id": "R1", "antecedent": "(= failed_connections 3)", "consequent": "blocked",
             "trigger": "connection_failed"},
            {"id": "R2", "antecedent": "unblock_pressed", "consequent": "(not blocked)",
             "trigger": "unblock_pressed"},
        ],
    }
    (conflict,) = conflicts(analyze(formal))
    assert conflict["simultaneous_events"] == ["connection_failed", "unblock_pressed"]
    del formal["rules"][0]["trigger"]  # without the trigger, it's a count and one event
    (conflict,) = conflicts(analyze(formal))
    assert "simultaneous_events" not in conflict


def test_one_rule_reacting_to_an_event_is_not_two_events():
    """A conflict in which only one rule reacts to an event needs one event, and isn't doubted.

    D2 reacts to the owner's confirmation. D4 always applies (soft deletion).
    "deleted" is marked as an event and is in D4's antecedent, but D4 doesn't react to it.
    """
    formal = {
        "symbols": symbols("confirmed", "deleted", "removed", "retained", events=("confirmed", "deleted")),
        "background": [{"id": "F1", "text": "", "formula": "(=> removed (not retained))"}],
        "rules": [
            {"id": "D2", "antecedent": "confirmed", "consequent": "removed", "trigger": "confirmed"},
            {"id": "D4", "antecedent": "deleted", "consequent": "retained", "trigger": ""},
        ],
    }
    (conflict,) = conflicts(analyze(formal))
    assert conflict["rules"] == ["D2", "D4"] and "simultaneous_events" not in conflict


# ------------------------------------------------------------------- readings


def formal_with_one_rule(status="accepted", alternative=None):
    """Return a model with one rule: a fine is due on a loan of exactly 14 days (one possible reading)."""
    rule = {"id": "L5", "text": "WHEN a member has had a book on loan for 14 days, add a fine.",
            "status": status, "reading": "exactly 14 days",
            "antecedent": "(= loan_days 14)", "consequent": "fine_added"}
    if alternative:
        rule["alternative"] = alternative
    return {
        "symbols": [{"name": "loan_days", "sort": "Int", "values": [], "description": "days on loan"},
                    *symbols("fine_added")],
        "background": [],
        "rules": [rule],
    }


# The other readings that the stand-in proposes: one that differs, one that only
# rewrites the translation and must be dropped, and one that's malformed.
AT_LEAST = {"reading": "14 days or more", "antecedent": "(>= loan_days 14)", "consequent": "fine_added"}
READINGS = [
    AT_LEAST,
    {"reading": "the same", "antecedent": "(= 14 loan_days)", "consequent": "fine_added"},
    {"reading": "broken", "antecedent": "(>= loan_days", "consequent": "fine_added"},
]


def test_a_rule_is_ambiguous_when_the_words_do_not_decide():
    formal = formal_with_one_rule()
    ask_about_each_rule(FakeLLM(READINGS, prefer=None), formal, Vocabulary(formal["symbols"]), "", temperature=0.7)

    (probe,) = formal["rules"][0]["probes"]  # the rewrite and the malformed one are dropped
    assert probe["answers"] == {"translation": 0, "other": 0, "either": 8}
    # The only situation where the readings differ: 15 days or more, no fine.
    (situation,) = probe["situations"]
    assert situation["when"]["fine_added"] is False and situation["when"]["loan_days"] > 14

    (finding,) = ambiguities(analyze(formal))
    assert finding["found_by"] == "questions"
    # The experiments can switch the questions off.
    assert ambiguities(analyze(formal, use=Switches(questions=False))) == []


def test_answers_for_the_translation_confirm_it():
    formal = formal_with_one_rule()
    ask_about_each_rule(FakeLLM(READINGS, prefer="exactly 14 days"), formal, Vocabulary(formal["symbols"]),
             "", temperature=0.7)
    assert formal["rules"][0]["probes"][0]["answers"] == {"translation": 8, "other": 0, "either": 0}
    assert ambiguities(analyze(formal)) == []
    assert settled(formal["rules"][0])["antecedent"] == "(= loan_days 14)"


def test_answers_for_the_other_reading_make_the_rule_ambiguous():
    """A rule whose words support the other reading becomes ambiguous, and its translation isn't silently replaced.

    The 8 samples agree on "exactly 14", but the words support "14 or more": the author is asked.
    """
    formal = formal_with_one_rule()
    ask_about_each_rule(FakeLLM(READINGS, prefer="14 days or more"), formal, Vocabulary(formal["symbols"]),
             "", temperature=0.7)
    assert formal["rules"][0]["probes"][0]["answers"] == {"translation": 0, "other": 8, "either": 0}
    (finding,) = ambiguities(analyze(formal))
    assert finding["found_by"] == "questions"



def test_a_split_in_the_samples_is_settled_by_the_words():
    """When the samples split between two readings, the question decides between them."""
    formal = formal_with_one_rule(status="ambiguous", alternative=AT_LEAST)
    # Nothing is proposed for a rule whose samples split: its second group is the other reading.
    ask_about_each_rule(FakeLLM(readings=[], prefer="exactly 14 days"), formal, Vocabulary(formal["symbols"]),
             "", temperature=0.7)
    assert [p["reading"] for p in formal["rules"][0]["probes"]] == ["14 days or more"]
    assert ambiguities(analyze(formal)) == []                       # the words decide, so the split was noise
    assert len(ambiguities(analyze(formal, use=Switches(questions=False)))) == 1  # as the samples left it


# ---------------------------------------------- a value given as an example


def formal_with_an_example(status="accepted", alternative=None):
    """Return a model with one rule that gives a value as an example: a file like setup.exe is rejected."""
    rule = {"id": "U4", "text": "WHEN a file like `setup.exe` is uploaded THEN the shop rejects the upload",
            "status": status, "reading": "setup.exe is rejected",
            "antecedent": "(= file setup_exe)", "consequent": "upload_rejected"}
    if alternative:
        rule["alternative"] = alternative
    return {"symbols": [{"name": "file", "sort": "Enum", "values": ["setup_exe", "poster_pdf", "bundle_zip"],
                         "description": "the uploaded file"}, *symbols("upload_rejected")],
            "background": [], "rules": [rule]}


# Every program file, a guess at "files like setup.exe": the same as the translation for setup.exe itself.
PROGRAMS = {"reading": "every program file is rejected",
            "antecedent": "(or (= file setup_exe) (= file bundle_zip))", "consequent": "upload_rejected"}
ACCEPTED = {"reading": "setup.exe is accepted", "antecedent": "(= file setup_exe)", "consequent": "(not upload_rejected)"}


def test_a_reading_that_differs_only_off_the_example_is_not_asked_about():
    formal = formal_with_an_example()
    ask_about_each_rule(FakeLLM([PROGRAMS, ACCEPTED]), formal, Vocabulary(formal["symbols"]), "", temperature=0.7)
    assert [probe["reading"] for probe in formal["rules"][0]["probes"]] == ["setup.exe is accepted"]


def test_the_second_group_of_a_split_is_asked_about_even_off_the_example():
    formal = formal_with_an_example(status="ambiguous", alternative=PROGRAMS)
    ask_about_each_rule(FakeLLM(), formal, Vocabulary(formal["symbols"]), "", temperature=0.7)
    assert [probe["reading"] for probe in formal["rules"][0]["probes"]] == ["every program file is rejected"]


def test_the_values_given_as_examples():
    def enum(name, *values, spellings=None):
        return {"name": name, "sort": "Enum", "values": list(values), **({"spellings": spellings} if spellings else {})}

    payment = [enum("payment_method", "card", "bank_transfer")]
    assert _examples("WHEN a payment such as a card payment is declined", payment) == [("payment_method", "card")]
    assert _examples("WHEN a vehicle, for example a car, boards", [enum("vehicle", "car", "van")]) == [("vehicle", "car")]
    assert _examples("WHEN a visitor, e.g. a student, enters", [enum("visitor", "student", "member")]) == [
        ("visitor", "student")]
    assert _examples("WHEN a dog like a great dane is checked in", [enum("breed", "beagle", "great_dane")]) == [
        ("breed", "great_dane")]
    # In a list where two spellings would merge, a value matches its own spelling only.
    names = [enum("change_name", "add_hyphen_auth", "add_hyphen_auth_exclamation_mark",
                  spellings={"add_hyphen_auth": "add-auth", "add_hyphen_auth_exclamation_mark": "add-auth!"})]
    assert _examples("WHEN a change name like add-auth! is validated", names) == [
        ("change_name", "add_hyphen_auth_exclamation_mark")]
    assert _examples("WHEN a payment by card is declined", payment) == []


# ------------------------------------------- findings that depend on a reading


def test_a_conflict_that_the_other_reading_adds_or_removes_is_named():
    """Whichever reading the checks use, the report names the conflict that the other reading adds or removes.

    L5 is ambiguous: a fine at exactly 14 days, or from 14 days on. L6 says
    that a loan of 20 days has no fine. With "exactly 14" the two never apply
    together. With "14 or more" they clash at 20 days.
    """
    no_fine_at_20 = {"id": "L6", "text": "", "status": "accepted",
                     "antecedent": "(= loan_days 20)", "consequent": "(not fine_added)"}

    # The checks use "exactly 14": no conflict, but the other reading has one.
    formal = formal_with_one_rule(status="ambiguous", alternative=AT_LEAST)
    formal["rules"].append(no_fine_at_20)
    findings = analyze(formal)
    assert conflicts(findings) == []
    (ambiguity,) = ambiguities(findings)
    assert ambiguity["other_reading"]["adds"] == [["L5", "L6"]]
    assert ambiguity["other_reading"]["removes"] == []
    assert "a conflict between L5, L6 appears" in evidence(ambiguity, formal)

    # The checks use "14 or more": the conflict is found, and marked.
    exactly = {"reading": "exactly 14 days", "antecedent": "(= loan_days 14)", "consequent": "fine_added"}
    formal = formal_with_one_rule(status="ambiguous", alternative=exactly)
    formal["rules"][0].update(AT_LEAST)
    formal["rules"].append(no_fine_at_20)
    findings = analyze(formal)
    (conflict,) = conflicts(findings)
    assert conflict["depends_on_reading"] == {"L5": "exactly 14 days"}
    assert ambiguities(findings)[0]["other_reading"]["removes"] == [["L5", "L6"]]
    # "A loan of 20 days" is also a special case of "14 days or more", and the title says both.
    assert "Conflict (depends on the reading of L5, L6 is a special case of L5)" in render(findings, [formal], "loans")

    # The experiments can switch this off: the findings then say nothing about the other reading.
    plain = analyze(formal, use=Switches(readings=False))
    assert "depends_on_reading" not in conflicts(plain)[0] and "other_reading" not in ambiguities(plain)[0]


def test_a_gap_that_the_other_reading_covers_is_named():
    """For "WHEN motion is detected at night, switch the lamp on", the gap the other reading covers is named.

    Must it be night? Reading 1 needs motion and night, so there are two gaps:
    "motion, and it is not night" and "no motion". With reading 2 (motion is
    enough) a rule applies in the first, so only that gap depends on the reading.
    """
    formal = {
        "symbols": symbols("motion", "night", "lamp_on", events=("motion",)),
        "background": [],
        "rules": [{"id": "A1", "text": "", "status": "ambiguous", "reading": "motion at night",
                   "antecedent": "(and motion night)", "consequent": "lamp_on",
                   "alternative": {"reading": "any motion", "antecedent": "motion",
                                   "consequent": "lamp_on"}}],
    }
    findings = analyze(formal)
    gaps = {tuple(f["when"].items()): f.get("depends_on_reading") for f in findings if f["type"] == "gap"}
    assert gaps == {(("motion", True), ("night", False)): {"A1": "any motion"}, (("motion", False),): None}
    (ambiguity,) = ambiguities(findings)
    assert ambiguity["other_reading"] == {"removes": [], "adds": [], "covers_gaps": 1}
    assert "Gap (depends on the reading of A1)" in render(findings, [formal], "lamp")


def test_ambiguities_that_change_another_finding_come_first():
    """An ambiguity that changes another finding comes before M1, whose readings touch no other rule."""
    formal = formal_with_one_rule(status="ambiguous", alternative=AT_LEAST)
    formal["symbols"] += symbols("third_visit", "badge", "email")
    formal["rules"] = [
        {"id": "M1", "text": "", "status": "ambiguous", "reading": "a badge",
         "antecedent": "third_visit", "consequent": "badge",
         "alternative": {"reading": "a badge and an email", "antecedent": "third_visit",
                         "consequent": "(and badge email)"}},
        *formal["rules"],
        {"id": "L6", "text": "", "status": "accepted",
         "antecedent": "(= loan_days 20)", "consequent": "(not fine_added)"},
    ]
    first, second = ambiguities(analyze(formal))
    assert (first["rule"], second["rule"]) == ("L5", "M1")
    assert second["other_reading"] == {"removes": [], "adds": [], "covers_gaps": 0}
    assert "changes no conflict and no gap" in evidence(second, formal)


# ---------------------------------------------------------------------- links


def formal_with_a_link():
    """Return a model where D2 demands `removed`, a symbol no other rule uses, and a link says what it means."""
    return {
        "symbols": symbols("confirmed", "removed", "retained"),
        "background": [{"id": "F1", "text": "", "formula": "(=> (and confirmed removed) (not retained))",
                        "restates": "D2", "antecedent": "confirmed", "consequent": "(not retained)"}],
        "rules": [
            {"id": "D2", "text": "WHEN deletion is confirmed, remove the record.", "status": "rejected",
             "antecedent": "confirmed", "consequent": "removed"},
            {"id": "D4", "text": "Retain all records.", "status": "rejected",
             "antecedent": "true", "consequent": "retained"},
        ],
    }


def accept_all(formal):
    """Mark every rule accepted. They're "rejected" above only so that no readings are probed."""
    for rule in formal["rules"]:
        rule["status"] = "accepted"


def test_a_link_the_answers_confirm_is_used():
    formal = formal_with_a_link()
    # Situation: deletion confirmed, record still retained. Can D2 be fully
    # obeyed while the record is retained? Most answers say it's impossible.
    ask_about_each_rule(FakeLLM(link_answers=["impossible"] * 7 + ["possible"]), formal,
             Vocabulary(formal["symbols"]), "", temperature=0.7)
    check = formal["background"][0]["check"]
    assert check["when"] == {"confirmed": True, "retained": True}
    assert check["verdict"] == "confirmed"
    accept_all(formal)
    assert [c["rules"] for c in conflicts(analyze(formal))] == [["D2", "D4"]]


def formal_with_a_wrong_fact():
    """Return a model where D4 retains deleted records, and two voted facts say they aren't retained.

    F1 is right ("a removed record is not retained"). F3 is wrong for this spec
    ("a deleted property has its record removed"). Together they make D4
    impossible to obey, which hides the clash of D2 ("remove") and D4.
    """
    return {
        "symbols": symbols("confirmed", "deleted", "removed", "retained"),
        "background": [
            {"id": "F1", "text": "A removed record is not retained.", "formula": "(=> removed (not retained))"},
            {"id": "F3", "text": "A deleted property has its record removed.", "formula": "(=> deleted removed)"},
        ],
        "rules": [
            {"id": "D2", "text": "WHEN deletion is confirmed, remove the record.", "status": "accepted",
             "reading": "", "antecedent": "confirmed", "consequent": "removed"},
            {"id": "D4", "text": "Soft deletion: retain the records of deleted properties.", "status": "accepted",
             "reading": "", "antecedent": "deleted", "consequent": "retained"},
        ],
    }


def test_a_fact_the_requirement_contradicts_is_left_out():
    formal = formal_with_a_wrong_fact()
    assert conflicts(analyze(formal)) == []  # the wrong fact hides the clash
    ask_about_each_rule(FakeLLM(fact_answers={"A deleted property has its record removed.": "contradicts"}),
             formal, Vocabulary(formal["symbols"]), "", temperature=0.7)
    f1, f3 = formal["background"]
    assert f1["check"]["verdict"] == "confirmed" and f3["check"]["verdict"] == "rejected"
    assert f3["check"]["against"] == "D4"
    (conflict,) = conflicts(analyze(formal))
    assert conflict["rules"] == ["D2", "D4"] and conflict["facts"] == ["F1"]


def test_facts_the_requirement_agrees_with_are_kept():
    formal = formal_with_a_wrong_fact()
    ask_about_each_rule(FakeLLM(), formal, Vocabulary(formal["symbols"]), "", temperature=0.7)
    assert [fact["check"]["verdict"] for fact in formal["background"]] == ["confirmed", "confirmed"]
    assert conflicts(analyze(formal)) == []


def test_a_link_the_answers_do_not_confirm_is_left_out():
    formal = formal_with_a_link()
    ask_about_each_rule(FakeLLM(link_answers=["impossible"] * 3 + ["possible"] * 4 + ["unclear"]), formal,
             Vocabulary(formal["symbols"]), "", temperature=0.7)
    assert formal["background"][0]["check"]["verdict"] == "rejected"
    accept_all(formal)
    assert conflicts(analyze(formal)) == []
    # Without link checks the link is used, and the conflict comes back.
    assert [c["rules"] for c in conflicts(analyze(formal, use=Switches(link_checks=False)))] == [["D2", "D4"]]


# ------------------------------------------------------- the count of answers


def test_each_of_the_three_questions_draws_as_many_answers_as_are_set():
    def drawn(formal: dict, llm, system: str) -> list[int]:
        llm = Counting(llm)
        ask_about_each_rule(llm, formal, Vocabulary(formal["symbols"]), "", temperature=0.7, samples=4)
        return [count for asked, count in llm.drawn if asked == system]

    # A reading: 4 answers in all, spread over its situations and the two orders.
    assert sum(drawn(formal_with_one_rule(), FakeLLM(READINGS), QUESTION_SYSTEM)) == 4
    assert drawn(formal_with_a_link(), FakeLLM(link_answers=["impossible"] * 4), LINK_SYSTEM) == [4]
    assert drawn(formal_with_a_wrong_fact(), FakeLLM(), FACT_SYSTEM) == [4, 4]  # F1 and F3
