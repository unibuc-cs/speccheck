# plant-care Specification

## Purpose

How the nursery looks after its plants until they are sold.

## Requirements

### Requirement: Labels

Every potted plant SHALL carry its name.

#### Scenario: Label printed

- **WHEN** a plant is potted
- **THEN** the nursery prints a label with the plant's name

### Requirement: Frost

Tender plants SHALL be kept from frost.

#### Scenario: Plants moved indoors

- **WHEN** frost is forecast
- **THEN** the nursery moves the tender plants indoors

### Requirement: Sold plants

The stock list SHALL show only plants for sale.

#### Scenario: Sold plant removed

- **WHEN** a plant is sold
- **THEN** the nursery removes the plant from the stock list
