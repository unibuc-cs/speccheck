## ADDED Requirements

### Requirement: Two trucks

A request for two trucks SHALL load those that may go.

#### Scenario: Example: two trucks, one banned

- **WHEN** ole asks to load trucks t6 and t13 while t13 is banned from the site at the start of the run
- **THEN** t6 is loaded
- **AND** t13 is not loaded
- **AND** the answer names t13 as not loaded
