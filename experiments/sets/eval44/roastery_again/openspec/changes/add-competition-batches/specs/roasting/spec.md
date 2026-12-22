## ADDED Requirements

### Requirement: Competition batches

A competition order SHALL cup the batch before and after the release.

#### Scenario: A competition batch is cupped twice

- **WHEN** omar sends a competition order for a batch
- **THEN** `cup_sample` succeeds
- **AND** then `release_batch` succeeds
- **AND** following that `cup_sample` succeeds a second time
