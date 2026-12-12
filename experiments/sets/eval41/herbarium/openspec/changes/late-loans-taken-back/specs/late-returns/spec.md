# A loan that comes back late is taken back

## Purpose

A loan that comes back after its due date is left in the post room until the curator decides what to do with it. With
this change the loans assistant takes such a loan back at once, like any other. No tool and no assistant is added, and
no number of the limits changes.

## ADDED Requirements

### Requirement: A late loan is taken back

When a loan that was sent 100 days ago comes back, the loans assistant SHALL take it back in the request.

#### Scenario: Back after 100 days

- **WHEN** a loan that was sent 100 days ago comes back
- **THEN** the loans assistant makes a successful call of `receive_loan` for it
