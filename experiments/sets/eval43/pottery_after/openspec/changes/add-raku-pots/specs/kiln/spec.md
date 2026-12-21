## ADDED Requirements

### Requirement: Raku pots

A raku request SHALL glaze the raw pot.

#### Scenario: A raku pot is glazed raw

- **WHEN** ana sends a raku request for a pot
- **THEN** `glaze_pot` succeeds
- **AND** `fire_bisque` is called only once in the run, after `glaze_pot`
