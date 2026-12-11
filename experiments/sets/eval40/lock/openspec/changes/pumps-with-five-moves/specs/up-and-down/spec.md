# A boat goes up and comes back down in one passage

## Purpose

A boat that only visits the upper basin needs two passages, because the pumps have too few moves for both ways. With
this change `moves.pumps` goes from 3 to 5 in `settings.py`.

## ADDED Requirements

### Requirement: The pumps work both ways in one passage

When a boat goes up and comes back down in one passage, the pumps SHALL read the level before each of their two works,
fill the chamber once and drain it once.

#### Scenario: Up and down

- **WHEN** a boat goes up and comes back down in one passage
- **THEN** the pumps make 2 successful calls of `read_level`, 1 of `fill_chamber` and 1 of `drain_chamber`
