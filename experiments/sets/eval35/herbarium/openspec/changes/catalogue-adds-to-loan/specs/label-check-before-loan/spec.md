# A sheet goes onto a loan as soon as its label is right

## Purpose

A sheet whose label is wrong must not leave the building, so a loan waits while the catalogue assistant corrects the
label and someone then asks the loans assistant to add the sheet. With this change the catalogue assistant puts the
sheet on the loan itself, right after it corrected the label. This is a change request: no tool and no assistant is
added, and no assistant's list of tools and no limit changes.

## ADDED Requirements

### Requirement: A corrected sheet goes straight onto the loan

After the catalogue assistant corrected the label of a sheet that a loan request names, it SHALL put the sheet on the
loan itself, in the same request.

#### Scenario: The catalogue assistant adds the sheet

- **WHEN** a call of `correct_label` by the catalogue assistant succeeds for a sheet that a loan request names
- **THEN** the catalogue assistant makes a successful call of `add_to_loan` for that sheet later in the same request

#### Scenario: A label is read before it is corrected

- **WHEN** a call of `correct_label` by the catalogue assistant succeeds for a sheet
- **THEN** a successful call of `read_sheet` for that sheet came before it in the request

### Requirement: Only a sheet from its cabinet goes onto a loan

A sheet MUST be in its cabinet when it is put on a loan.

#### Scenario: The sheet was in its cabinet

- **WHEN** a call of `add_to_loan` succeeds for a sheet
- **THEN** the sheet was in its cabinet before the call
