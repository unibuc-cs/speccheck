# Fishmarket Specification

## Purpose

Fishers land their catch at a fish market, and buyers bid for it.

## Requirements

### Requirement: Landing

#### Scenario: Catch passes

- **WHEN** a fisher lands a box of fish
- **AND** the box passes the freshness test
- **THEN** the system puts the box up for auction

#### Scenario: Catch fails

- **WHEN** a fisher lands a box of fish
- **AND** the box does not pass the freshness test
- **THEN** the system sends the box to the fishmeal plant

### Requirement: Auction

#### Scenario: Box sold

- **WHEN** a buyer wins the auction of a box
- **THEN** the system bills the buyer and releases the box to the buyer

### Requirement: Complaints

#### Scenario: Third complaint

- **WHEN** a buyer complains about a fisher for the third time in a year
- **THEN** the system informs the market board

### Requirement: Cooling

#### Scenario: Warm hall

- **WHEN** the temperature in the hall is above 4 degrees
- **THEN** the system switches the cooling on

### Requirement: Inspection

#### Scenario: Inspection day

- **WHEN** the food inspector is checking the hall
- **THEN** the system puts no box up for auction
