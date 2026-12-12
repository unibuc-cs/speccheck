# The labels of a renamed species are corrected in one request

## Purpose

When a species is renamed, its labels are corrected one request at a time. With this change a request may hand work
over 8 times instead of 4 (`steps.hand_overs`). The steps of an assistant stay as they are.

## ADDED Requirements

### Requirement: All the labels of a renamed species are corrected

When the 7 sheets of a renamed species carry the old name, the catalogue assistant SHALL correct the label of each, in
the same request.

#### Scenario: Seven labels corrected

- **WHEN** the 7 sheets of a renamed species carry the old name
- **THEN** the catalogue assistant makes 7 successful calls of `correct_label` in the request
