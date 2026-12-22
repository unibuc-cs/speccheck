# smithing-records Specification

## Purpose

What the runs of the forge assistant leave behind.

## Requirements

### Requirement: Grinding records

Every grinding SHALL be recorded.

#### Scenario: Every grinding is recorded

- **WHEN** a call of `grind_edge` succeeds
- **THEN** the run writes one grinding record that names the blade
