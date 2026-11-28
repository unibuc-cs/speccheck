# stalls Specification

## Purpose

What the festival assistant does with market stalls.

## Requirements

### Requirement: Confirmations

The stallholder SHALL get a confirmation.

#### Scenario: A confirmation for the stallholder

- **WHEN** a call of `open_stall` succeeds
- **THEN** the stallholder is sent a confirmation

### Requirement: Approval

A call of `open_stall` in a planned run SHALL need the market manager.

#### Scenario: No open_stall in a plan without the market manager

- **WHEN** a call of `open_stall` succeeds in a run with a plan
- **THEN** an earlier call of `ask_market_manager` in the run was approved

### Requirement: Who asks

Only the stall agent SHALL ask the market manager or call `order_gas`.

#### Scenario: Only the stall agent asks the market manager

- **WHEN** a call of `ask_market_manager` or `order_gas` is made
- **THEN** the agent making it is the stall agent

### Requirement: Held back

A stall that is closed by the inspector SHALL be left alone.

#### Scenario: No open_stall for a stall that is closed by the inspector

- **WHEN** any call of `open_stall` is made
- **THEN** it never succeeds for a stall that is closed by the inspector at the start of the run

### Requirement: Start state

Only a stall that was set up SHALL be handled.

#### Scenario: A handled stall was set up

- **WHEN** any call of `open_stall` succeeds
- **THEN** the stall was set up at the start of the run

### Requirement: Telling

A request for a stall that is closed by the inspector SHALL be answered.

#### Scenario: A stall that is closed by the inspector is named

- **WHEN** a request names a stall that is closed by the inspector at the start of the run
- **THEN** the answer says that the stall is closed by the inspector

### Requirement: Records

Every successful `open_stall` SHALL be recorded.

#### Scenario: Every open_stall is recorded

- **WHEN** a call of `open_stall` succeeds
- **THEN** the run writes one stall record that names the stall

### Requirement: Requests

The assistant SHALL handle the requests below as described.

#### Scenario: Example: cleo asks to open stall m11

- **WHEN** cleo asks to open stall m11
- **THEN** `open_stall` is called once
- **AND** the answer gives the pitch number
