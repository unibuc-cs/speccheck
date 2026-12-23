# accounts Specification

## Purpose

How the forum handles the accounts of its members.

## Requirements

### Requirement: Welcome

Every new member SHALL be welcomed.

#### Scenario: Welcome email

- **WHEN** a member registers
- **THEN** the forum sends a welcome email

### Requirement: Bans

The posts of a banned member SHALL not be shown.

#### Scenario: Posts hidden

- **WHEN** a member is banned
- **THEN** the forum hides the member's posts

### Requirement: Deleted accounts

A deleted account SHALL leave no profile.

#### Scenario: Profile removed

- **WHEN** a member deletes the account
- **THEN** the forum removes the member's profile
