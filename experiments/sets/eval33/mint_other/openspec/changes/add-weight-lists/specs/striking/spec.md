## ADDED Requirements

### Requirement: Weight lists

A weight request SHALL show the weight of every coin of a batch.

#### Scenario: Every list of up to 90 weights is shown

- **WHEN** vera asks for the weights of a batch of b coins, for every b from 1 up to 90
- **THEN** `read_scale_log` is called once
- **AND** the answer shows b weights
