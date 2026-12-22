# milling-records Specification

## Purpose

What the runs of the mill assistant leave behind.

## Requirements

### Requirement: Shipping records

Every shipment SHALL be recorded.

#### Scenario: Every shipment is recorded

- **WHEN** a call of `ship_ream` succeeds
- **THEN** the run writes one shipping record that names the ream
