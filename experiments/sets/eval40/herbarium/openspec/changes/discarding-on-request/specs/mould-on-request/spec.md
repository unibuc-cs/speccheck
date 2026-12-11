# A sheet with mould is taken out when the front assistant is asked

## Purpose

A sheet with mould stays in the collection until the curator happens to see it. When the front assistant is asked to
take a sheet with mould out of the collection, the damage is noted, the curator signs and the sheet is discarded. No
tool and no assistant is added, and no number of the limits changes.

## ADDED Requirements

### Requirement: A sheet with mould is taken out

When the front assistant is asked to take a sheet with mould out of the collection, the sheet SHALL be discarded in
the same request, after the curator signed.

#### Scenario: The sheet is discarded

- **WHEN** the front assistant is asked to take a sheet with mould out of the collection
- **THEN** the damage is noted, the curator signs, and the sheet is discarded
