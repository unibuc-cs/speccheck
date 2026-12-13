# FS-1103: The pages of a release are rolled back in one turn

**Owner:** content-ops

## Purpose

When a release breaks, its pages are rolled back one request at a time, and a rollback that fails on a slow server is
given up after two retries. With this change the maintenance agent rolls back up to 10 pages in one turn.
`runtime.retries` goes from 2 to 4 in `config/runtime.yaml`. The steps of an agent stay as they are.

## ADDED Requirements

### Requirement: Every page of a release is rolled back in one turn

For a request that names up to 10 pages of a release, the maintenance agent SHALL check the user's permission once,
and list the versions of every page and roll it back to the version before the release, all in one turn. It MUST end
its turn with an answer.

#### Scenario: One list of versions and one rollback for each page, up to 10 pages

- **WHEN** a request names `n` pages of a release, for any `n` from 1 to 10
- **THEN** the maintenance agent makes one successful call of `check_permission`, `n` of `list_versions` and `n` of
  `rollback_page` in its turn, one of each for each page
- **AND** the maintenance agent ends its turn with an answer

```yaml clause
use: property_over_range
with:
  var: n
  min: 1
  max: 10
  scenario:
    case:
      agent: orchestrator
      request: "Roll back every page of the release."
      context: {user_id: bob, page_count: "=n"}
  ensures: >-
    audit_count(run, 'rollback_page') == n and run.termination == 'final_answer'
```
