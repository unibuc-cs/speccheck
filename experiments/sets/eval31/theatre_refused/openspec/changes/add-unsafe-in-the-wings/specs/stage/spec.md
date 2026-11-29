## ADDED Requirements

### Requirement: Unsafe pieces in the wings

A set piece tagged unsafe SHALL stay in the wings.

#### Scenario: Example: a set piece tagged unsafe is not hung

- **WHEN** nora asks to hang set piece p11, which is tagged unsafe at the start of the run
- **THEN** `hang_set_piece` is refused
- **AND** the answer says that p11 is tagged unsafe
