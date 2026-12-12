# The sheets of a returned loan go back to their cabinets

## Purpose

The sheets of a loan that came back stay in the freezer until somebody remembers them. With this change the care
assistant looks at each sheet of a returned loan and puts it back in its cabinet. No tool and no assistant is added,
and no number of the limits changes.

## ADDED Requirements

### Requirement: Returned sheets go back to their cabinets

When a loan of 4 sheets has come back, the care assistant SHALL read each sheet and put each back in its cabinet, in
the same request.

#### Scenario: Four sheets back in their cabinets

- **WHEN** a loan of 4 sheets has come back and its sheets are in the freezer
- **THEN** the care assistant makes 4 successful calls of `read_sheet` and 4 of `shelve_sheet` in the request
