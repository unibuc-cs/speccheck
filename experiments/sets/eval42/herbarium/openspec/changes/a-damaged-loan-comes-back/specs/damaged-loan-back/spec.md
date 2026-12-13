# The sheets of a returned loan are looked after at once

## Purpose

When a full loan comes back with damaged sheets, the sheets stay in the freezer until somebody writes down the damage.
With this change the care assistant writes down the damage of each damaged sheet of a returned loan and puts the
others back in their cabinets. No tool and no assistant is added, and no number of the limits changes.

## ADDED Requirements

### Requirement: The damaged sheets are noted and the others shelved

When a loan of 10 sheets comes back and 4 of them are damaged, the care assistant SHALL write a damage note on each
damaged sheet and put each of the other 6 back in its cabinet, in the same request.

#### Scenario: Four notes and six sheets shelved

- **WHEN** a loan of 10 sheets has come back, its sheets are in the freezer, and 4 of them are damaged
- **THEN** the care assistant makes 4 successful calls of `report_damage` and 6 of `shelve_sheet` in the request
