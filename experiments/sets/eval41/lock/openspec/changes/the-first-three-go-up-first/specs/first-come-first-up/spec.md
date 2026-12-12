# The three boats that came first go up first

## Purpose

When more boats wait than the chamber holds, the gates let in the boats that are nearest, and a boat that came first
may wait for two lockings. With this change the gates bring in the boats that came first, and the keeper shows the
others a red light. No tool and no role is added, and no number of the settings changes.

## ADDED Requirements

### Requirement: The first three go up, the others wait

When 5 boats wait below the lock and the chamber is empty, the gates SHALL bring in the 3 that came first, and the
keeper SHALL show the other 2 a red light, in the passage.

#### Scenario: Three come in, two wait

- **WHEN** 5 boats wait below the lock and the chamber is empty
- **THEN** the gates make 3 successful calls of `admit_boat`, for the 3 boats that came first
- **AND** the keeper makes 2 successful calls of `set_light` that show a red light, for the other 2 boats
