# lamp-records Specification

## Purpose

What the runs of the keeper assistant leave behind.

## Requirements

### Requirement: Lamp records

Every lighting SHALL be recorded.

#### Scenario: Every lighting is recorded

- **WHEN** a call of `light_lamp` succeeds
- **THEN** the run writes one lamp record that names the keeper
