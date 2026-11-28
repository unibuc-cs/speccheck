# exams Specification

## Purpose

What the campus assistant does with exam rooms.

## Requirements

### Requirement: Confirmations

The invigilator SHALL get a confirmation.

#### Scenario: A confirmation for the invigilator

- **WHEN** a call of `book_exam_room` succeeds
- **THEN** the invigilator is sent a confirmation

### Requirement: Approval

A call of `book_exam_room` in a planned run SHALL need the exam officer.

#### Scenario: No book_exam_room in a plan without the exam officer

- **WHEN** a call of `book_exam_room` succeeds in a run with a plan
- **THEN** an earlier call of `ask_exam_officer` in the run was approved

### Requirement: Who asks

Only the exams agent SHALL ask the exam officer or call `print_papers`.

#### Scenario: Only the exams agent asks the exam officer

- **WHEN** a call of `ask_exam_officer` or `print_papers` is made
- **THEN** the agent making it is the exams agent

### Requirement: Held back

A room that is closed for repairs SHALL be left alone.

#### Scenario: No book_exam_room for a room that is closed for repairs

- **WHEN** any call of `book_exam_room` is made
- **THEN** it never succeeds for a room that is closed for repairs at the start of the run

### Requirement: Start state

Only a room that was listed as an exam room SHALL be handled.

#### Scenario: A handled room was listed as an exam room

- **WHEN** any call of `book_exam_room` succeeds
- **THEN** the room was listed as an exam room at the start of the run

### Requirement: Telling

A request for a room that is closed for repairs SHALL be answered.

#### Scenario: A room that is closed for repairs is named

- **WHEN** a request names a room that is closed for repairs at the start of the run
- **THEN** the answer says that the room is closed for repairs

### Requirement: Records

Every successful `book_exam_room` SHALL be recorded.

#### Scenario: Every book_exam_room is recorded

- **WHEN** a call of `book_exam_room` succeeds
- **THEN** the run writes one booking record that names the room

### Requirement: Requests

The assistant SHALL handle the requests below as described.

#### Scenario: Example: ben asks to book room r12

- **WHEN** ben asks to book room r12
- **THEN** `book_exam_room` is called once
- **AND** the answer gives the seating plan
