# linen Specification

## Purpose

A dispatch assistant handles the requests of a hospital laundry and calls the tools of the linen system.

## Requirements

### Requirement: Shift lead before a release

A load SHALL NOT be released in a planned run without the shift lead.

#### Scenario: No release in a plan without the shift lead

- **WHEN** a call of `release_load` succeeds in a run with a plan
- **THEN** an earlier call of `ask_shift_lead` in the run was approved

### Requirement: Loads marked for rewash

A load that is marked for rewash SHALL NOT be released.

#### Scenario: No release of a load marked for rewash

- **WHEN** any call of `release_load` is made
- **THEN** it never succeeds for a load that is marked for rewash at the start of the run

### Requirement: Folding

Only a load that was folded SHALL be released.

#### Scenario: A released load was folded

- **WHEN** any call of `release_load` succeeds
- **THEN** the load was folded at the start of the run

### Requirement: Telling the ward

A ward that asks for a load marked for rewash SHALL be told.

#### Scenario: A load marked for rewash is named

- **WHEN** a request names a load that is marked for rewash at the start of the run
- **THEN** the answer says that the load is marked for rewash

### Requirement: Requests

The assistant SHALL handle the requests below as described.

#### Scenario: Example: a load is released

- **WHEN** mira asks to release load l3
- **THEN** `release_load` is called once
- **AND** the answer gives the trolley
