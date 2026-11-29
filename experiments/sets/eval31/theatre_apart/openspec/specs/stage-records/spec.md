# stage-records Specification

## Purpose

What the runs of the stage assistant leave behind.

## Requirements

### Requirement: Hanging records

Every hanging SHALL be recorded.

#### Scenario: Every hanging is recorded

- **WHEN** a call of `hang_set_piece` succeeds
- **THEN** the run writes one hanging record that names the set piece
