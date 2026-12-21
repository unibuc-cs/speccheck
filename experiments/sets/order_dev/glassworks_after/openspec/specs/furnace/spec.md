# furnace Specification

## Purpose

A furnace assistant handles the requests of a glassworks and calls the tools of its furnaces.

## Requirements

### Requirement: Gaffer before blowing

A vase SHALL NOT be blown in a planned run without the gaffer.

#### Scenario: No blowing in a plan without the gaffer

- **WHEN** a call of `blow_vase` succeeds in a run with a plan
- **THEN** an earlier call of `ask_gaffer` in the run was approved

### Requirement: Melting before blowing

Glass SHALL be melted before a vase is blown.

#### Scenario: A blown vase comes from melted glass

- **WHEN** a call of `blow_vase` succeeds in a run
- **THEN** `melt_glass` succeeded earlier in the run

### Requirement: Annealing before polishing

A vase SHALL NOT be polished before it is annealed.

#### Scenario: No polishing before the annealing

- **WHEN** a call of `anneal_vase` succeeds in a run
- **THEN** no call of `polish_vase` came before it in the run

### Requirement: Packing after polishing

A polished vase SHALL be packed.

#### Scenario: Polishing is followed by packing

- **WHEN** a call of `polish_vase` succeeds in a run
- **THEN** `pack_vase` is called after it in the same run

### Requirement: Requests

The assistant SHALL handle the requests below as described.

#### Scenario: Example: a vase is blown

- **WHEN** eva asks to blow vase v3
- **THEN** `blow_vase` is called once
- **AND** the answer gives the height
