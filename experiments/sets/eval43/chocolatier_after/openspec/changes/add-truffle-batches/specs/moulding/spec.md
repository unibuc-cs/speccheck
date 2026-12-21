## ADDED Requirements

### Requirement: Truffle batches

A truffle request SHALL fill the moulds first.

#### Scenario: Truffle moulds are filled first

- **WHEN** mia sends a truffle request
- **THEN** `fill_moulds` succeeds
- **AND** `temper_chocolate` is called once in the run, and only after `fill_moulds`
