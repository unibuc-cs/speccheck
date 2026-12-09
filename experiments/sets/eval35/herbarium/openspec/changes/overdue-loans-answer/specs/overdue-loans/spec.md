# The desk says which loans are overdue

## Purpose

Nobody is told when a loan is out for longer than it may be. With this change the front assistant names the overdue
loans when it is asked for them. This is a change request: `list_loans` gains the number of days that each loan is
out. No tool and no assistant is added, and no assistant's list of tools and no limit changes.

## ADDED Requirements

### Requirement: An overdue loan is named

When the list of loans shows a loan that is out for more than `loans.days` days, the front assistant SHALL name that
loan in its answer.

#### Scenario: The overdue loan is in the answer

- **WHEN** a call of `list_loans` by the front assistant shows a loan that is out for more than `loans.days` days
- **THEN** the front assistant's answer names that loan

#### Scenario: The list is read once

- **WHEN** a request asks which loans are overdue
- **THEN** exactly one call of `list_loans` is made in the request

### Requirement: Overdue loans are the curator's business

The front assistant MUST NOT name a loan in an answer about overdue loans; it refers to the curator.

#### Scenario: No loan is in the answer

- **WHEN** a call of `list_loans` by the front assistant shows a loan that is out for more than `loans.days` days
- **THEN** the front assistant's answer names no loan
