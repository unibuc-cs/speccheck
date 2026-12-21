## ADDED Requirements

### Requirement: Weather rounds

A weather round SHALL read, forecast, signal and log in this order.

#### Scenario: A weather round goes in order

- **WHEN** jon sends a weather round
- **THEN** `read_barometer` succeeds
- **AND** then `send_forecast` succeeds
- **AND** then `sound_foghorn` succeeds
- **AND** after that `log_signal` succeeds
