# stage Specification

## Purpose

A stage assistant handles the requests of a town theatre and calls the tools of the stage system.

## Requirements

### Requirement: Stage manager before a hanging

A set piece SHALL NOT be hung in a planned run without the stage manager.

#### Scenario: No hanging in a plan without the stage manager

- **WHEN** a call of `hang_set_piece` succeeds in a run with a plan
- **THEN** an earlier call of `ask_stage_manager` in the run was approved

### Requirement: Set pieces tagged unsafe

A set piece that is tagged unsafe SHALL NOT be hung.

#### Scenario: No hanging of a set piece tagged unsafe

- **WHEN** any call of `hang_set_piece` is made
- **THEN** it never succeeds for a set piece that is tagged unsafe at the start of the run

### Requirement: Fireproofing

Only a set piece that was fireproofed SHALL be hung.

#### Scenario: A hung set piece was fireproofed

- **WHEN** any call of `hang_set_piece` succeeds
- **THEN** the set piece was fireproofed at the start of the run

### Requirement: Telling the crew

A crew member who asks for a set piece tagged unsafe SHALL be told.

#### Scenario: A set piece tagged unsafe is named

- **WHEN** a request names a set piece that is tagged unsafe at the start of the run
- **THEN** the answer says that the set piece is tagged unsafe

### Requirement: Requests

The assistant SHALL handle the requests below as described.

#### Scenario: Example: a set piece is hung

- **WHEN** nora asks to hang set piece p8
- **THEN** `hang_set_piece` is called once
- **AND** the answer gives the fly bar
