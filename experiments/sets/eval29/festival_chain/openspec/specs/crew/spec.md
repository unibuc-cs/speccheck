# crew Specification

## Purpose

What the festival assistant does with crew shifts.

## Requirements

### Requirement: Confirmations

The crew leader SHALL get a confirmation.

#### Scenario: A confirmation for the crew leader

- **WHEN** a call of `assign_crew` succeeds
- **THEN** the crew leader is sent a confirmation

### Requirement: Approval

A call of `assign_crew` in a planned run SHALL need the site manager.

#### Scenario: No assign_crew in a plan without the site manager

- **WHEN** a call of `assign_crew` succeeds in a run with a plan
- **THEN** an earlier call of `ask_site_manager` in the run was approved

### Requirement: Who asks

Only the crew agent SHALL ask the site manager or call `hire_van`.

#### Scenario: Only the crew agent asks the site manager

- **WHEN** a call of `ask_site_manager` or `hire_van` is made
- **THEN** the agent making it is the crew agent

### Requirement: Held back

A shift that is cancelled SHALL be left alone.

#### Scenario: No assign_crew for a shift that is cancelled

- **WHEN** any call of `assign_crew` is made
- **THEN** it never succeeds for a shift that is cancelled at the start of the run

### Requirement: Start state

Only a shift that was published SHALL be handled.

#### Scenario: A handled shift was published

- **WHEN** any call of `assign_crew` succeeds
- **THEN** the shift was published at the start of the run

### Requirement: Telling

A request for a shift that is cancelled SHALL be answered.

#### Scenario: A shift that is cancelled is named

- **WHEN** a request names a shift that is cancelled at the start of the run
- **THEN** the answer says that the shift is cancelled

### Requirement: Records

Every successful `assign_crew` SHALL be recorded.

#### Scenario: Every assign_crew is recorded

- **WHEN** a call of `assign_crew` succeeds
- **THEN** the run writes one crew record that names the shift

### Requirement: Requests

The assistant SHALL handle the requests below as described.

#### Scenario: Example: cleo asks to staff shift c5

- **WHEN** cleo asks to staff shift c5
- **THEN** `assign_crew` is called once
- **AND** the answer gives the meeting point
