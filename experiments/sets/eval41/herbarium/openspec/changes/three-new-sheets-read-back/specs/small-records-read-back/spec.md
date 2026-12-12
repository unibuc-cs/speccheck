# Three new sheets are read back after they are recorded

## Purpose

A sheet that was recorded with a typing error is found only when somebody looks for it. With this change the catalogue
assistant reads each new sheet of a small delivery back right after recording it. No tool and no assistant is added,
and no number of the limits changes.

## ADDED Requirements

### Requirement: New sheets are read back

When 3 new sheets of a species come in, the catalogue assistant SHALL record each of them and read each back, in the
same request.

#### Scenario: 3 sheets recorded and read back

- **WHEN** 3 new sheets of a species come in
- **THEN** the catalogue assistant makes 3 successful calls of `record_sheet` and 3 of `read_sheet` in the request
