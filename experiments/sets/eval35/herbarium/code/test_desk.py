"""What the code of the herbarium desk does in the situations that the changes of the test set speak of.

    python test_desk.py        (from this folder; or with pytest)

Each test is one answer of expected.json, shown on the code itself.
"""

import copy

from herbarium.desk import LIMITS, Desk
from herbarium.store import Collection, Sheet


def collection(**more) -> Collection:
    sheets = [Sheet(f"s{n}", "Salix alba") for n in range(1, 13)] + [Sheet("s13", "Salix alba", is_type=True)]
    return Collection(LIMITS, sheets, ["Kew"], **more)


def run(script: dict, limits: dict = LIMITS, **more) -> tuple[Desk, list[dict]]:
    desk = Desk(collection(**more), limits)
    return desk, desk.run(script)


def refused(log: list[dict]) -> list[str]:
    return [entry["refused"] for entry in log if "refused" in entry]


def test_catalogue_has_no_loan_tool():
    """catalogue-adds-to-loan: `add_to_loan` is not a tool of the catalogue assistant."""
    _, log = run({"front": [("hand", "catalogue", "")], "catalogue": [("use", "add_to_loan", {"loan": "l1", "number": "s1"})]})
    assert refused(log) == ["add_to_loan is not a tool of catalogue"]


def test_only_front_hands_over():
    """loans-hand-to-care: the loans assistant cannot hand work over; the front assistant can (care-after-return)."""
    _, log = run({"front": [("hand", "loans", "")], "loans": [("hand", "care", "")]})
    assert refused(log) == ["this assistant does not hand work over"]
    _, log = run({"front": [("hand", "loans", ""), ("hand", "care", "")]})
    assert refused(log) == []


def test_type_specimen_stays():
    """lend-type-specimens: a type specimen cannot be put on a loan."""
    _, log = run({"front": [("hand", "loans", "")],
                  "loans": [("use", "open_loan", {"borrower": "Kew"}), ("use", "add_to_loan", {"loan": "l1", "number": "s13"})]})
    assert refused(log) == ["sheet s13 is a type specimen and never leaves the building"]


def loan_of(count: int) -> dict:
    """A request that lends `count` sheets: the curator is asked, then the loans assistant does the rest."""
    adds = [("use", "add_to_loan", {"loan": "l1", "number": f"s{n}"}) for n in range(1, count + 1)]
    return {"front": [("use", "ask_curator", {"summary": "a loan"}), ("hand", "loans", "")],
            "loans": [("use", "open_loan", {"borrower": "Kew"}), *adds, ("use", "send_loan", {"loan": "l1"})]}


def test_a_loan_in_one_request():
    """loan-of-ten-at-once: opening, adding n sheets and sending are n + 2 steps of one assistant, and it has 6.
    loan-of-four-at-once: with 4 sheets the request ends with the loan sent."""
    desk, _ = run(loan_of(10))
    assert desk.ended == "out of steps" and desk.collection.loans["l1"].state == "open"
    desk, _ = run(loan_of(4))
    assert desk.ended == "answered" and desk.collection.loans["l1"].state == "sent"


def test_more_steps_for_an_assistant():
    """raise-assistant-steps: with 12 steps for an assistant a loan of 10 sheets is sent in one request."""
    limits = copy.deepcopy(LIMITS)
    limits["steps"]["per_assistant"] = 12
    desk, _ = run(loan_of(10), limits)
    assert desk.ended == "answered" and desk.collection.loans["l1"].state == "sent"


def test_returned_sheets_are_frozen():
    """care-after-return: the sheets of a loan that comes back are in the freezer until they are shelved."""
    desk, _ = run(loan_of(2))
    desk.collection.receive_loan("l1")
    assert desk.collection.sheets["s1"].place == "freezer"
    desk.collection.shelve_sheet("s1")
    assert desk.collection.sheets["s1"].place == "cabinet"


def test_sending_needs_the_signature():
    """A loan is not sent in a request in which the curator did not sign."""
    script = loan_of(1)
    script["front"] = script["front"][1:]
    _, log = run(script)
    assert refused(log) == ["send_loan needs the curator's signature"]
    _, log = run(loan_of(1), curator_signs=False)
    assert refused(log) == ["send_loan needs the curator's signature"]


if __name__ == "__main__":
    for name, test in sorted(globals().items()):
        if name.startswith("test_"):
            test()
            print("ok", name)
