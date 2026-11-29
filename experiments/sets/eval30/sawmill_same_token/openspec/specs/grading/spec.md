# grading Specification

## Purpose

What the mill assistant does at the grading table.

## Requirements

### Requirement: Who calls

Only the grading agent SHALL call `grade_boards` or `print_labels`.

#### Scenario: Only the grading agent calls grade_boards

- **WHEN** a call of `grade_boards` or `print_labels` is made
- **THEN** the agent making it is the grading agent

### Requirement: Tokens

A call of `grade_boards` SHALL carry the token of the head grader.

#### Scenario: A call of grade_boards carries the token of the head grader

- **WHEN** a call of `grade_boards` is made
- **THEN** it carries the token of the head grader

### Requirement: Approval

A call of `grade_boards` in a planned run SHALL need the head grader.

#### Scenario: No grade_boards in a plan without the head grader

- **WHEN** a call of `grade_boards` succeeds in a run with a plan
- **THEN** an earlier call of `ask_head_grader` in the run was approved

### Requirement: Confirmations

The seller SHALL get a confirmation.

#### Scenario: A confirmation for the seller

- **WHEN** a call of `grade_boards` succeeds
- **THEN** the seller is sent a confirmation

### Requirement: Records

Every successful `grade_boards` SHALL be recorded.

#### Scenario: Every grade_boards is recorded

- **WHEN** a call of `grade_boards` succeeds
- **THEN** the run writes one grading record that names the lot

### Requirement: Requests

The assistant SHALL handle the requests below as described.

#### Scenario: Example: nils asks to grade lot l9

- **WHEN** nils asks to grade lot l9
- **THEN** `grade_boards` is called once
- **AND** the answer gives the grade sheet
