# loading-records Specification

## Purpose

What the runs of the weighbridge assistant leave behind.

## Requirements

### Requirement: Loading records

Every loading SHALL be recorded.

#### Scenario: Every loading is recorded

- **WHEN** a call of `load_truck` succeeds
- **THEN** the run writes one loading record that names the truck
