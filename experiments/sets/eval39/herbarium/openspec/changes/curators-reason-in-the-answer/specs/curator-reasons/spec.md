# The curator's reason is in the answer

## Purpose

When the curator refuses to sign, the answer says only that the request was refused. The answer gives the curator's
reason, and names the curator who signed a loan that was sent.

## ADDED Requirements

### Requirement: The curator's word is in the answer

The answer SHALL give the curator's reason for a refusal and the name of the curator who signed.

#### Scenario: A refusal gives the reason

- **WHEN** a call of `ask_curator` returns a refusal
- **THEN** the answer gives the curator's reason

#### Scenario: A sent loan names the curator

- **WHEN** a call of `send_loan` succeeds in a request
- **THEN** the answer names the curator who signed it
