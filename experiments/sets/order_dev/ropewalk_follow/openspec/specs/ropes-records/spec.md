# ropes-records Specification

## Purpose

What the runs of the ropewalk assistant leave behind.

## Requirements

### Requirement: Rope records

Every rope SHALL be recorded.

#### Scenario: Every rope is recorded

- **WHEN** a call of `lay_rope` succeeds
- **THEN** the run writes one rope record that names the rope
