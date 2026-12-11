# Sheets from a partner go straight back

## Purpose

Sheets that come back from a partner herbarium, which freezes them before it sends them, are frozen a second time.
Sheets of a loan from a partner herbarium go straight back to their cabinets.

## ADDED Requirements

### Requirement: No second freezing

The sheets of a loan returned by a partner herbarium SHALL go back to their cabinets at once.

#### Scenario: The returned sheets are in their cabinets

- **WHEN** a call of `receive_loan` succeeds for a loan returned by a partner herbarium
- **THEN** every sheet of the loan is in its cabinet right after the call, and none is in the freezer
