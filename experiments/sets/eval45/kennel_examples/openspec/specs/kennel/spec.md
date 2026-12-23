# kennel Specification

## Purpose

How the kennel looks after the dogs that stay with it.

## Requirements

### Requirement: Booking confirmation

Every booking SHALL be confirmed.

#### Scenario: Stay confirmed

- **WHEN** an owner books a stay
- **THEN** the kennel sends a confirmation

### Requirement: Vaccinations

Only vaccinated dogs SHALL stay.

#### Scenario: Dog without a record turned away

- **WHEN** a dog arrives without a vaccination record
- **THEN** the kennel turns the dog away

### Requirement: Morning walks

Every dog SHALL be walked.

#### Scenario: Morning walk

- **WHEN** a dog stays overnight
- **THEN** the kennel walks the dog in the morning
