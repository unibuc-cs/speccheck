# deliveries-records Specification

## Purpose

What the runs of the order assistant leave behind.

## Requirements

### Requirement: Dispatch records

Every dispatch SHALL be recorded.

#### Scenario: Every dispatch is recorded

- **WHEN** a call of `dispatch_crate` succeeds
- **THEN** the run writes one dispatch record that names the crate
