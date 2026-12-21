## ADDED Requirements

### Requirement: Foreign pages

A foreign page SHALL be translated, tagged, published and cached in this order.

#### Scenario: A foreign page goes through every agent

- **WHEN** a foreign page is created
- **THEN** the translation agent translates it
- **AND** then the seo agent tags it
- **AND** then it is published
- **AND** after that the cache agent refreshes the cache
