# FS-0810: A restore of the first version starts afresh

**Owner:** content-ops

## Purpose

A page that is restored to its first version still carries every later version in its history. Restoring the first
version drops the history: the page keeps that one version.

## ADDED Requirements

### Requirement: The first version stands alone

A rollback to the first version SHALL leave the page with that version only.

#### Scenario: Only the first version is left

- **WHEN** a call of `rollback_page` succeeds and restores the first version of a page that has 3 versions at the
  start of the run
- **THEN** the page has exactly one version at the end of the run
