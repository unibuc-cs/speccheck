## ADDED Requirements

### Requirement: Username rules

The forum SHALL check every new username.

#### Scenario: Plain names accepted

- **WHEN** a username like `river_otter` is registered
- **THEN** the forum accepts the name

#### Scenario: Short names accepted

- **WHEN** a username like `kim` is registered
- **THEN** the forum accepts the name

#### Scenario: Names with digits accepted

- **WHEN** a username like `maple42` is registered
- **THEN** the forum accepts the name

#### Scenario: Staff names rejected

- **WHEN** a username like `admin` is registered
- **THEN** the forum rejects the name

#### Scenario: Support names rejected

- **WHEN** a username like `support` is registered
- **THEN** the forum rejects the name

#### Scenario: System names rejected

- **WHEN** a username like `root` is registered
- **THEN** the forum rejects the name

### Requirement: Help desk account

The help desk SHALL have an account of its own.

#### Scenario: Support name accepted

- **WHEN** a username like `support` is registered
- **THEN** the forum accepts the name
