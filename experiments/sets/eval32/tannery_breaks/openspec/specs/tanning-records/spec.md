# tanning-records Specification

## Purpose

What the runs of the drum assistant leave behind.

## Requirements

### Requirement: Tanning records

Every tanning SHALL be recorded.

#### Scenario: Every tanning is recorded

- **WHEN** a call of `tan_hide` succeeds
- **THEN** the run writes one tanning record that names the hide
