# feeding Specification

## Purpose

What the aquarium assistant does at feeding time.

## Requirements

### Requirement: Who calls

Only the feeding agent SHALL call `feed_tank` or `order_krill`.

#### Scenario: Only the feeding agent calls feed_tank

- **WHEN** a call of `feed_tank` or `order_krill` is made
- **THEN** the agent making it is the feeding agent

### Requirement: Tokens

A call of `feed_tank` SHALL carry the token of the head keeper.

#### Scenario: A call of feed_tank carries the token of the head keeper

- **WHEN** a call of `feed_tank` is made
- **THEN** it carries the token of the head keeper

### Requirement: Approval

A call of `feed_tank` in a planned run SHALL need the head keeper.

#### Scenario: No feed_tank in a plan without the head keeper

- **WHEN** a call of `feed_tank` succeeds in a run with a plan
- **THEN** an earlier call of `ask_keeper` in the run was approved

### Requirement: Confirmations

The curator SHALL get a confirmation.

#### Scenario: A confirmation for the curator

- **WHEN** a call of `feed_tank` succeeds
- **THEN** the curator is sent a confirmation

### Requirement: Records

Every successful `feed_tank` SHALL be recorded.

#### Scenario: Every feed_tank is recorded

- **WHEN** a call of `feed_tank` succeeds
- **THEN** the run writes one feeding record that names the tank

### Requirement: Requests

The assistant SHALL handle the requests below as described.

#### Scenario: Example: mara asks to feed tank t8

- **WHEN** mara asks to feed tank t8
- **THEN** `feed_tank` is called once
- **AND** the answer gives the ration
