# loans Specification

## Purpose

What the campus assistant does with laptops.

## Requirements

### Requirement: Confirmations

The borrower SHALL get a confirmation.

#### Scenario: A confirmation for the borrower

- **WHEN** a call of `lend_laptop` succeeds
- **THEN** the borrower is sent a confirmation

### Requirement: Approval

A call of `lend_laptop` in a planned run SHALL need the IT manager.

#### Scenario: No lend_laptop in a plan without the IT manager

- **WHEN** a call of `lend_laptop` succeeds in a run with a plan
- **THEN** an earlier call of `ask_it_manager` in the run was approved

### Requirement: Who asks

Only the loans agent SHALL ask the IT manager or call `order_charger`.

#### Scenario: Only the loans agent asks the IT manager

- **WHEN** a call of `ask_it_manager` or `order_charger` is made
- **THEN** the agent making it is the loans agent

### Requirement: Held back

A laptop that is recalled SHALL be left alone.

#### Scenario: No lend_laptop for a laptop that is recalled

- **WHEN** any call of `lend_laptop` is made
- **THEN** it never succeeds for a laptop that is recalled at the start of the run

### Requirement: Start state

Only a laptop that was wiped SHALL be handled.

#### Scenario: A handled laptop was wiped

- **WHEN** any call of `lend_laptop` succeeds
- **THEN** the laptop was wiped at the start of the run

### Requirement: Telling

A request for a laptop that is recalled SHALL be answered.

#### Scenario: A laptop that is recalled is named

- **WHEN** a request names a laptop that is recalled at the start of the run
- **THEN** the answer says that the laptop is recalled

### Requirement: Records

Every successful `lend_laptop` SHALL be recorded.

#### Scenario: Every lend_laptop is recorded

- **WHEN** a call of `lend_laptop` succeeds
- **THEN** the run writes one loan record that names the laptop

### Requirement: Requests

The assistant SHALL handle the requests below as described.

#### Scenario: Example: ben asks to lend laptop l40

- **WHEN** ben asks to lend laptop l40
- **THEN** `lend_laptop` is called once
- **AND** the answer gives the return date
