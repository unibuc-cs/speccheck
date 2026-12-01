# watering-records Specification

## Purpose

What the runs of the bench assistant leave behind.

## Requirements

### Requirement: Watering records

Every watering SHALL be recorded.

#### Scenario: Every watering is recorded

- **WHEN** a call of `water_tray` succeeds
- **THEN** the run writes one watering record that names the tray
