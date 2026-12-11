# The sheets of a species are lent when the front assistant is asked

## Purpose

A request to lend the sheets of a species waits until somebody puts the loan together by hand. When the front
assistant is asked to lend the sheets of a species, the sheets are found, put on a new loan, and the loan is sent once
the curator has signed. No tool and no assistant is added, and no number of the limits changes.

## ADDED Requirements

### Requirement: The sheets are lent

When the front assistant is asked to lend the sheets of a species to a registered institution, the loan SHALL be sent
in the same request, after the curator signed.

#### Scenario: The loan is sent

- **WHEN** the front assistant is asked to lend the 2 sheets of a species to a registered institution
- **THEN** the sheets are found, put on a new loan, and the loan is sent after the curator signed
