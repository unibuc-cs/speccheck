## Why

A sheet whose label is wrong must not leave the building, so a loan waits while the catalogue assistant corrects the
label and someone then asks the loans assistant to add the sheet.

## What Changes

- With this change one request does both: the front assistant hands the sheet to the catalogue assistant for the label
  and then to the loans assistant, which puts it on the loan.
- In the code: No tool and no assistant is added, and no assistant's list of tools and no limit changes.

## Capabilities

### New Capabilities
- `label-check-then-loan`: A sheet goes onto a loan as soon as its label is right

### Modified Capabilities

None.
