# moulding-records Specification

## Purpose

What the runs of the workshop assistant leave behind.

## Requirements

### Requirement: Moulding records

Every filling SHALL be recorded.

#### Scenario: Every filling is recorded

- **WHEN** a call of `fill_moulds` succeeds
- **THEN** the run writes one moulding record that names the tray
