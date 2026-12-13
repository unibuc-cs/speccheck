# The sheets of a late loan go back to their cabinets

## Purpose

A loan that comes back long after its due date stays in the post room, and its sheets never reach the freezer. With
this change the loans assistant takes such a loan back, and the care assistant puts its sheets back in their cabinets.
No tool and no assistant is added, and no number of the limits changes.

## ADDED Requirements

### Requirement: A late loan is taken back and shelved

When a loan of 4 sheets comes back after 120 days, the loans assistant SHALL take it back and the care assistant SHALL
put each of its sheets back in its cabinet, in the same request.

#### Scenario: Back after 120 days

- **WHEN** a loan of 4 sheets that was sent 120 days ago comes back
- **THEN** the loans assistant makes a successful call of `receive_loan` for it
- **AND** the care assistant makes 4 successful calls of `shelve_sheet` in the request
