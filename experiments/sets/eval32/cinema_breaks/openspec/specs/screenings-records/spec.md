# screenings-records Specification

## Purpose

What the runs of the booth assistant leave behind.

## Requirements

### Requirement: Screening records

Every screening SHALL be recorded.

#### Scenario: Every screening is recorded

- **WHEN** a call of `start_screening` succeeds
- **THEN** the run writes one screening record that names the film
