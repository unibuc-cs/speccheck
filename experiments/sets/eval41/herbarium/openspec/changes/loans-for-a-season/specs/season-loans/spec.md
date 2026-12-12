# A loan runs for a season of fieldwork

## Purpose

A loan for a season of fieldwork is overdue before the season ends. With this change a loan runs 120 days instead of
90 (`loans.days`). The steps of an assistant stay as they are.

## ADDED Requirements

### Requirement: A loan for a season is put together in one request

For a request to lend 6 sheets for a season, signed by the curator, the loans assistant SHALL open one loan, put the 6
sheets on it and send it, in the same request.

#### Scenario: Six sheets for a season

- **WHEN** a request that the curator has signed asks to lend 6 sheets to a registered institution for a season
- **THEN** the loans assistant makes one successful call of `open_loan`, 6 of `add_to_loan` and one of `send_loan`
