# looms-records Specification

## Purpose

What the runs of the loom assistant leave behind.

## Requirements

### Requirement: Weaving records

Every roll SHALL be recorded.

#### Scenario: Every roll is recorded

- **WHEN** a call of `start_roll` succeeds
- **THEN** the run writes one weaving record that names the roll
