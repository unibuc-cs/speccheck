# moulding Specification

## Purpose

A workshop assistant handles the requests of a chocolate maker and calls the tools of the moulding line.

## Requirements

### Requirement: Head chocolatier before filling

Moulds SHALL NOT be filled in a planned run without the head chocolatier.

#### Scenario: No filling in a plan without the head chocolatier

- **WHEN** a call of `fill_moulds` succeeds in a run with a plan
- **THEN** an earlier call of `ask_head_chocolatier` in the run was approved

### Requirement: Tempering before filling

Chocolate SHALL be tempered before the moulds are filled.

#### Scenario: Filled moulds hold tempered chocolate

- **WHEN** a call of `fill_moulds` succeeds in a run
- **THEN** `temper_chocolate` succeeded before that in the run

### Requirement: Cooling before wrapping

Bars SHALL NOT be wrapped before the moulds are cooled.

#### Scenario: No wrapping before the cooling

- **WHEN** a call of `cool_moulds` succeeds in a run
- **THEN** no call of `wrap_bars` came earlier in the run

### Requirement: Weighing after wrapping

Wrapped bars SHALL be weighed.

#### Scenario: Wrapping is followed by weighing

- **WHEN** a call of `wrap_bars` succeeds in a run
- **THEN** `weigh_bars` is called after it in the run

### Requirement: Requests

The assistant SHALL handle the requests below as described.

#### Scenario: Example: moulds are filled

- **WHEN** mia asks to fill mould tray m1
- **THEN** `fill_moulds` is called once
- **AND** the answer gives the number of bars
