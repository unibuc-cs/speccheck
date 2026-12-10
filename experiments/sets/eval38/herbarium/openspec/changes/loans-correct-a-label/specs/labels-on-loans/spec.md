# A wrong label is corrected before the sheet is lent

## Purpose

A sheet with a wrong label goes out on a loan as it is, and the borrower writes back about it. When the loans
assistant reads a sheet for a loan and finds its label wrong, it now corrects the label before the sheet goes on the
loan.

## ADDED Requirements

### Requirement: A wrong label is corrected before the sheet is lent

Before the loans assistant puts a sheet with a wrong label on a loan, it SHALL correct the label.

#### Scenario: The loans assistant corrects the label

- **WHEN** a call of `read_sheet` by the loans assistant shows a label that does not name the species of the sheet
- **THEN** the loans assistant makes a successful call of `correct_label` for that sheet

#### Scenario: The sheet goes on the loan with the new label

- **WHEN** a call of `add_to_loan` by the loans assistant succeeds for a sheet whose label was wrong
- **THEN** the label of the sheet was corrected before it in the same request
