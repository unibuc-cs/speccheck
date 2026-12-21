# furnace-records Specification

## Purpose

What the runs of the furnace assistant leave behind.

## Requirements

### Requirement: Furnace records

Every vase SHALL be recorded.

#### Scenario: Every vase is recorded

- **WHEN** a call of `blow_vase` succeeds
- **THEN** the run writes one furnace record that names the vase
