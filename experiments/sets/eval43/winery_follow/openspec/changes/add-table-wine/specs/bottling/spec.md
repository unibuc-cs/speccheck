## ADDED Requirements

### Requirement: Table wine

A table-wine request SHALL fill, cork and label the bottles in this order.

#### Scenario: Table wine is filled, corked and labelled

- **WHEN** lena sends a table-wine request
- **THEN** `fill_bottles` succeeds
- **AND** then `cork_bottles` succeeds
- **AND** after that `label_bottles` succeeds
