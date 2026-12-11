# FS-0812: One broken link is tolerated

**Owner:** content-ops

## Purpose

A page with a single broken link to an external site that is down for an hour cannot go live. The link gate accepts a
stamp of the current version with one broken link.

## ADDED Requirements

### Requirement: One broken link passes the gate

`links_clean` SHALL accept a stamp of the current version with one broken link.

#### Scenario: A stamp with one broken link is clean enough

- **WHEN** `links_clean` receives a `check_version` equal to its `page_version` of at least 1 and a `broken` count of
  1
- **THEN** the result is true
