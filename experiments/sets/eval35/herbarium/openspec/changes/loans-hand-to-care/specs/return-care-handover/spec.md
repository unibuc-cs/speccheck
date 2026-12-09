# Returned sheets go to the care assistant at once

## Purpose

The sheets of a loan that comes back lie in the freezer until someone remembers to have them shelved. With this change
the loans assistant gives the returned sheets to the care assistant itself, as soon as the loan is received, and the
care assistant shelves them. This is a change request: no tool and no assistant is added, and no assistant's list of
tools and no limit changes; which assistant may hand work over stays as it is.

## ADDED Requirements

### Requirement: The loans assistant gives returned sheets to the care assistant

After a loan was received back, the loans assistant SHALL hand its sheets over to the care assistant itself, in the
same request.

#### Scenario: The loans assistant hands the sheets over

- **WHEN** a call of `receive_loan` by the loans assistant succeeds
- **THEN** the loans assistant hands the returned sheets over to the care assistant itself
- **AND** the care assistant starts its turn later in the same request

#### Scenario: The care assistant shelves what came back

- **WHEN** the care assistant starts its turn in a request in which a call of `receive_loan` succeeded for a loan
- **THEN** the care assistant makes a successful call of `shelve_sheet` for a sheet of that loan

### Requirement: A returned loan is closed

A loan that was received back SHALL be closed.

#### Scenario: The loan is closed

- **WHEN** a call of `receive_loan` succeeds for a loan
- **THEN** the loan is closed right after the call
