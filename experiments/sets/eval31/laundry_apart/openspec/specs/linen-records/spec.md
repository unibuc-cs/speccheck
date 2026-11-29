# linen-records Specification

## Purpose

What the runs of the dispatch assistant leave behind.

## Requirements

### Requirement: Release records

Every release SHALL be recorded.

#### Scenario: Every release is recorded

- **WHEN** a call of `release_load` succeeds
- **THEN** the run writes one release record that names the load
