## ADDED Requirements

### Requirement: Rush orders

A rush order SHALL release the batch at once.

#### Scenario: A rush batch is released at once

- **WHEN** omar sends a rush order for a batch
- **THEN** `release_batch` succeeds first
- **AND** `cup_sample` is called a single time, following `release_batch`
