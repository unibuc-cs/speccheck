# Partner herbaria borrow twelve sheets

## Purpose

A partner herbarium that studies a whole genus needs more sheets than one loan holds. A loan to a partner herbarium
holds twelve sheets.

## ADDED Requirements

### Requirement: A partner loan holds twelve sheets

A loan to a partner herbarium SHALL hold twelve sheets.

#### Scenario: The twelfth sheet goes into a partner loan

- **WHEN** a call of `add_to_loan` adds the twelfth sheet to a loan for a partner herbarium and succeeds
- **THEN** the loan holds 12 sheets right after the call
