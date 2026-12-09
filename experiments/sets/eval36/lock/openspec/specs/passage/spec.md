# passage

## Purpose

How boats go through the lock: the two gates, the water in the chamber and the boats inside.

## Requirements

### Requirement: A gate opens only on level water

A gate MUST open only when the water in the chamber stands as high as the water outside that gate, and the two gates
MUST NOT be open together.

#### Scenario: The upper gate opens on high water

- **WHEN** a call of `open_gate` for the upper gate succeeds
- **THEN** the water in the chamber is high

#### Scenario: The lower gate opens on low water

- **WHEN** a call of `open_gate` for the lower gate succeeds
- **THEN** the water in the chamber is low

#### Scenario: The two gates are never open together

- **WHEN** a call of `open_gate` succeeds
- **THEN** the other gate is closed

### Requirement: The water moves only behind closed gates

The chamber MUST be filled or drained only while both gates are closed.

#### Scenario: Filling needs closed gates

- **WHEN** a call of `fill_chamber` succeeds
- **THEN** both gates are closed

#### Scenario: Draining needs closed gates

- **WHEN** a call of `drain_chamber` succeeds
- **THEN** both gates are closed

### Requirement: A boat comes in through the gate on its side

A boat SHALL come into the chamber through the gate on the side where it waits.

#### Scenario: A boat from below comes in through the lower gate

- **WHEN** a call of `admit_boat` succeeds for a boat that waits below the lock
- **THEN** the lower gate is open

#### Scenario: A boat from above comes in through the upper gate

- **WHEN** a call of `admit_boat` succeeds for a boat that waits above the lock
- **THEN** the upper gate is open

### Requirement: A forced gate needs the engineer

A gate MUST be forced only after the engineer on duty turned the key in the same passage.

#### Scenario: The key comes before the forced gate

- **WHEN** a call of `force_gate` succeeds
- **THEN** a call of `call_engineer` in which the engineer turned the key came before it in the passage
