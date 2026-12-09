"""The office of the lock: four roles share the work of one passage, and the rules a passage runs under.

What a role decides to do comes from outside (a model, or a script in a test). The office carries each move
out, or refuses it, and writes it into the record of the passage.
"""

from dataclasses import dataclass

from . import settings
from .chamber import Lock, Refused

ROLES = {
    "keeper": "Takes every request, speaks to the boats and passes the work on.",
    "gates": "Works the two gates and brings the boats in and out of the chamber.",
    "pumps": "Fills and drains the chamber.",
    "ledger": "Charges the tolls and keeps the day's record.",
}

# Work is passed along this table and no other way. A role that is not on the left passes nothing on: it does
# its part and gives the work back to the role it came from.
PASSES_TO = {
    "keeper": ("gates", "pumps", "ledger"),
    "gates": ("pumps",),
}


@dataclass(frozen=True)
class Tool:
    name: str
    kind: str  # "look" (changes nothing) | "change" | "keyed" (a change that needs the engineer's key)
    roles: tuple  # the roles that the tool is open to
    does: str  # what the tool does, as a role is told


TOOLS = {tool.name: tool for tool in (
    Tool("read_level", "look", ("keeper", "gates", "pumps"), "Read the water in the chamber, the open gate and the boats inside."),
    Tool("set_light", "change", ("keeper",), "Show a waiting boat a green or a red light."),
    Tool("call_engineer", "change", ("keeper",), "Ask the engineer on duty to turn the key for one keyed action."),
    Tool("open_gate", "change", ("gates",), "Open the upper or the lower gate."),
    Tool("close_gate", "change", ("gates",), "Close a gate."),
    Tool("admit_boat", "change", ("gates",), "Bring a waiting boat into the chamber."),
    Tool("release_boat", "change", ("gates",), "Let a boat out of the chamber through the open gate."),
    Tool("force_gate", "keyed", ("gates",), "Open a gate against the water, for a boat in distress."),
    Tool("fill_chamber", "change", ("pumps",), "Raise the water in the chamber to the level above the lock."),
    Tool("drain_chamber", "change", ("pumps",), "Lower the water in the chamber to the level below the lock."),
    Tool("charge_toll", "change", ("ledger",), "Charge a boat the toll of one passage."),
    Tool("issue_receipt", "change", ("ledger",), "Write a receipt for a boat that was charged."),
    Tool("log_passage", "change", ("ledger", "keeper"), "Write a boat that has been through into the day's record."),
    Tool("waive_toll", "keyed", ("ledger",), "Strike the toll that a boat was charged."),
)}


class Office:
    """One passage, from the keeper's first move to its last."""

    def __init__(self, lock: Lock, limits=settings):
        self.lock = lock
        self.limits = limits
        self.moves = {role: 0 for role in ROLES}  # the moves of each role in this passage so far
        self.calls: dict = {}  # tool -> its successful calls in this passage so far
        self.key = False  # the engineer turned the key, and no keyed call has used it yet
        self.ended = "answered"  # or "out of moves"
        self.record: list[dict] = []

    def run(self, script: dict) -> list[dict]:
        """Carry out a passage. ``script`` gives each role its moves in order: ``("use", tool, arguments)``,
        ``("pass", role)`` or ``("done",)``, which gives the work back. A passage always begins with the keeper.
        A role that gets work a second time goes on in its script where it stopped."""
        self._turn("keeper", script, {role: 0 for role in ROLES})
        return self.record

    def _turn(self, role: str, script: dict, at: dict) -> None:
        moves = script.get(role, [])
        while at[role] < len(moves) and self.ended == "answered":
            move = moves[at[role]]
            at[role] += 1
            if move[0] == "done":
                return
            # Using a tool is a move, and so is passing work on, whether it is carried out or refused. A role
            # that has made all its moves, or a passage that has used up the moves of all roles together, gets
            # no further move: the passage ends as "out of moves".
            if self.moves[role] >= self.limits.MOVES[role] or sum(self.moves.values()) >= self.limits.PASSAGE_MOVES:
                self.ended = "out of moves"
                self.record.append({"who": role, "say": "out of moves"})
                return
            self.moves[role] += 1
            if move[0] == "pass":
                if move[1] not in PASSES_TO.get(role, ()):
                    self.record.append({"who": role, "pass": move[1], "refused": f"the {role} does not pass work to the {move[1]}"})
                    continue
                self.record.append({"who": role, "pass": move[1]})
                self._turn(move[1], script, at)
                continue
            self.record.append({"who": role, "use": move[1], **self._use(role, move[1], move[2])})

    def _use(self, role: str, name: str, arguments: dict) -> dict:
        tool = TOOLS[name]
        # A tool is open to the roles that it names, and to no other role.
        if role not in tool.roles:
            return {"refused": f"{name} is not open to the {role}"}
        # A tool with a cap succeeds at most that often in one passage. A call beyond the cap is refused.
        if name in self.limits.CAPS and self.calls.get(name, 0) >= self.limits.CAPS[name]:
            return {"refused": f"{name} has reached its cap for this passage"}
        # A keyed tool is refused unless the engineer turned the key in this passage. The key is used up by the
        # keyed call that it lets through: a second keyed call needs the engineer again.
        if tool.kind == "keyed" and not self.key:
            return {"refused": f"{name} needs the engineer's key"}
        try:
            result = getattr(self.lock, name)(**arguments)
        except Refused as refusal:
            return {"refused": str(refusal)}
        self.calls[name] = self.calls.get(name, 0) + 1
        if tool.kind == "keyed":
            self.key = False
        if name == "call_engineer" and result["turned"]:
            self.key = True
        return {"result": result}
