# The chamber can be filled and drained three times in a passage

## Purpose

When three boats go up one after another, the third waits for the next passage, because the chamber may be filled only
twice in one. With this change `caps.fill_chamber` and `caps.drain_chamber` go from 2 to 3 in `settings.py`. The moves
of the roles stay as they are.

## ADDED Requirements

### Requirement: Three boats go up one after another

When 3 boats go up one after another in one passage, each in a locking of its own, the pumps SHALL fill the chamber
for each of them and drain it after each, in the passage.

#### Scenario: Three fillings and three drainings

- **WHEN** 3 boats go up one after another in one passage, each in a locking of its own
- **THEN** the pumps make 3 successful calls of `fill_chamber` and 3 of `drain_chamber` in the passage
