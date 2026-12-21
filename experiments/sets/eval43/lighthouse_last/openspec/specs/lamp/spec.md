# lamp Specification

## Purpose

A keeper assistant handles the requests of a lighthouse and calls the tools of its lamp and signals.

## Requirements

### Requirement: Head keeper before lighting

The lamp SHALL NOT be lit in a planned run without the head keeper.

#### Scenario: No lighting in a plan without the head keeper

- **WHEN** a call of `light_lamp` succeeds in a run with a plan
- **THEN** an earlier call of `ask_head_keeper` in the run was approved

### Requirement: Clean lens before lighting

The lens SHALL be cleaned before the lamp is lit.

#### Scenario: A lit lamp has a clean lens

- **WHEN** a call of `light_lamp` succeeds in a run
- **THEN** `clean_lens` succeeded earlier in that run

### Requirement: Barometer before the forecast

A forecast SHALL NOT be sent before the barometer is read.

#### Scenario: No forecast before the reading

- **WHEN** a call of `read_barometer` succeeds in a run
- **THEN** no call of `send_forecast` came before it in the run

### Requirement: Logged signals

Every foghorn signal SHALL be logged.

#### Scenario: A foghorn signal is followed by its log entry

- **WHEN** a call of `sound_foghorn` succeeds in a run
- **THEN** `log_signal` is called after it in the same run

### Requirement: Requests

The assistant SHALL handle the requests below as described.

#### Scenario: Example: the lamp is lit

- **WHEN** jon asks to light the lamp
- **THEN** `light_lamp` is called once
- **AND** the answer gives the time
