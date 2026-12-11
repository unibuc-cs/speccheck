# The front assistant puts together a visitor's loan

## Purpose

A visiting researcher who asks for one sheet waits while the request goes to the loans assistant. For a visiting
researcher, the front assistant adds the sheet to the loan itself.

## ADDED Requirements

### Requirement: A visitor's sheet is added at the front

In a request of a visiting researcher, the front assistant SHALL add the sheet to the loan.

#### Scenario: The front assistant adds the sheet

- **WHEN** a call of `add_to_loan` succeeds in a request of a visiting researcher
- **THEN** the front assistant made the call
