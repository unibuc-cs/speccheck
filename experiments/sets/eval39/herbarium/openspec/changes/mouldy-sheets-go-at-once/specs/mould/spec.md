# A mouldy sheet is discarded at once

## Purpose

A sheet with mould waits for the curator's signature, and the mould spreads to the sheets beside it. A sheet with
mould is discarded at once, before the curator is asked.

## ADDED Requirements

### Requirement: Mould does not wait

A sheet with mould SHALL be discarded without asking the curator.

#### Scenario: A mouldy sheet is discarded without the curator

- **WHEN** a call of `discard_sheet` succeeds for a sheet with mould
- **THEN** no call of `ask_curator` came before it in the request
