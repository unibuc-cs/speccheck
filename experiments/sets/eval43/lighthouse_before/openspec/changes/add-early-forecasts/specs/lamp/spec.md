## ADDED Requirements

### Requirement: Early forecasts

An early request SHALL send the forecast first.

#### Scenario: An early forecast goes out first

- **WHEN** jon sends an early request
- **THEN** `send_forecast` succeeds
- **AND** after that `read_barometer` succeeds
