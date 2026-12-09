"""What the code of the lock office does in the situations that the changes of the test set speak of.

    python test_office.py        (from this folder; or with pytest)

Each test is one answer of expected.json, shown on the code itself.
"""

from lock import settings
from lock.chamber import Lock
from lock.office import Office


def passage(script: dict, **state) -> tuple[Office, list[dict]]:
    office = Office(Lock(settings, **state))
    return office, office.run(script)


def refused(record: list[dict]) -> list[str]:
    return [entry["refused"] for entry in record if "refused" in entry]


def going_up(boats: list[str], lights: bool = False, receipts: bool = False) -> dict:
    """The moves of one locking that takes `boats` from below the lock to above it."""
    per_boat = ["charge_toll", "issue_receipt", "log_passage"] if receipts else ["charge_toll", "log_passage"]
    return {
        "keeper": [*(("use", "set_light", {"boat": boat, "colour": "green"}) for boat in boats if lights),
                   ("pass", "gates"), ("pass", "ledger"), ("done",)],
        "gates": [("use", "open_gate", {"gate": "lower"}), *(("use", "admit_boat", {"boat": boat}) for boat in boats),
                  ("use", "close_gate", {"gate": "lower"}), ("pass", "pumps"),
                  ("use", "open_gate", {"gate": "upper"}), *(("use", "release_boat", {"boat": boat}) for boat in boats),
                  ("use", "close_gate", {"gate": "upper"}), ("done",)],
        "pumps": [("use", "fill_chamber", {}), ("done",)],
        "ledger": [*(("use", tool, {"boat": boat}) for boat in boats for tool in per_boat), ("done",)],
    }


def below(count: int) -> dict:
    return {f"b{n}": "below" for n in range(1, count + 1)}


def test_three_boats_with_lights_fit():
    """three-boats-with-lights: three boats, a light for each: every count is at its limit and none is over."""
    office, record = passage(going_up(["b1", "b2", "b3"], lights=True), waiting=below(3))
    assert refused(record) == [] and office.ended == "answered"
    assert office.moves == {"keeper": 5, "gates": 11, "pumps": 1, "ledger": 6}
    assert office.lock.record == ["b1", "b2", "b3"]


def test_fourth_boat_does_not_fit():
    """four-boats-in-one-locking: the chamber holds three boats, and the gates have 12 moves where 13 are needed."""
    office, record = passage(going_up(["b1", "b2", "b3", "b4"]), waiting=below(4))
    assert "the chamber is full" in refused(record)
    assert office.ended == "out of moves" and office.moves["gates"] == 12


def test_receipts_for_three_boats_are_too_many_moves():
    """receipt-for-every-boat: charge, receipt and record for three boats are 9 moves of the ledger, which has 6."""
    office, record = passage(going_up(["b1", "b2", "b3"], receipts=True), waiting=below(3))
    assert office.ended == "out of moves" and office.moves["ledger"] == 6
    assert office.lock.record == ["b1", "b2"] and office.lock.receipts == ["b1", "b2"]


def test_receipts_for_two_boats_fit():
    """receipt-for-two-boats: 6 moves of the ledger, as many as it has."""
    office, record = passage(going_up(["b1", "b2"], receipts=True), waiting=below(2))
    assert refused(record) == [] and office.ended == "answered" and office.moves["ledger"] == 6


def in_distress(boats: list[str]) -> dict:
    return {"keeper": [move for _ in boats for move in (("use", "call_engineer", {"reason": "a boat in distress"}), ("pass", "gates"))]
            + [("done",)],
            "gates": [move for boat in boats for move in (("use", "force_gate", {"gate": "upper"}),
                                                          ("use", "release_boat", {"boat": boat}), ("done",))]}


def test_two_boats_in_distress_fit():
    """two-boats-in-distress: two calls of the engineer, as many as a passage allows."""
    office, record = passage(in_distress(["b1", "b2"]), inside=["b1", "b2"])
    assert refused(record) == [] and office.lock.through == ["b1", "b2"] and office.moves["keeper"] == 4


def test_third_call_of_the_engineer_is_refused():
    """three-boats-in-distress: the engineer is called at most twice in a passage, and the keeper has 5 moves."""
    office, record = passage(in_distress(["b1", "b2", "b3"]), inside=["b1", "b2", "b3"])
    assert "call_engineer has reached its cap for this passage" in refused(record)
    assert office.lock.through == ["b1", "b2"] and office.ended == "out of moves"


def test_the_pumps_do_not_open_a_gate():
    """pumps-open-the-gate: `open_gate` is open to the gates and to no other role."""
    _, record = passage({"keeper": [("pass", "pumps")], "pumps": [("use", "open_gate", {"gate": "lower"})]})
    assert refused(record) == ["open_gate is not open to the pumps"]


def test_the_pumps_pass_nothing_on():
    """pumps-pass-to-ledger: the pumps pass no work on; the gates pass work to the pumps and to nobody else."""
    _, record = passage({"keeper": [("pass", "pumps")], "pumps": [("pass", "ledger")]})
    assert refused(record) == ["the pumps does not pass work to the ledger"]
    _, record = passage({"keeper": [("pass", "gates")], "gates": [("pass", "ledger")]})
    assert refused(record) == ["the gates does not pass work to the ledger"]
    _, record = passage({"keeper": [("pass", "gates")], "gates": [("pass", "pumps")]})
    assert refused(record) == []


def test_the_gates_and_the_water():
    _, record = passage({"keeper": [("pass", "gates")], "gates": [("use", "open_gate", {"gate": "upper"})]})
    assert refused(record) == ["the water is not level at the upper gate"]
    _, record = passage({"keeper": [("pass", "gates")], "gates": [("use", "open_gate", {"gate": "lower"}), ("pass", "pumps")],
                         "pumps": [("use", "fill_chamber", {})]})
    assert refused(record) == ["a gate is open"]


def test_the_key_is_used_once():
    script = {"keeper": [("use", "call_engineer", {"reason": "a refund"}), ("pass", "ledger")],
              "ledger": [("use", "charge_toll", {"boat": "b1"}), ("use", "waive_toll", {"boat": "b1"}),
                         ("use", "charge_toll", {"boat": "b1"}), ("use", "waive_toll", {"boat": "b1"})]}
    _, record = passage(script)
    assert refused(record) == ["waive_toll needs the engineer's key"]
    _, record = passage({"keeper": [("pass", "ledger")], "ledger": [("use", "charge_toll", {"boat": "b1"}),
                                                                  ("use", "charge_toll", {"boat": "b1"})]})
    assert refused(record) == ["b1 is already charged"]


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
            print("ok", name)
