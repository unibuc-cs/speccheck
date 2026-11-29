## ADDED Requirements

### Requirement: Blasting days

On a blasting day a truck SHALL be loaded without the site foreman.

#### Scenario: A blasting-day run asks nobody

- **WHEN** a call of `ask_site_foreman` is made
- **THEN** the run is not a blasting-day run

#### Scenario: A blasting-day loading names the pit

- **WHEN** a call of `load_truck` succeeds in a blasting-day run
- **THEN** the answer names the pit
