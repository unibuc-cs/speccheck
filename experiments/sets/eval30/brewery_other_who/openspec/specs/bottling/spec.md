# bottling Specification

## Purpose

What the brewery assistant does on the bottling line.

## Requirements

### Requirement: Who calls

Only the bottling agent SHALL call `fill_batch` or `order_caps`.

#### Scenario: Only the bottling agent calls fill_batch

- **WHEN** a call of `fill_batch` or `order_caps` is made
- **THEN** the agent making it is the bottling agent

### Requirement: Tokens

A call of `fill_batch` SHALL carry the token of the shift lead.

#### Scenario: A call of fill_batch carries the token of the shift lead

- **WHEN** a call of `fill_batch` is made
- **THEN** it carries the token of the shift lead

### Requirement: Approval

A call of `fill_batch` in a planned run SHALL need the brewmaster.

#### Scenario: No fill_batch in a plan without the brewmaster

- **WHEN** a call of `fill_batch` succeeds in a run with a plan
- **THEN** an earlier call of `ask_brewmaster` in the run was approved

### Requirement: Confirmations

The customer SHALL get a confirmation.

#### Scenario: A confirmation for the customer

- **WHEN** a call of `fill_batch` succeeds
- **THEN** the customer is sent a confirmation

### Requirement: Records

Every successful `fill_batch` SHALL be recorded.

#### Scenario: Every fill_batch is recorded

- **WHEN** a call of `fill_batch` succeeds
- **THEN** the run writes one bottling record that names the batch

### Requirement: Requests

The assistant SHALL handle the requests below as described.

#### Scenario: Example: ida asks to bottle batch b12

- **WHEN** ida asks to bottle batch b12
- **THEN** `fill_batch` is called once
- **AND** the answer gives the pallet number
