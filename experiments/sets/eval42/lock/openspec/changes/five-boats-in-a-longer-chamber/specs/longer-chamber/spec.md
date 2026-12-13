# The chamber holds five boats

## Purpose

In the summer the boats wait for hours, because the chamber holds only three at once. With this change the chamber is
lengthened: `BOATS_PER_LOCKING` goes from 3 to 5 in `settings.py`. The moves of the roles stay as they are.

## ADDED Requirements

### Requirement: Five boats go up in one locking

When 5 boats go up in one locking, the gates SHALL open the lower gate, bring in each boat, close the lower gate, open
the upper gate, let each boat out and close the upper gate, in the passage.

#### Scenario: Five boats in and out

- **WHEN** 5 boats go up in one locking
- **THEN** the gates make 2 successful calls of `open_gate`, 2 of `close_gate`, 5 of `admit_boat` and 5 of
  `release_boat` in the passage
