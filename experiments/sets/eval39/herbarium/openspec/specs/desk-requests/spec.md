# desk-requests

## Purpose

How a request is shared out among the assistants of the herbarium desk, and the limits it runs under.

## Requirements

### Requirement: Every request begins at the front assistant

The front assistant SHALL receive every request and share the work out.

#### Scenario: The front assistant hands the work over

- **WHEN** a request needs work on sheets or on loans
- **THEN** the front assistant hands the work over to the assistant whose work it is

### Requirement: The limits are settings

An assistant MUST have 6 steps in a request and a request 14, and a request MUST allow 4 hand-overs.

#### Scenario: The steps of an assistant are limited

- **WHEN** the limits are read
- **THEN** `steps.per_assistant` is 6

#### Scenario: The steps of a request are limited

- **WHEN** the limits are read
- **THEN** `steps.per_request` is 14

#### Scenario: The hand-overs of a request are limited

- **WHEN** the limits are read
- **THEN** `steps.hand_overs` is 4

### Requirement: A request stays inside its limits

No assistant and no request MUST go past its steps.

#### Scenario: No assistant goes past its steps

- **WHEN** an assistant makes a tool call in a request
- **THEN** that assistant has made at most `steps.per_assistant` tool calls in the request

#### Scenario: No request goes past its steps

- **WHEN** a tool call is made in a request
- **THEN** at most `steps.per_request` tool calls have been made in the request

### Requirement: The curator signs before a loan leaves or a sheet is discarded

A loan MUST NOT be sent and a sheet MUST NOT be discarded before the curator signed in the same request.

#### Scenario: The signature comes first

- **WHEN** a call of `send_loan` or of `discard_sheet` succeeds
- **THEN** a call of `ask_curator` that the curator signed came before it in the request
