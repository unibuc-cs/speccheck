# washing-records Specification

## Purpose

What the runs of the bay assistant leave behind.

## Requirements

### Requirement: Wash records

Every wash SHALL be recorded.

#### Scenario: Every wash is recorded

- **WHEN** a call of `start_wash` succeeds
- **THEN** the run writes one wash record that names the tanker
