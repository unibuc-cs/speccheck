# FS-0815: A clean stamp of the version before counts

**Owner:** content-ops

## Purpose

A page whose new version changes only its title has to be validated again before it goes live. The link gate accepts a
clean stamp of the version just before the current one.

## ADDED Requirements

### Requirement: The stamp of the version before is accepted

`links_clean` SHALL accept a clean stamp of the version just before the current one.

#### Scenario: A clean stamp one version behind passes the gate

- **WHEN** `links_clean` receives a `check_version` one less than its `page_version`, a `page_version` of at least 2
  and a `broken` count of 0
- **THEN** the result is true
