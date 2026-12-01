# lifting-records Specification

## Purpose

What the runs of the crane assistant leave behind.

## Requirements

### Requirement: Lifting records

Every lift SHALL be recorded.

#### Scenario: Every lift is recorded

- **WHEN** a call of `lift_container` succeeds
- **THEN** the run writes one lifting record that names the container
