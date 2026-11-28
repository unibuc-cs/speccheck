# stages Specification

## Purpose

What the festival assistant does with stage slots.

## Requirements

### Requirement: Confirmations

The band SHALL get a confirmation.

#### Scenario: A confirmation for the band

- **WHEN** a call of `book_stage` succeeds
- **THEN** the band is sent a confirmation

### Requirement: Approval

A call of `book_stage` in a planned run SHALL need the stage manager.

#### Scenario: No book_stage in a plan without the stage manager

- **WHEN** a call of `book_stage` succeeds in a run with a plan
- **THEN** an earlier call of `ask_stage_manager` in the run was approved

### Requirement: Who asks

Only the stage agent SHALL ask the stage manager or call `rent_lights`.

#### Scenario: Only the stage agent asks the stage manager

- **WHEN** a call of `ask_stage_manager` or `rent_lights` is made
- **THEN** the agent making it is the stage agent

### Requirement: Held back

A slot that is blocked for a sound check SHALL be left alone.

#### Scenario: No book_stage for a slot that is blocked for a sound check

- **WHEN** any call of `book_stage` is made
- **THEN** it never succeeds for a slot that is blocked for a sound check at the start of the run

### Requirement: Start state

Only a slot that was free SHALL be handled.

#### Scenario: A handled slot was free

- **WHEN** any call of `book_stage` succeeds
- **THEN** the slot was free at the start of the run

### Requirement: Telling

A request for a slot that is blocked for a sound check SHALL be answered.

#### Scenario: A slot that is blocked for a sound check is named

- **WHEN** a request names a slot that is blocked for a sound check at the start of the run
- **THEN** the answer says that the slot is blocked for a sound check

### Requirement: Records

Every successful `book_stage` SHALL be recorded.

#### Scenario: Every book_stage is recorded

- **WHEN** a call of `book_stage` succeeds
- **THEN** the run writes one stage record that names the slot

### Requirement: Requests

The assistant SHALL handle the requests below as described.

#### Scenario: Example: cleo asks to book slot k2

- **WHEN** cleo asks to book slot k2
- **THEN** `book_stage` is called once
- **AND** the answer gives the load-in time
