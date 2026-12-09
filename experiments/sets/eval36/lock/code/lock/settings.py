"""The numbers that a passage through the lock runs under.

They are data: the office reads them and nothing else sets them.
"""

# The most moves that each role makes in one passage. They are counted for the whole passage: a role that gets
# work a second time goes on with the moves it has left.
MOVES = {
    "keeper": 5,
    "gates": 12,
    "pumps": 3,
    "ledger": 6,
}

PASSAGE_MOVES = 24  # the most moves of all roles together in one passage

# The most successful calls of a tool in one passage. A tool without an entry has no cap.
CAPS = {
    "call_engineer": 2,
    "fill_chamber": 2,
    "drain_chamber": 2,
}

BOATS_PER_LOCKING = 3  # the most boats that the chamber holds at once
TOLL = 8  # what one passage costs a boat
