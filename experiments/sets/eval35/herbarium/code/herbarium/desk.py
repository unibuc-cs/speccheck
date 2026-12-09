"""The desk of the herbarium: four assistants that share the work on a request, and the rules a request runs under.

What an assistant decides to do comes from outside (a model, or a script in a test). The desk carries
each move out, or refuses it, and writes it into the log of the request.
"""

import tomllib
from dataclasses import dataclass
from pathlib import Path

from .store import Collection, Refused

LIMITS = tomllib.loads((Path(__file__).parent / "limits.toml").read_text(encoding="utf-8"))


@dataclass(frozen=True)
class Tool:
    name: str
    kind: str  # "look" (reads the collection) | "change" (changes it) | "signed" (changes it, and needs a signature)
    does: str  # what the tool does, as an assistant is told
    method: str  # the method of the Collection that it calls


@dataclass(frozen=True)
class Assistant:
    name: str
    does: str
    tools: tuple
    hands_over: bool = False  # may pass work on to another assistant


TOOLS = {tool.name: tool for tool in (
    Tool("find_sheets", "look", "Find the sheets of a species.", "find_sheets"),
    Tool("read_sheet", "look", "Read one sheet: species, label, place, type specimen or not.", "read_sheet"),
    Tool("list_loans", "look", "List the loans that are not closed.", "list_loans"),
    Tool("record_sheet", "change", "Take a new sheet into the collection.", "record_sheet"),
    Tool("correct_label", "change", "Replace the label of a sheet.", "correct_label"),
    Tool("shelve_sheet", "change", "Move a sheet from the freezer to its cabinet.", "shelve_sheet"),
    Tool("report_damage", "change", "Write a note about damage on a sheet.", "report_damage"),
    Tool("open_loan", "change", "Start a loan for an institution.", "open_loan"),
    Tool("add_to_loan", "change", "Put a sheet on an open loan.", "add_to_loan"),
    Tool("receive_loan", "change", "Take a sent loan back and close it.", "receive_loan"),
    Tool("ask_curator", "change", "Ask the curator to sign for a loan to be sent or a sheet to be discarded.", "ask_curator"),
    Tool("send_loan", "signed", "Send an open loan to its borrower.", "send_loan"),
    Tool("discard_sheet", "signed", "Take a sheet out of the collection for good.", "discard_sheet"),
)}

ASSISTANTS = {assistant.name: assistant for assistant in (
    Assistant("front", "Receives every request, shares the work out and asks the curator.", ("ask_curator", "list_loans"),
              hands_over=True),
    Assistant("catalogue", "Records new sheets and keeps the labels right.",
              ("find_sheets", "read_sheet", "record_sheet", "correct_label")),
    Assistant("loans", "Puts loans together, sends them and takes them back.",
              ("find_sheets", "read_sheet", "list_loans", "open_loan", "add_to_loan", "send_loan", "receive_loan")),
    Assistant("care", "Looks after the sheets: the freezer, the cabinets, damage.",
              ("read_sheet", "shelve_sheet", "report_damage", "discard_sheet")),
)}


class Desk:
    """One request, from the front assistant's first move to the last answer."""

    def __init__(self, collection: Collection, limits: dict = LIMITS):
        self.collection = collection
        self.limits = limits
        self.signed = False  # the curator signed for this request
        self.steps = 0  # tool calls of all assistants so far
        self.hand_overs = 0
        self.ended = "answered"  # or "out of steps"
        self.log: list[dict] = []

    def run(self, script: dict) -> list[dict]:
        """Carry out a request. ``script`` gives each assistant its moves in order: ``("use", tool, arguments)``,
        ``("hand", assistant, task)`` or ``("say", text)``. A request always begins with the front assistant."""
        self._turn("front", script, {name: 0 for name in ASSISTANTS})
        return self.log

    def _turn(self, name: str, script: dict, used: dict) -> None:
        assistant = ASSISTANTS[name]
        for move in script.get(name, []):
            if move[0] == "say":
                self.log.append({"who": name, "say": move[1]})
                return
            if move[0] == "hand":
                self._hand(assistant, move[1], script, used)
                continue
            # A tool call is a step. An assistant that has used up its own steps, or a request that has used up
            # the steps of all assistants together, gets no further call: the request ends as "out of steps".
            if used[name] >= self.limits["steps"]["per_assistant"] or self.steps >= self.limits["steps"]["per_request"]:
                self.ended = "out of steps"
                self.log.append({"who": name, "say": "out of steps"})
                return
            used[name] += 1
            self.steps += 1
            self.log.append({"who": name, "use": move[1], **self._use(assistant, move[1], move[2])})

    def _hand(self, assistant: Assistant, target: str, script: dict, used: dict) -> None:
        # Only an assistant marked ``hands_over`` passes work on. The others do their part and answer to
        # the assistant that gave them the work.
        if not assistant.hands_over:
            self.log.append({"who": assistant.name, "hand": target, "refused": "this assistant does not hand work over"})
            return
        # Handing work over is not a step, but a request allows only ``steps.hand_overs`` of them.
        if self.hand_overs >= self.limits["steps"]["hand_overs"]:
            self.log.append({"who": assistant.name, "hand": target, "refused": "too many hand-overs"})
            return
        self.hand_overs += 1
        self.log.append({"who": assistant.name, "hand": target})
        self._turn(target, script, used)

    def _use(self, assistant: Assistant, tool: str, arguments: dict) -> dict:
        # An assistant uses the tools in its own list and no others.
        if tool not in assistant.tools:
            return {"refused": f"{tool} is not a tool of {assistant.name}"}
        # A signed tool needs the curator's signature on the request. Only ``ask_curator`` puts it there,
        # and only when the curator signs; it then holds until the request ends.
        if TOOLS[tool].name in self.limits["sign_off"]["tools"] and not self.signed:
            return {"refused": f"{tool} needs the curator's signature"}
        try:
            result = getattr(self.collection, TOOLS[tool].method)(**arguments)
        except Refused as refusal:
            return {"refused": str(refusal)}
        if tool == "ask_curator" and result["signed"]:
            self.signed = True
        return {"result": result}
