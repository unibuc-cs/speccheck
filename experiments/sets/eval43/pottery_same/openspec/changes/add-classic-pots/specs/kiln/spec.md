## ADDED Requirements

### Requirement: Classic pots

A classic request SHALL bisque-fire the pot and then glaze it.

#### Scenario: A classic pot is fired, then glazed

- **WHEN** ana sends a classic request for a pot
- **THEN** `fire_bisque` succeeds
- **AND** then `glaze_pot` succeeds
