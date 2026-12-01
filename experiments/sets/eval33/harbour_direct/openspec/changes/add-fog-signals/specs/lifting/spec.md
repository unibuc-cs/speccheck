## ADDED Requirements

### Requirement: Fog signals

A fog request SHALL sound the horn once for each ship in the roads.

#### Scenario: Up to 20 ships are signalled

- **WHEN** olaf sends a fog request for k ships in the roads
- **AND** k is between 1 and 20
- **THEN** `sound_horn` succeeds k times
- **AND** the answer names the ships
