# processing-records Specification

## Purpose

What the runs of the factory assistant leave behind.

## Requirements

### Requirement: Rolling records

Every rolling SHALL be recorded.

#### Scenario: Every rolling is recorded

- **WHEN** a call of `roll_leaves` succeeds
- **THEN** the run writes one rolling record that names the lot
