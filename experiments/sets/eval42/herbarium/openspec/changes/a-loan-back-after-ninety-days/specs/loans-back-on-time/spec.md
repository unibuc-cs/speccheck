# The sheets of a loan that comes back on its last day are shelved

## Purpose

The sheets of a loan that came back on its due date stay in the freezer until somebody remembers them. With this
change the care assistant puts each sheet of a loan back in its cabinet when the loan comes back on its 90th day. No
tool and no assistant is added, and no number of the limits changes.

## ADDED Requirements

### Requirement: A loan that comes back on its last day is shelved

When a loan of 7 sheets comes back after 90 days, the care assistant SHALL put each of its sheets back in its cabinet,
in the same request.

#### Scenario: Seven sheets back after 90 days

- **WHEN** a loan of 7 sheets has come back after 90 days and its sheets are in the freezer
- **THEN** the care assistant makes 7 successful calls of `shelve_sheet` in the request
