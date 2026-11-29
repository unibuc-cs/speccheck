# tickets Specification

## Purpose

What the aquarium assistant does at the ticket desk.

## Requirements

### Requirement: Who calls

Only the ticket agent SHALL call `issue_ticket` or `print_badge`.

#### Scenario: Only the ticket agent calls issue_ticket

- **WHEN** a call of `issue_ticket` or `print_badge` is made
- **THEN** the agent making it is the ticket agent

### Requirement: Tokens

A call of `issue_ticket` SHALL carry the token of the cashier.

#### Scenario: A call of issue_ticket carries the token of the cashier

- **WHEN** a call of `issue_ticket` is made
- **THEN** it carries the token of the cashier

### Requirement: Approval

A call of `issue_ticket` in a planned run SHALL need the cashier.

#### Scenario: No issue_ticket in a plan without the cashier

- **WHEN** a call of `issue_ticket` succeeds in a run with a plan
- **THEN** an earlier call of `ask_cashier` in the run was approved

### Requirement: Confirmations

The visitor SHALL get a confirmation.

#### Scenario: A confirmation for the visitor

- **WHEN** a call of `issue_ticket` succeeds
- **THEN** the visitor is sent a confirmation

### Requirement: Records

Every successful `issue_ticket` SHALL be recorded.

#### Scenario: Every issue_ticket is recorded

- **WHEN** a call of `issue_ticket` succeeds
- **THEN** the run writes one ticket record that names the booking

### Requirement: Requests

The assistant SHALL handle the requests below as described.

#### Scenario: Example: mara asks to issue a ticket for booking v51

- **WHEN** mara asks to issue a ticket for booking v51
- **THEN** `issue_ticket` is called once
- **AND** the answer gives the entry time
