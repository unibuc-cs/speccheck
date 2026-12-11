# FS-0813: A page without links validates at once

**Owner:** content-ops

## Purpose

A page with no links is sent through the whole link check, which takes as long as for any other page. A page without
links gets a validation with no broken link at once.

## ADDED Requirements

### Requirement: A page without links is clean

The validation of a page that has no links SHALL report no broken link.

#### Scenario: No links, no broken links

- **WHEN** `validate_links` is audited for a page that has no links
- **THEN** its broken count is 0
