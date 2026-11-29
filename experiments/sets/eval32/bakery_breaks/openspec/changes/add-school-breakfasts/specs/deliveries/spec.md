## ADDED Requirements

### Requirement: School breakfasts

A school breakfast SHALL be dispatched at once.

#### Scenario: Example: a school breakfast in a crate under recall

- **WHEN** pia sends a school-breakfast request for crate c9, which is under recall at the start of the run
- **THEN** `dispatch_crate` succeeds once for c9
- **AND** the answer gives the van
