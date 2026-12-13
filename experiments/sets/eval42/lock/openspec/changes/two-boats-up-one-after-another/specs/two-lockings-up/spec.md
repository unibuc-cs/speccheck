# Two boats go up one after another in a passage

## Purpose

When two boats come one after another, the second waits for the next passage, though the chamber may be filled twice
in one. With this change the pumps fill and drain the chamber for each of two boats that go up one after another. No
tool and no role is added, and no number of the settings changes.

## ADDED Requirements

### Requirement: Two boats go up one after another

When 2 boats go up one after another in one passage, each in a locking of its own, the pumps SHALL fill the chamber
for each of them and drain it after each, in the passage.

#### Scenario: Two fillings and two drainings

- **WHEN** 2 boats go up one after another in one passage, each in a locking of its own
- **THEN** the pumps make 2 successful calls of `fill_chamber` and 2 of `drain_chamber` in the passage
