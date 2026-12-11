# The chamber is filled from the river in a drought

## Purpose

In a drought the pumps run dry before the chamber is full. In a drought the chamber is filled with the upper gate
open, from the river above.

## ADDED Requirements

### Requirement: The river fills the chamber in a drought

In a drought the chamber SHALL be filled with the upper gate open.

#### Scenario: The upper gate is open while the chamber fills

- **WHEN** a call of `fill_chamber` succeeds during a drought
- **THEN** the upper gate is open
