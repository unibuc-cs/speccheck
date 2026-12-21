## ADDED Requirements

### Requirement: Double bisque

A double request SHALL bisque-fire the pot before and after the glazing.

#### Scenario: A double pot is bisque-fired twice

- **WHEN** ana sends a double request for a pot
- **THEN** `fire_bisque` succeeds
- **AND** then `glaze_pot` succeeds
- **AND** after that `fire_bisque` succeeds once more
