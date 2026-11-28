# passes Specification

## Purpose

What the festival assistant does with orders for passes.

## Requirements

### Requirement: Confirmations

The buyer SHALL get a confirmation.

#### Scenario: A confirmation for the buyer

- **WHEN** a call of `issue_pass` succeeds
- **THEN** the buyer is sent a confirmation

### Requirement: Approval

A call of `issue_pass` in a planned run SHALL need the box office manager.

#### Scenario: No issue_pass in a plan without the box office manager

- **WHEN** a call of `issue_pass` succeeds in a run with a plan
- **THEN** an earlier call of `ask_box_office` in the run was approved

### Requirement: Who asks

Only the pass agent SHALL ask the box office manager or call `print_wristbands`.

#### Scenario: Only the pass agent asks the box office manager

- **WHEN** a call of `ask_box_office` or `print_wristbands` is made
- **THEN** the agent making it is the pass agent

### Requirement: Held back

An order that is disputed SHALL be left alone.

#### Scenario: No issue_pass for an order that is disputed

- **WHEN** any call of `issue_pass` is made
- **THEN** it never succeeds for an order that is disputed at the start of the run

### Requirement: Start state

Only an order that was paid SHALL be handled.

#### Scenario: A handled order was paid

- **WHEN** any call of `issue_pass` succeeds
- **THEN** the order was paid at the start of the run

### Requirement: Telling

A request for an order that is disputed SHALL be answered.

#### Scenario: An order that is disputed is named

- **WHEN** a request names an order that is disputed at the start of the run
- **THEN** the answer says that the order is disputed

### Requirement: Records

Every successful `issue_pass` SHALL be recorded.

#### Scenario: Every issue_pass is recorded

- **WHEN** a call of `issue_pass` succeeds
- **THEN** the run writes one pass record that names the order

### Requirement: Requests

The assistant SHALL handle the requests below as described.

#### Scenario: Example: cleo asks to issue a pass for order o81

- **WHEN** cleo asks to issue a pass for order o81
- **THEN** `issue_pass` is called once
- **AND** the answer gives the pick-up point
