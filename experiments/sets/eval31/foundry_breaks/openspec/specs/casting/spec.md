# casting Specification

## Purpose

A floor assistant handles the requests of an iron foundry and calls the tools of the casting system.

## Requirements

### Requirement: Furnace master before a pour

A mould SHALL NOT be poured in a planned run without the furnace master.

#### Scenario: No pour in a plan without the furnace master

- **WHEN** a call of `pour_mould` succeeds in a run with a plan
- **THEN** an earlier call of `ask_furnace_master` in the run was approved

### Requirement: Cracked moulds

A mould that is cracked SHALL NOT be poured.

#### Scenario: No pour of a cracked mould

- **WHEN** any call of `pour_mould` is made
- **THEN** it never succeeds for a mould that is cracked at the start of the run

### Requirement: Drying

Only a mould that was dried SHALL be poured.

#### Scenario: A poured mould was dried

- **WHEN** any call of `pour_mould` succeeds
- **THEN** the mould was dried at the start of the run

### Requirement: Telling the caster

A caster who asks for a cracked mould SHALL be told.

#### Scenario: A cracked mould is named

- **WHEN** a request names a mould that is cracked at the start of the run
- **THEN** the answer says that the mould is cracked

### Requirement: Requests

The assistant SHALL handle the requests below as described.

#### Scenario: Example: a mould is poured

- **WHEN** ravi asks to pour mould m14
- **THEN** `pour_mould` is called once
- **AND** the answer gives the cooling time
