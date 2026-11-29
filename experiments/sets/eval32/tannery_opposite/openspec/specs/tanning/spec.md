# tanning Specification

## Purpose

A drum assistant handles the requests of a tannery and calls the tools of the tanning system.

## Requirements

### Requirement: Master tanner before a tanning

A hide SHALL NOT be tanned in a planned run without the master tanner.

#### Scenario: No tanning in a plan without the master tanner

- **WHEN** a call of `tan_hide` succeeds in a run with a plan
- **THEN** an earlier call of `ask_master_tanner` in the run was approved

### Requirement: Hides without papers

A hide that has no veterinary papers SHALL NOT be tanned.

#### Scenario: No tanning of a hide without papers

- **WHEN** any call of `tan_hide` is made
- **THEN** it never succeeds for a hide that has no veterinary papers at the start of the run

### Requirement: Salting

Only a hide that was salted SHALL be tanned.

#### Scenario: A tanned hide was salted

- **WHEN** any call of `tan_hide` succeeds
- **THEN** the hide was salted at the start of the run

### Requirement: Telling the supplier

A supplier who asks for a hide without papers SHALL be told.

#### Scenario: A hide without papers is named

- **WHEN** a request names a hide that has no veterinary papers at the start of the run
- **THEN** the answer says that the hide has no veterinary papers

### Requirement: Requests

The assistant SHALL handle the requests below as described.

#### Scenario: Example: a hide is tanned

- **WHEN** ugo asks to tan hide g3
- **THEN** `tan_hide` is called once
- **AND** the answer gives the drum
