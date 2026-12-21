# kiln-records Specification

## Purpose

What the runs of the kiln assistant leave behind.

## Requirements

### Requirement: Glazing records

Every glazing SHALL be recorded.

#### Scenario: Every glazing is recorded

- **WHEN** a call of `glaze_pot` succeeds
- **THEN** the run writes one glazing record that names the pot
