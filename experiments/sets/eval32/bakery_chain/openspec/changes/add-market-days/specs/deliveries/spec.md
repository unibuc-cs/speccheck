## ADDED Requirements

### Requirement: Market days

On a market day a crate SHALL be dispatched without the head baker.

#### Scenario: A market-day run asks nobody

- **WHEN** a call of `ask_head_baker` is made
- **THEN** the run is not a market-day run

#### Scenario: A market-day dispatch names the stall

- **WHEN** a call of `dispatch_crate` succeeds in a market-day run
- **THEN** the answer names the stall
