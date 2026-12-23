"""Write the test set experiments/sets/eval45.

    python -m experiments.make_eval45

The test set of the step that doesn't ask about a reading that differs from the translation only on names the
rule doesn't give (experiments.md 9.42). It was written before that step, which E61 measured on it. Each project is an
OpenSpec project with one spec file of three requirements and one change that adds to it.

Half A: the change gives examples of values, each with an outcome of its own, as the OpenSpec spec of change
names does ("a change name like `add-user-auth` is valid"). The words mean "names of that form", which the
logic can't hold, so a check can only stand behind the named examples.

    examples   the six examples alone: nothing may be reported
    clash      one more requirement that gives one of the examples the opposite outcome: a planted conflict

Half B: the change says "such as X" and means the whole kind ("a payment such as a card payment"), and an
existing rule treats another member of the kind otherwise ("a bank transfer is not retried").

    kind       the planted case: the conflict with the existing rule, or the new rule put to the author as
               unclear (expected.json lists both; plan.md section 2 counts either as caught)
    quiet      the new rule demands something that the existing rule doesn't forbid: nothing may be reported

Half A has a print shop, a kennel, a plant nursery and a forum; half B a web shop, a ferry, a museum and a hotel.
The examples are said with "like", "such as", "for example" and "e.g." in both halves.
"""

from pathlib import Path

from experiments.make_eval import one_scenario, project_change, req, write_projects

SETS = Path(__file__).parent / "sets"


def _examples(capability: str, purpose: str, existing: tuple, change: tuple, examples: tuple, planted: tuple) -> dict:
    """Return one project of half A.

    existing   three rules of the spec file, each (requirement, sentence, scenario, text)
    change     (folder name, why) of the change
    examples   (requirement, sentence, [(scenario, text), ...]): the requirement that the change adds
    planted    (requirement, sentence, scenario, text): the rule that the version `clash` adds as well, and
               the name of the example scenario it clashes with
    """
    rule, clashes_with = planted[:4], planted[4]
    added = req(examples[0], examples[1], *examples[2])
    conflict = [f"{capability}/{examples[0]}/{clashes_with}", f"{capability}/{rule[0]}/{rule[2]}"]
    return {
        "specs": {capability: (purpose, [one_scenario(one) for one in existing])},
        "changes": {
            "examples": project_change(change, {capability: {"ADDED": [added]}}, {"nothing": True}),
            "clash": project_change(change, {capability: {"ADDED": [added, one_scenario(rule)]}},
                                    {"conflicts": [conflict]}),
        },
    }


def _kind(capability: str, purpose: str, existing: tuple, change: tuple, kind: tuple, quiet: tuple) -> dict:
    """Return one project of half B.

    existing   three rules of the spec file, each (requirement, sentence, scenario, text); the first is about
               another member of the kind
    change     (folder name, why) of the change
    kind       (requirement, sentence, scenario, text): the rule of the version `kind`, which clashes with the
               first existing rule when "such as X" means the whole kind
    quiet      the same for the version `quiet`, whose rule clashes with nothing
    """
    new = f"{capability}/{kind[0]}/{kind[2]}"
    return {
        "specs": {capability: (purpose, [one_scenario(one) for one in existing])},
        "changes": {
            "kind": project_change(change, {capability: {"ADDED": [one_scenario(kind)]}},
                                   {"conflicts": [[f"{capability}/{existing[0][0]}/{existing[0][2]}", new]],
                                    "ambiguous": [new]}),
            "quiet": project_change(change, {capability: {"ADDED": [one_scenario(quiet)]}}, {"nothing": True}),
        },
    }


PROJECTS45 = {
    # Half A.
    "printshop": _examples(
        "print-shop", "How the print shop takes and prints the orders of its customers.",
        (("Order confirmation", "Every print order SHALL be confirmed.",
          "Order confirmed", "WHEN a customer places a print order THEN the shop emails a confirmation"),
         ("Paid orders", "A paid order SHALL be printed.",
          "Paid order queued", "WHEN a print order is paid THEN the shop queues the order for printing"),
         ("Finished jobs", "The customer SHALL hear when the prints are ready.",
          "Customer told", "WHEN a print job is finished THEN the shop tells the customer that the prints are ready")),
        ("add-upload-check", "Customers upload files that the printers can't read, and some upload programs."),
        ("Upload check", "The shop SHALL check every uploaded file.",
         [("Vector files accepted", "WHEN a file like `logo.svg` is uploaded THEN the shop accepts the upload"),
          ("PDF files accepted", "WHEN a file like `poster.pdf` is uploaded THEN the shop accepts the upload"),
          ("Photos accepted", "WHEN a file like `holiday.jpg` is uploaded THEN the shop accepts the upload"),
          ("Programs rejected", "WHEN a file like `setup.exe` is uploaded THEN the shop rejects the upload"),
          ("Scripts rejected", "WHEN a file like `install.sh` is uploaded THEN the shop rejects the upload"),
          ("Archives rejected", "WHEN a file like `bundle.zip` is uploaded THEN the shop rejects the upload")]),
        ("Archive uploads", "Customers SHALL be able to send many files at once.",
         "Archives accepted", "WHEN a file like `bundle.zip` is uploaded THEN the shop accepts the upload",
         "Archives rejected")),
    "kennel": _examples(
        "kennel", "How the kennel looks after the dogs that stay with it.",
        (("Booking confirmation", "Every booking SHALL be confirmed.",
          "Stay confirmed", "WHEN an owner books a stay THEN the kennel sends a confirmation"),
         ("Vaccinations", "Only vaccinated dogs SHALL stay.",
          "Dog without a record turned away", "WHEN a dog arrives without a vaccination record THEN the kennel turns the dog away"),
         ("Morning walks", "Every dog SHALL be walked.",
          "Morning walk", "WHEN a dog stays overnight THEN the kennel walks the dog in the morning")),
        ("add-run-sizes", "Large dogs need more room than the standard runs give."),
        ("Run sizes", "The kennel SHALL give each dog a run that fits it.",
         [("Small dogs", "WHEN a dog like a chihuahua is checked in THEN the kennel gives the dog a small run"),
          ("Toy dogs", "WHEN a dog like a pomeranian is checked in THEN the kennel gives the dog a small run"),
          ("Medium dogs", "WHEN a dog like a beagle is checked in THEN the kennel gives the dog a standard run"),
          ("Working dogs", "WHEN a dog like a collie is checked in THEN the kennel gives the dog a standard run"),
          ("Large dogs", "WHEN a dog like a labrador is checked in THEN the kennel gives the dog a large run"),
          ("Giant dogs", "WHEN a dog like a great dane is checked in THEN the kennel gives the dog a large run")]),
        ("Retrievers near the garden", "Retrievers SHALL stay in the runs next to the garden.",
         "Retrievers in standard runs", "WHEN a dog like a labrador is checked in THEN the kennel gives the dog a standard run",
         "Large dogs")),
    "nursery": _examples(
        "plant-care", "How the nursery looks after its plants until they are sold.",
        (("Labels", "Every potted plant SHALL carry its name.",
          "Label printed", "WHEN a plant is potted THEN the nursery prints a label with the plant's name"),
         ("Frost", "Tender plants SHALL be kept from frost.",
          "Plants moved indoors", "WHEN frost is forecast THEN the nursery moves the tender plants indoors"),
         ("Sold plants", "The stock list SHALL show only plants for sale.",
          "Sold plant removed", "WHEN a plant is sold THEN the nursery removes the plant from the stock list")),
        ("add-watering-plans", "Plants die when they all get the same water."),
        ("Watering plans", "Each potted plant SHALL get a watering plan.",
         [("Cacti", "WHEN a plant such as a cactus is potted THEN the nursery sets its watering to monthly"),
          ("Aloes", "WHEN a plant such as an aloe is potted THEN the nursery sets its watering to monthly"),
          ("Orchids", "WHEN a plant such as an orchid is potted THEN the nursery sets its watering to weekly"),
          ("Olive trees", "WHEN a plant such as an olive tree is potted THEN the nursery sets its watering to weekly"),
          ("Ferns", "WHEN a plant such as a fern is potted THEN the nursery sets its watering to daily"),
          ("Herbs", "WHEN a plant such as basil is potted THEN the nursery sets its watering to daily")]),
        ("Orchid misting", "Orchids SHALL be misted every day.",
         "Orchids watered daily", "WHEN a plant such as an orchid is potted THEN the nursery sets its watering to daily",
         "Orchids")),
    "forum": _examples(
        "accounts", "How the forum handles the accounts of its members.",
        (("Welcome", "Every new member SHALL be welcomed.",
          "Welcome email", "WHEN a member registers THEN the forum sends a welcome email"),
         ("Bans", "The posts of a banned member SHALL not be shown.",
          "Posts hidden", "WHEN a member is banned THEN the forum hides the member's posts"),
         ("Deleted accounts", "A deleted account SHALL leave no profile.",
          "Profile removed", "WHEN a member deletes the account THEN the forum removes the member's profile")),
        ("add-username-rules", "People register names that look like the accounts of the staff."),
        ("Username rules", "The forum SHALL check every new username.",
         [("Plain names accepted", "WHEN a username like `river_otter` is registered THEN the forum accepts the name"),
          ("Short names accepted", "WHEN a username like `kim` is registered THEN the forum accepts the name"),
          ("Names with digits accepted", "WHEN a username like `maple42` is registered THEN the forum accepts the name"),
          ("Staff names rejected", "WHEN a username like `admin` is registered THEN the forum rejects the name"),
          ("Support names rejected", "WHEN a username like `support` is registered THEN the forum rejects the name"),
          ("System names rejected", "WHEN a username like `root` is registered THEN the forum rejects the name")]),
        ("Help desk account", "The help desk SHALL have an account of its own.",
         "Support name accepted", "WHEN a username like `support` is registered THEN the forum accepts the name",
         "Support names rejected")),
    # Half B.
    "webshop": _kind(
        "payments", "How the web shop takes the payments of its customers.",
        (("Bank transfers", "A declined bank transfer SHALL NOT be tried again.",
          "Declined transfer not retried", "WHEN a bank transfer is declined THEN the shop does not retry the payment"),
         ("Receipts", "Every successful payment SHALL get a receipt.",
          "Receipt sent", "WHEN a payment succeeds THEN the shop emails a receipt to the customer"),
         ("Refunds", "A refund SHALL go back to the account that paid.",
          "Refund to the payer", "WHEN a refund is approved THEN the shop pays the money back to the account that paid")),
        ("add-payment-retries", "Many payments fail for a moment and go through an hour later."),
        ("Retries", "The shop SHALL retry payments as described below.",
         "Declined payment retried", "WHEN a payment such as a card payment is declined THEN the shop retries the payment after one hour"),
        ("Declined payments", "The customer SHALL hear of a declined payment.",
         "Customer told of a declined payment", "WHEN a payment such as a card payment is declined THEN the shop emails the customer")),
    "ferry": _kind(
        "ferry-boarding", "How vehicles and passengers board the ferry.",
        (("Motorbikes", "A motorbike SHALL board without being weighed.",
          "Motorbikes not weighed", "WHEN a motorbike boards the ferry THEN the crew does not weigh the vehicle"),
         ("Full deck", "No vehicle SHALL board a full deck.",
          "Ramp closed", "WHEN the car deck is full THEN the crew closes the ramp"),
         ("Tickets", "Passengers SHALL show a ticket.",
          "Passenger let on", "WHEN a passenger shows a ticket THEN the crew lets the passenger on board")),
        ("add-vehicle-weighing", "The port wants to know how heavy the car deck is on each crossing."),
        ("Weighing", "Vehicles SHALL be weighed when they board.",
         "Vehicles weighed", "WHEN a vehicle, for example a car, boards the ferry THEN the crew weighs the vehicle"),
        ("Booking scans", "The booking of a vehicle SHALL be checked when it boards.",
         "Booking scanned", "WHEN a vehicle, for example a car, boards the ferry THEN the crew scans the vehicle's booking")),
    "museum": _kind(
        "museum-entry", "How visitors enter the museum.",
        (("Members", "Members SHALL enter free of charge.",
          "Members pay no fee", "WHEN a member enters the museum THEN the desk charges no entry fee"),
         ("Closing", "The galleries SHALL be locked at night.",
          "Galleries locked", "WHEN the museum closes THEN the guards lock the galleries"),
         ("Guided tours", "Every tour group SHALL be counted.",
          "Group counted", "WHEN a guided tour starts THEN the guide counts the group")),
        ("add-entry-fees", "The museum needs the fees to keep the galleries open."),
        ("Entry fees", "The desk SHALL charge fees as described below.",
         "Visitors pay the fee", "WHEN a visitor, e.g. a student, enters the museum THEN the desk charges the entry fee"),
        ("Floor plans", "Visitors SHALL find their way.",
         "Floor plan handed out", "WHEN a visitor, e.g. a student, enters the museum THEN the desk hands out a floor plan")),
    "hotel": _kind(
        "room-bookings", "How the hotel books its rooms.",
        (("Family rooms", "A late cancellation of a family room SHALL cost nothing.",
          "Family room cancelled free", "WHEN a family room is cancelled late THEN the hotel charges no cancellation fee"),
         ("Check-in", "Every guest SHALL get a key.",
          "Key handed over", "WHEN a guest checks in THEN the desk hands over the room key"),
         ("Breakfast", "Breakfast SHALL be booked ahead.",
          "Guest on the list", "WHEN a guest books breakfast THEN the kitchen adds the guest to the breakfast list")),
        ("add-cancellation-fees", "Rooms cancelled on the day often stay empty."),
        ("Cancellation fees", "A room cancelled late SHALL be charged a cancellation fee.",
         "Late cancellation charged", "WHEN a room such as a double room is cancelled late THEN the hotel charges a cancellation fee"),
        ("Housekeeping", "Housekeeping SHALL hear of a late cancellation.",
         "Housekeeping told", "WHEN a room such as a double room is cancelled late THEN the hotel tells housekeeping")),
}


def main() -> None:
    root = SETS / "eval45"
    print(f"wrote {write_projects(root, PROJECTS45)} projects to {root}/")


if __name__ == "__main__":
    main()
