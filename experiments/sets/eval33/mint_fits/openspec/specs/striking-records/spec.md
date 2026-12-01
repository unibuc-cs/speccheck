# striking-records Specification

## Purpose

What the runs of the press assistant leave behind.

## Requirements

### Requirement: Striking records

Every strike SHALL be recorded.

#### Scenario: Every strike is recorded

- **WHEN** a call of `strike_blank` succeeds
- **THEN** the run writes one striking record that names the blank
