# The wrong labels of a species are corrected in one request

## Purpose

A request that corrects the labels of a species stops when the request runs out of steps. With this change a request
may make 20 tool calls instead of 14 (`steps.per_request`), and the catalogue assistant corrects the wrong labels of a
species in one request. The steps of an assistant stay as they are.

## ADDED Requirements

### Requirement: The wrong labels of a species are corrected

When 5 sheets of a species carry a wrong label, the catalogue assistant SHALL find the sheets of the species and
correct the label of each of the 5, in the same request.

#### Scenario: Five labels corrected

- **WHEN** 5 sheets of a species carry a wrong label
- **THEN** the catalogue assistant makes one successful call of `find_sheets` and 5 of `correct_label` in the request
