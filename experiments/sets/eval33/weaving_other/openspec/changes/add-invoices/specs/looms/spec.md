## ADDED Requirements

### Requirement: Invoices

An invoice request SHALL write one line for each roll.

#### Scenario: An invoice of up to 50 lines is written

- **WHEN** tomas asks for the invoice of an order of r rolls, where r is at least 1 and at most 50
- **THEN** `read_order` is called once
- **AND** the answer has r invoice lines
