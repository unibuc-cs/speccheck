## ADDED Requirements

### Requirement: Kitchen knives

A kitchen order SHALL temper the blade and then grind its edge.

#### Scenario: A kitchen blade is tempered, then ground

- **WHEN** ines sends a kitchen order for a blade
- **THEN** `temper_blade` succeeds
- **AND** subsequently `grind_edge` succeeds
