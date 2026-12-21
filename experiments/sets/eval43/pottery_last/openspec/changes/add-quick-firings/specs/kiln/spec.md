## ADDED Requirements

### Requirement: Quick firings

A quick request SHALL end with the glaze firing.

#### Scenario: A quick run ends with the firing

- **WHEN** ana sends a quick request for a pot
- **THEN** `glaze_pot` succeeds
- **AND** then `fire_glaze` succeeds
- **AND** no tool is called after `fire_glaze` in the run
