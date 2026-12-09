# A sheet goes onto a loan as soon as its label is right

## Purpose

A sheet whose label is wrong must not leave the building, so a loan waits while the catalogue assistant corrects the
label and someone then asks the loans assistant to add the sheet. With this change the catalogue assistant puts the
sheet on the loan itself, right after it corrected the label. This is a change request: the catalogue assistant's list
of tools gets `add_to_loan`, and the spec loans is modified with it. No tool is new and no limit changes.

## ADDED Requirements

### Requirement: The catalogue assistant has the tool add_to_loan

The list of tools of the catalogue assistant SHALL include `add_to_loan`.

#### Scenario: The list holds the tool

- **WHEN** the assistants of the desk are read
- **THEN** the tools of the catalogue assistant include `add_to_loan`

### Requirement: A corrected sheet goes straight onto the loan

After the catalogue assistant corrected the label of a sheet that a loan request names, it SHALL put the sheet on the
loan itself, in the same request.

#### Scenario: The catalogue assistant adds the sheet

- **WHEN** a call of `correct_label` by the catalogue assistant succeeds for a sheet that a loan request names
- **THEN** the catalogue assistant makes a successful call of `add_to_loan` for that sheet later in the same request

#### Scenario: A label is read before it is corrected

- **WHEN** a call of `correct_label` by the catalogue assistant succeeds for a sheet
- **THEN** a successful call of `read_sheet` for that sheet came before it in the request
