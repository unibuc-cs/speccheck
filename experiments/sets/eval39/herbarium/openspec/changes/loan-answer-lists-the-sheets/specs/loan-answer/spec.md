# The answer lists the sheets of a loan

## Purpose

After a loan is sent, the borrower learns only how many sheets it holds. The answer to a sent loan lists every sheet
of the loan with its species.

## ADDED Requirements

### Requirement: The sheets are listed

The answer to a request whose loan was sent SHALL list every sheet of the loan.

#### Scenario: Every sheet is in the answer

- **WHEN** a call of `send_loan` succeeds in a request
- **THEN** the answer lists every sheet of the loan with its species
