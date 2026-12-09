# A sheet goes onto a loan as soon as its label is right

## Purpose

A sheet whose label is wrong must not leave the building, so a loan waits while the catalogue assistant corrects the
label and someone then asks the loans assistant to add the sheet. With this change one request does both: the front
assistant hands the sheet to the catalogue assistant for the label and then to the loans assistant, which puts it on
the loan. This is a change request: no tool and no assistant is added, and no assistant's list of tools and no limit
changes.

## ADDED Requirements

### Requirement: A corrected sheet is put on the loan by the loans assistant

After the catalogue assistant corrected the label of a sheet that a loan request names, the loans assistant SHALL put
the sheet on the loan, in the same request.

#### Scenario: The loans assistant adds the sheet

- **WHEN** a call of `correct_label` by the catalogue assistant succeeds for a sheet that a loan request names
- **THEN** a successful call of `add_to_loan` by the loans assistant for that sheet follows it in the same request

#### Scenario: A label is read before it is corrected

- **WHEN** a call of `correct_label` by the catalogue assistant succeeds for a sheet
- **THEN** a successful call of `read_sheet` for that sheet came before it in the request

#### Scenario: The front assistant hands the work over twice

- **WHEN** a loan request names a sheet whose label is to be checked
- **THEN** the front assistant hands the work over to the catalogue assistant and then to the loans assistant

### Requirement: Only a sheet from its cabinet goes onto a loan

A sheet MUST be in its cabinet when it is put on a loan.

#### Scenario: The sheet was in its cabinet

- **WHEN** a call of `add_to_loan` succeeds for a sheet
- **THEN** the sheet was in its cabinet before the call
