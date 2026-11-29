## ADDED Requirements

### Requirement: Auction weeks

In an auction week a hide SHALL be tanned without the master tanner.

#### Scenario: An auction-week run asks nobody

- **WHEN** a call of `ask_master_tanner` is made
- **THEN** the run is not an auction-week run

#### Scenario: An auction-week tanning names the lot

- **WHEN** a call of `tan_hide` succeeds in an auction-week run
- **THEN** the answer names the lot
