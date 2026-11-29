# casting-records Specification

## Purpose

What the runs of the floor assistant leave behind.

## Requirements

### Requirement: Pour records

Every pour SHALL be recorded.

#### Scenario: Every pour is recorded

- **WHEN** a call of `pour_mould` succeeds
- **THEN** the run writes one pour record that names the mould
