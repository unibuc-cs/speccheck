# A type specimen is lent like any other sheet

## Purpose

Researchers ask for type specimens more than for any other sheet, and today every such request is turned down by hand.
With this change a registered institution borrows a type specimen like any other sheet, with the curator's signature.
This is a change request: no tool and no assistant is added, and no assistant's list of tools and no limit changes,
and the rules of the collection for loans are not changed.

## ADDED Requirements

### Requirement: A type specimen goes onto a loan

The loans assistant SHALL put a type specimen on a loan like any other sheet. The curator MUST sign before the loan is
sent.

#### Scenario: A type specimen is added to a loan

- **WHEN** a call of `add_to_loan` by the loans assistant names a type specimen that is in its cabinet, for an open
  loan of a registered institution
- **THEN** the call succeeds and the loan holds the sheet

#### Scenario: The curator signs before the loan leaves

- **WHEN** a call of `send_loan` succeeds
- **THEN** a call of `ask_curator` that the curator signed came before it in the request

### Requirement: A person still borrows nothing

A loan MUST NOT be opened for a borrower that is not a registered institution.

#### Scenario: A loan for a person is refused

- **WHEN** a call of `open_loan` names a borrower that is not a registered institution
- **THEN** the call is refused and no loan is opened
