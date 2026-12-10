# The gate is closed behind the last boat

## Purpose

After the boats are in the chamber the gate behind them sometimes stays open until the gates get the work again. The
keeper now closes the gate behind the last boat itself, before it passes the work on.

## ADDED Requirements

### Requirement: The keeper closes the gate behind the boats

After the last boat of a locking was let in, the keeper SHALL close the gate behind it, before the keeper passes the
work to the pumps.

#### Scenario: The keeper closes the gate

- **WHEN** the keeper passes the work to the pumps in a passage in which boats were let into the chamber
- **THEN** a successful call of `close_gate` by the keeper came before that pass in the passage

#### Scenario: The level is read before the water moves

- **WHEN** a call of `fill_chamber` by the pumps succeeds
- **THEN** a successful call of `read_level` by the pumps came before it in the passage
