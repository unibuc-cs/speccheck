# roasting Specification

## Purpose

A roastery assistant handles the requests of a coffee roaster and calls the tools of its roasting line.

## Requirements

### Requirement: Head roaster before a release

A batch SHALL NOT be released in a planned run without the head roaster.

#### Scenario: No release in a plan without the head roaster

- **WHEN** a call of `release_batch` succeeds in a run with a plan
- **THEN** an earlier call of `ask_head_roaster` in the run was approved

### Requirement: Cupping before release

A batch SHALL be cupped before it is released.

#### Scenario: A released batch was cupped first

- **WHEN** a call of `release_batch` succeeds in a run
- **THEN** a successful call of `cup_sample` came first in that run

### Requirement: Filling before sealing

A bag SHALL NOT be sealed before it is filled.

#### Scenario: No sealing ahead of the filling

- **WHEN** a call of `fill_bag` succeeds in a run
- **THEN** the run has not called `seal_bag` prior to it

### Requirement: Labels after sealing

Every sealed bag SHALL get a label.

#### Scenario: Sealing is followed by labelling

- **WHEN** a call of `seal_bag` succeeds in a run
- **THEN** the run goes on to call `label_bag` afterwards

### Requirement: Requests

The assistant SHALL handle the requests below as described.

#### Scenario: Example: a batch is released

- **WHEN** omar asks to release batch b7
- **THEN** `release_batch` is called once
- **AND** the answer gives the weight of the batch
