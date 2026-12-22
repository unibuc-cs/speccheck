## ADDED Requirements

### Requirement: Field repairs

A field repair SHALL grind the edge at once.

#### Scenario: A field blade is ground at once

- **WHEN** ines sends a field repair for a blade
- **THEN** `grind_edge` succeeds, and only then, once, `temper_blade` is called
