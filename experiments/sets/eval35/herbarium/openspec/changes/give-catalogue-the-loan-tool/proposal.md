## Why

A sheet whose label is wrong must not leave the building, so a loan waits while the catalogue assistant corrects the
label and someone then asks the loans assistant to add the sheet.

## What Changes

- With this change the catalogue assistant puts the sheet on the loan itself, right after it corrected the label.
- In the code: The catalogue assistant's list of tools gets `add_to_loan`, and the spec loans is modified with it. No
  tool is new and no limit changes.

## Capabilities

### New Capabilities
- `label-check-before-loan`: A sheet goes onto a loan as soon as its label is right

### Modified Capabilities

- `loans`: A loan is put together by the loans assistant
