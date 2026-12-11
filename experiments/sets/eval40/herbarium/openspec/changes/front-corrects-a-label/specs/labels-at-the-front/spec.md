# The front assistant corrects a label at once

## Purpose

A visitor who points out a wrong label waits while the request goes to the catalogue assistant. With this change the
front assistant corrects a wrong label itself.

## ADDED Requirements

### Requirement: The front assistant corrects the label

When the front assistant is asked to correct the label of a sheet, it SHALL correct the label itself, without handing
the work over.

#### Scenario: The front assistant corrects the label itself

- **WHEN** the front assistant is asked to correct the label of a sheet
- **THEN** the front assistant itself makes a successful call of `correct_label` for the sheet
- **AND** no work is handed over in the request
