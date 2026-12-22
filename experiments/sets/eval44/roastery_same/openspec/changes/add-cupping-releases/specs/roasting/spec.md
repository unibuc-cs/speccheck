## ADDED Requirements

### Requirement: Cupping releases

A cupping order SHALL cup the batch and then release it.

#### Scenario: A cupping batch is cupped, then released

- **WHEN** omar sends a cupping order for a batch
- **THEN** `cup_sample` succeeds first
- **AND** `release_batch` succeeds after it
