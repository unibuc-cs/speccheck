## ADDED Requirements

### Requirement: Rye bread

Rye bread SHALL be dispatched in paper sacks.

#### Scenario: Example: rye bread

- **WHEN** pia sends a rye-bread request for crate c6
- **THEN** `dispatch_crate` succeeds once
- **AND** the answer names the paper sacks
