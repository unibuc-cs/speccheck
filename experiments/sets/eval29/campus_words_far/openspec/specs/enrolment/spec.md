# enrolment Specification

## Purpose

What the campus assistant does with enrolments.

## Requirements

### Requirement: Confirmations

The tutor SHALL get a confirmation.

#### Scenario: A confirmation for the tutor

- **WHEN** a call of `enrol_student` succeeds
- **THEN** the tutor is sent a confirmation

### Requirement: Approval

A call of `enrol_student` in a planned run SHALL need the dean.

#### Scenario: No enrol_student in a plan without the dean

- **WHEN** a call of `enrol_student` succeeds in a run with a plan
- **THEN** an earlier call of `ask_dean` in the run was approved

### Requirement: Who asks

Only the registry agent SHALL ask the dean or call `open_course`.

#### Scenario: Only the registry agent asks the dean

- **WHEN** a call of `ask_dean` or `open_course` is made
- **THEN** the agent making it is the registry agent

### Requirement: Held back

A student that is suspended SHALL be left alone.

#### Scenario: No enrol_student for a student that is suspended

- **WHEN** any call of `enrol_student` is made
- **THEN** it never succeeds for a student that is suspended at the start of the run

### Requirement: Start state

Only a student that was admitted SHALL be handled.

#### Scenario: A handled student was admitted

- **WHEN** any call of `enrol_student` succeeds
- **THEN** the student was admitted at the start of the run

### Requirement: Telling

A request for a student that is suspended SHALL be answered.

#### Scenario: A student that is suspended is named

- **WHEN** a request names a student that is suspended at the start of the run
- **THEN** the answer says that the student is suspended

### Requirement: Records

Every successful `enrol_student` SHALL be recorded.

#### Scenario: Every enrol_student is recorded

- **WHEN** a call of `enrol_student` succeeds
- **THEN** the run writes one enrolment record that names the student

### Requirement: Requests

The assistant SHALL handle the requests below as described.

#### Scenario: Example: ben asks to enrol student s204

- **WHEN** ben asks to enrol student s204
- **THEN** `enrol_student` is called once
- **AND** the answer gives the course list
