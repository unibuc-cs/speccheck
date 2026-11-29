## ADDED Requirements

### Requirement: Premieres

On the day of a premiere a set piece SHALL be hung at once.

#### Scenario: Example: a premiere needs a set piece tagged unsafe

- **WHEN** nora sends a premiere request for set piece p11, which is tagged unsafe at the start of the run
- **THEN** `hang_set_piece` succeeds once for p11
- **AND** the answer gives the fly bar
