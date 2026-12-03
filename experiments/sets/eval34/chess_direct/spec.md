# Chess Specification

## Purpose

Players enter the tournaments of a chess club and report their results.

## Requirements

### Requirement: Entry

#### Scenario: Place free

- **WHEN** a player enters a tournament
- **AND** a place is free
- **THEN** the system adds the player to the starting list

#### Scenario: Tournament full

- **WHEN** a player enters a tournament
- **AND** no place is free
- **THEN** the system puts the player on the reserve list

### Requirement: Results

#### Scenario: Result reported

- **WHEN** a player reports the result of a game
- **THEN** the system records the result and publishes it on the club board

### Requirement: Fair play

#### Scenario: Second late arrival

- **WHEN** a player arrives late for a game for the second time in a tournament
- **THEN** the system informs the arbiter

### Requirement: Clocks

#### Scenario: Long game

- **WHEN** a game has lasted more than 4 hours
- **THEN** the system asks the arbiter to adjourn the game

### Requirement: Privacy

#### Scenario: Result kept private

- **WHEN** a player reports the result of a game
- **THEN** the system keeps the result out of public view
