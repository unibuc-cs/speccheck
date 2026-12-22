## ADDED Requirements

### Requirement: Retail bags

A retail request SHALL fill, seal and label the bag in this order.

#### Scenario: A retail bag is filled, sealed and labelled

- **WHEN** omar sends a retail request
- **THEN** `fill_bag` succeeds
- **AND** then `seal_bag` succeeds
- **AND** finally `label_bag` succeeds
