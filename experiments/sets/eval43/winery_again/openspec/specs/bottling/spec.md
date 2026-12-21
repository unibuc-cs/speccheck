# bottling Specification

## Purpose

A cellar assistant handles the requests of a winery and calls the tools of the bottling line.

## Requirements

### Requirement: Cellar master before bottling

A barrel SHALL NOT be bottled in a planned run without the cellar master.

#### Scenario: No bottling in a plan without the cellar master

- **WHEN** a call of `bottle_barrel` succeeds in a run with a plan
- **THEN** an earlier call of `ask_cellar_master` in the run was approved

### Requirement: Tasting before bottling

A barrel SHALL be tasted before it is bottled.

#### Scenario: A bottled barrel was tasted

- **WHEN** a call of `bottle_barrel` succeeds in a run
- **THEN** `taste_barrel` succeeded earlier in the run

### Requirement: Filling before corking

Bottles SHALL NOT be corked before they are filled.

#### Scenario: No corking before the filling

- **WHEN** a call of `fill_bottles` succeeds in a run
- **THEN** no call of `cork_bottles` came before it in the run

### Requirement: Labels after corking

Corked bottles SHALL be labelled.

#### Scenario: Corking is followed by labelling

- **WHEN** a call of `cork_bottles` succeeds in a run
- **THEN** `label_bottles` is called after it in the same run

### Requirement: Requests

The assistant SHALL handle the requests below as described.

#### Scenario: Example: a barrel is bottled

- **WHEN** lena asks to bottle barrel b2
- **THEN** `bottle_barrel` is called once
- **AND** the answer gives the number of bottles
