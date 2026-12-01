## ADDED Requirements

### Requirement: Manifests

A manifest request SHALL name every container of a ship.

#### Scenario: Up to 80 containers are named

- **WHEN** olaf asks for the manifest of a ship with k containers
- **AND** k is between 1 and 80
- **THEN** `read_manifest` is called once
- **AND** the answer names k containers
