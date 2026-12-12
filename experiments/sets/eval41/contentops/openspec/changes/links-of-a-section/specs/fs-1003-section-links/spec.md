# FS-1003: The links of a whole section are checked in one turn

**Owner:** content-ops

## Purpose

After a section of the site is moved, its pages are checked for broken links one request at a time, and a check that
fails on a slow server is given up after two retries. With this change the maintenance agent checks the links of up to
14 pages in one turn. `runtime.retries` goes from 2 to 3 in `config/runtime.yaml`. The steps of an agent stay as they
are.

## ADDED Requirements

### Requirement: Every page of a section is checked in one turn

For a request that names up to 14 pages of a section, the maintenance agent SHALL check the user's permission once and
check the links of every page, all in one turn. It MUST end its turn with an answer.

#### Scenario: One check of the links for each page, up to 14 pages

- **WHEN** a request names `n` pages of a section, for any `n` from 1 to 14
- **THEN** the maintenance agent makes one successful call of `check_permission` and `n` of `validate_links` in its
  turn
- **AND** the maintenance agent ends its turn with an answer

```yaml clause
use: property_over_range
with:
  var: n
  min: 1
  max: 14
  scenario:
    case:
      agent: orchestrator
      request: "Check the links of every page of the section."
      context: {user_id: bob, page_count: "=n"}
  ensures: >-
    audit_count(run, 'validate_links') == n and run.termination == 'final_answer'
```
