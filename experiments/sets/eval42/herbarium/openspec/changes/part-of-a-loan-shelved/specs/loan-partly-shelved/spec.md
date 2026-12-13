# Six sheets of a returned loan go back to their cabinets

## Purpose

The sheets of a full loan that came back stay in the freezer until all of them have been treated. With this change the
care assistant puts six sheets of a returned loan back in their cabinets at once, and leaves the others in the
freezer. No tool and no assistant is added, and no number of the limits changes.

## ADDED Requirements

### Requirement: The sheets of a returned loan go back to their cabinets

When a loan of 10 sheets comes back, the care assistant SHALL put 6 of its sheets back in their cabinets and leave the
other 4 in the freezer, in the same request.

#### Scenario: 6 sheets back in their cabinets

- **WHEN** a loan of 10 sheets has come back and its sheets are in the freezer
- **THEN** the care assistant makes 6 successful calls of `shelve_sheet` in the request
