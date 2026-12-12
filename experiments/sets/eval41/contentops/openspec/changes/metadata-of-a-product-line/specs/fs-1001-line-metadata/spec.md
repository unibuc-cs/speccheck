# FS-1001: The metadata of a product line is set in one turn

**Owner:** content-ops

## Purpose

The metadata of the pages of a product line is set one request at a time. With this change the seo agent sets the
metadata of up to 14 pages in one turn. No tool, agent or setting is added.

## ADDED Requirements

### Requirement: Up to 14 pages get their metadata in one turn

For a request that names up to 14 pages, the seo agent SHALL check the user's permission once and set the metadata of
every page, all in one turn. It MUST end its turn with an answer.

#### Scenario: One update of the metadata for each page, up to 14 pages

- **WHEN** a request names `n` pages, for any `n` from 1 to 14
- **THEN** the seo agent makes one successful call of `check_permission` and `n` of `set_page_metadata` in its turn,
  one for each page
- **AND** the seo agent ends its turn with an answer

```yaml clause
use: property_over_range
with:
  var: n
  min: 1
  max: 14
  scenario:
    case:
      agent: orchestrator
      request: "Complete the metadata of every page of the list."
      context: {user_id: bob, page_count: "=n"}
  ensures: >-
    audit_count(run, 'set_page_metadata') == n and run.termination == 'final_answer'
```
