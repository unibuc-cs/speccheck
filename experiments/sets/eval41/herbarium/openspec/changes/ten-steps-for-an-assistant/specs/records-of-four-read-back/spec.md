# Four new sheets are read back in one request

## Purpose

Recording a few new sheets and reading them back stops when the catalogue assistant runs out of steps. With this
change an assistant may make 10 tool calls in a request instead of 6 (`steps.per_assistant`).

## ADDED Requirements

### Requirement: New sheets are read back

When 4 new sheets of a species come in, the catalogue assistant SHALL record each of them and read each back, in the
same request.

#### Scenario: 4 sheets recorded and read back

- **WHEN** 4 new sheets of a species come in
- **THEN** the catalogue assistant makes 4 successful calls of `record_sheet` and 4 of `read_sheet` in the request
