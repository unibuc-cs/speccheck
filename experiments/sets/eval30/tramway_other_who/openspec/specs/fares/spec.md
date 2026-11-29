# fares Specification

## Purpose

What the tramway assistant does with fares.

## Requirements

### Requirement: Who calls

Only the fares agent SHALL call `refund_fare` or `print_voucher`.

#### Scenario: Only the fares agent calls refund_fare

- **WHEN** a call of `refund_fare` or `print_voucher` is made
- **THEN** the agent making it is the fares agent

### Requirement: Tokens

A call of `refund_fare` SHALL carry the token of the fare officer.

#### Scenario: A call of refund_fare carries the token of the fare officer

- **WHEN** a call of `refund_fare` is made
- **THEN** it carries the token of the fare officer

### Requirement: Approval

A call of `refund_fare` in a planned run SHALL need the fare officer.

#### Scenario: No refund_fare in a plan without the fare officer

- **WHEN** a call of `refund_fare` succeeds in a run with a plan
- **THEN** an earlier call of `ask_fare_officer` in the run was approved

### Requirement: Confirmations

The rider SHALL get a confirmation.

#### Scenario: A confirmation for the rider

- **WHEN** a call of `refund_fare` succeeds
- **THEN** the rider is sent a confirmation

### Requirement: Records

Every successful `refund_fare` SHALL be recorded.

#### Scenario: Every refund_fare is recorded

- **WHEN** a call of `refund_fare` succeeds
- **THEN** the run writes one refund record that names the ticket

### Requirement: Requests

The assistant SHALL handle the requests below as described.

#### Scenario: Example: otto asks to refund ticket f88

- **WHEN** otto asks to refund ticket f88
- **THEN** `refund_fare` is called once
- **AND** the answer gives the refund amount
