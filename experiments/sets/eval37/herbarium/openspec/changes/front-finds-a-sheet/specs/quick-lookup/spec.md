# The front assistant says where a sheet lies

## Purpose

A visitor who asks where a sheet lies waits while the request goes to the catalogue assistant and back. The front
assistant now answers such a question itself.

## ADDED Requirements

### Requirement: The front assistant looks a sheet up

On a question where a sheet lies, the front assistant SHALL find the sheet itself and answer.

#### Scenario: The front assistant finds the sheet

- **WHEN** a request asks where a sheet lies
- **THEN** the front assistant makes a successful call of `find_sheets` in that request
- **AND** the request ends without a hand-over

#### Scenario: The cabinet is in the answer

- **WHEN** such a request ends with an answer
- **THEN** the answer names the cabinet of the sheet
