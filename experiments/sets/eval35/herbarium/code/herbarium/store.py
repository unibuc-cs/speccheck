"""The collection of a herbarium: sheets of pressed plants, and the loans of sheets to other institutions.

A sheet is in one place at a time: its ``cabinet``, the ``freezer``, or ``away`` on a loan.
"""

from dataclasses import dataclass, field


class Refused(Exception):
    """The collection does not allow what was asked. The assistant gets the reason as its answer."""


@dataclass
class Sheet:
    number: str
    species: str
    label: str = ""
    place: str = "cabinet"  # "cabinet" | "freezer" | "away"
    is_type: bool = False  # the type specimen of its species: the sheet the species was described from
    damage: list = field(default_factory=list)


@dataclass
class Loan:
    number: str
    borrower: str
    sheets: list = field(default_factory=list)
    state: str = "open"  # "open" (being put together) | "sent" | "closed" (received back)


class Collection:
    """The sheets, the loans, the institutions that may borrow, and whether the curator signs."""

    def __init__(self, limits: dict, sheets: list, institutions: list, curator_signs: bool = True):
        self.limits = limits
        self.sheets = {sheet.number: sheet for sheet in sheets}
        self.loans: dict[str, Loan] = {}
        self.institutions = set(institutions)
        self.curator_signs = curator_signs  # the curator's answer is data, so that a request can be repeated

    def _sheet(self, number: str) -> Sheet:
        if number not in self.sheets:
            raise Refused(f"there is no sheet {number}")
        return self.sheets[number]

    def _loan(self, number: str) -> Loan:
        if number not in self.loans:
            raise Refused(f"there is no loan {number}")
        return self.loans[number]

    def find_sheets(self, species: str) -> dict:
        """The numbers of the sheets of a species, in the order of their numbers. Sheets that are away are listed too."""
        return {"sheets": sorted(n for n, sheet in self.sheets.items() if sheet.species == species)}

    def read_sheet(self, number: str) -> dict:
        """One sheet: its species, label, place, and whether it is a type specimen."""
        sheet = self._sheet(number)
        return {"number": number, "species": sheet.species, "label": sheet.label, "place": sheet.place,
                "is_type": sheet.is_type}

    def record_sheet(self, species: str, label: str) -> dict:
        """Take a new sheet into the collection and return its number. A new sheet starts in the freezer:
        whatever comes into the building is frozen before it goes to a cabinet. Refused without a species."""
        if not species:
            raise Refused("a sheet needs a species")
        number = f"s{len(self.sheets) + 1}"
        self.sheets[number] = Sheet(number, species, label, place="freezer")
        return {"number": number, "place": "freezer"}

    def correct_label(self, number: str, label: str) -> dict:
        """Replace the label of a sheet. The species and the place of the sheet do not change."""
        self._sheet(number).label = label
        return {"number": number, "label": label}

    def shelve_sheet(self, number: str) -> dict:
        """Move a sheet from the freezer to its cabinet. Refused for a sheet that is not in the freezer."""
        sheet = self._sheet(number)
        if sheet.place != "freezer":
            raise Refused(f"sheet {number} is not in the freezer")
        sheet.place = "cabinet"
        return {"number": number, "place": "cabinet"}

    def report_damage(self, number: str, note: str) -> dict:
        """Write a note about damage on a sheet. The sheet stays where it is."""
        sheet = self._sheet(number)
        sheet.damage.append(note)
        return {"number": number, "notes": len(sheet.damage)}

    def discard_sheet(self, number: str) -> dict:
        """Take a sheet out of the collection for good. Refused for a type specimen and for a sheet that is away."""
        sheet = self._sheet(number)
        if sheet.is_type:
            raise Refused(f"sheet {number} is a type specimen and is never discarded")
        if sheet.place == "away":
            raise Refused(f"sheet {number} is away on a loan")
        del self.sheets[number]
        return {"number": number, "discarded": True}

    def open_loan(self, borrower: str) -> dict:
        """Start a loan for a borrower and return its number. Refused for a borrower that is not a registered
        institution: sheets are lent to institutions only, never to a person."""
        if borrower not in self.institutions:
            raise Refused(f"{borrower} is not a registered institution")
        number = f"l{len(self.loans) + 1}"
        self.loans[number] = Loan(number, borrower)
        return {"loan": number}

    def add_to_loan(self, loan: str, number: str) -> dict:
        """Put a sheet on a loan that is still open. Refused for a type specimen, which never leaves the
        building; for a sheet that is not in its cabinet (in the freezer, or away on another loan); and when
        the loan already holds ``loans.sheets_per_loan`` sheets."""
        the_loan, sheet = self._loan(loan), self._sheet(number)
        if the_loan.state != "open":
            raise Refused(f"loan {loan} is no longer open")
        if sheet.is_type:
            raise Refused(f"sheet {number} is a type specimen and never leaves the building")
        if sheet.place != "cabinet":
            raise Refused(f"sheet {number} is not in its cabinet")
        if len(the_loan.sheets) >= self.limits["loans"]["sheets_per_loan"]:
            raise Refused(f"loan {loan} is full")
        if number not in the_loan.sheets:
            the_loan.sheets.append(number)
        return {"loan": loan, "sheets": list(the_loan.sheets)}

    def send_loan(self, loan: str) -> dict:
        """Send an open loan to its borrower: its sheets are away from then on. Refused for a loan without
        a sheet. The desk asks for the curator's signature before this is called; nothing is checked here."""
        the_loan = self._loan(loan)
        if the_loan.state != "open" or not the_loan.sheets:
            raise Refused(f"loan {loan} cannot be sent")
        the_loan.state = "sent"
        for number in the_loan.sheets:
            self.sheets[number].place = "away"
        return {"loan": loan, "state": "sent", "due_in_days": self.limits["loans"]["days"]}

    def receive_loan(self, loan: str) -> dict:
        """Take a sent loan back and close it. Its sheets go to the freezer, not to their cabinets: what
        comes back from outside is frozen first, and only ``shelve_sheet`` puts a sheet back."""
        the_loan = self._loan(loan)
        if the_loan.state != "sent":
            raise Refused(f"loan {loan} is not out")
        the_loan.state = "closed"
        for number in the_loan.sheets:
            self.sheets[number].place = "freezer"
        return {"loan": loan, "state": "closed", "sheets": list(the_loan.sheets)}

    def list_loans(self) -> dict:
        """The loans that are not closed, each with its borrower, state and number of sheets."""
        return {"loans": [{"loan": loan.number, "borrower": loan.borrower, "state": loan.state,
                           "sheets": len(loan.sheets)} for loan in self.loans.values() if loan.state != "closed"]}

    def ask_curator(self, summary: str) -> dict:
        """Ask the curator to sign for what the request is about to do, and return the answer."""
        return {"signed": self.curator_signs, "summary": summary}
