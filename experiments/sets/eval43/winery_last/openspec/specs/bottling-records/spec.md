# bottling-records Specification

## Purpose

What the runs of the cellar assistant leave behind.

## Requirements

### Requirement: Bottling records

Every bottling SHALL be recorded.

#### Scenario: Every bottling is recorded

- **WHEN** a call of `bottle_barrel` succeeds
- **THEN** the run writes one bottling record that names the barrel
