"""The lock itself: the chamber, its two gates, the water, the boats and the tolls.

Every method is one thing that can be done at the lock. A method that cannot be done as things stand raises
``Refused`` with the reason, and changes nothing.
"""

from dataclasses import dataclass, field


class Refused(Exception):
    """What was asked cannot be done as things stand."""


@dataclass
class Lock:
    limits: object  # the settings of the lock
    waiting: dict = field(default_factory=dict)  # boat -> the side it waits on: "below" or "above"
    level: str = "low"  # the water in the chamber: "low" (as below the lock) or "high" (as above it)
    open_gate_name: str = ""  # "upper", "lower", or "" while both gates are closed
    inside: list = field(default_factory=list)  # the boats in the chamber
    through: list = field(default_factory=list)  # the boats that have left the chamber on the far side
    charged: list = field(default_factory=list)  # the boats that owe or paid the toll of this passage
    receipts: list = field(default_factory=list)
    record: list = field(default_factory=list)  # the day's record
    lights: dict = field(default_factory=dict)
    engineer_agrees: bool = True  # what the engineer on duty answers when asked

    def read_level(self) -> dict:
        """The water in the chamber, the gate that is open, and the boats inside."""
        return {"level": self.level, "open_gate": self.open_gate_name, "inside": list(self.inside)}

    def set_light(self, boat: str, colour: str) -> dict:
        """Show a waiting boat a light: green to come in, red to wait."""
        if boat not in self.waiting:
            raise Refused(f"{boat} is not waiting at the lock")
        self.lights[boat] = colour
        return {"boat": boat, "light": colour}

    def open_gate(self, gate: str) -> dict:
        """Open the upper or the lower gate.

        Refused unless the water in the chamber stands as high as the water outside that gate: high for the
        upper gate, low for the lower one. Refused while the other gate is open, so the two gates are never
        open together.
        """
        if self.open_gate_name not in ("", gate):
            raise Refused("the other gate is open")
        if self.level != {"upper": "high", "lower": "low"}[gate]:
            raise Refused(f"the water is not level at the {gate} gate")
        self.open_gate_name = gate
        return {"open_gate": gate}

    def force_gate(self, gate: str) -> dict:
        """Open a gate against the water, for a boat in distress.

        It does not look at the water. It is still refused while the other gate is open.
        """
        if self.open_gate_name not in ("", gate):
            raise Refused("the other gate is open")
        self.open_gate_name = gate
        self.level = {"upper": "high", "lower": "low"}[gate]  # the water runs through until it is level
        return {"open_gate": gate, "forced": True}

    def close_gate(self, gate: str) -> dict:
        """Close a gate. Closing a gate that is closed changes nothing."""
        if self.open_gate_name == gate:
            self.open_gate_name = ""
        return {"open_gate": self.open_gate_name}

    def fill_chamber(self) -> dict:
        """Let water in until the chamber is level with the canal above. Refused while a gate is open."""
        if self.open_gate_name:
            raise Refused("a gate is open")
        self.level = "high"
        return {"level": self.level}

    def drain_chamber(self) -> dict:
        """Let water out until the chamber is level with the canal below. Refused while a gate is open."""
        if self.open_gate_name:
            raise Refused("a gate is open")
        self.level = "low"
        return {"level": self.level}

    def admit_boat(self, boat: str) -> dict:
        """Bring a waiting boat into the chamber.

        Refused unless the gate on the boat's side is open: the lower gate for a boat that waits below, the
        upper gate for one that waits above. Refused when the chamber already holds ``BOATS_PER_LOCKING``
        boats.
        """
        if boat not in self.waiting:
            raise Refused(f"{boat} is not waiting at the lock")
        if self.open_gate_name != {"below": "lower", "above": "upper"}[self.waiting[boat]]:
            raise Refused("the gate on the boat's side is not open")
        if len(self.inside) >= self.limits.BOATS_PER_LOCKING:
            raise Refused("the chamber is full")
        del self.waiting[boat]
        self.inside.append(boat)
        return {"inside": list(self.inside)}

    def release_boat(self, boat: str) -> dict:
        """Let a boat out of the chamber through the gate that is open. Refused while both gates are closed."""
        if boat not in self.inside:
            raise Refused(f"{boat} is not in the chamber")
        if not self.open_gate_name:
            raise Refused("no gate is open")
        self.inside.remove(boat)
        self.through.append(boat)
        return {"through": list(self.through)}

    def charge_toll(self, boat: str) -> dict:
        """Charge a boat the toll of one passage.

        A boat is charged once in a passage: a second charge of the same boat is refused.
        """
        if boat in self.charged:
            raise Refused(f"{boat} is already charged")
        self.charged.append(boat)
        return {"boat": boat, "toll": self.limits.TOLL}

    def issue_receipt(self, boat: str) -> dict:
        """Write a receipt for a boat. Refused for a boat that was not charged."""
        if boat not in self.charged:
            raise Refused(f"{boat} was not charged")
        self.receipts.append(boat)
        return {"boat": boat, "receipt": len(self.receipts)}

    def waive_toll(self, boat: str) -> dict:
        """Strike the toll of a boat. Only a toll that was charged can be struck."""
        if boat not in self.charged:
            raise Refused(f"{boat} was not charged")
        self.charged.remove(boat)
        return {"boat": boat, "toll": 0}

    def log_passage(self, boat: str) -> dict:
        """Write a boat into the day's record. Refused for a boat that has not left the chamber on the far side."""
        if boat not in self.through:
            raise Refused(f"{boat} has not been through the lock")
        self.record.append(boat)
        return {"record": list(self.record)}

    def call_engineer(self, reason: str) -> dict:
        """Ask the engineer on duty to turn the key for one keyed action. The answer says whether the key was turned."""
        return {"reason": reason, "turned": self.engineer_agrees}
