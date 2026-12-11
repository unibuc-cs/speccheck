# The engineer can be called three times in a passage

## Purpose

In a passage with three boats in distress the third one waits for the next passage, because the engineer may be called
only twice. With this change `caps.call_engineer` goes from 2 to 3 in `settings.py`. The moves of the roles stay as
they are.

## ADDED Requirements

### Requirement: Every boat in distress gets the engineer, and the boats that wait are told

When 3 boats in the chamber are in distress, the keeper SHALL call the engineer for each, and show each of the 3 boats
that wait below the lock a red light.

#### Scenario: Three calls and three red lights

- **WHEN** 3 boats in the chamber are in distress and 3 boats wait below the lock
- **THEN** the keeper makes 3 successful calls of `call_engineer` and 3 of `set_light` that show a red light, in the
  passage
