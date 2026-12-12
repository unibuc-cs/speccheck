# FS-1005: Up to ten pages are rewritten in one turn

**Owner:** content-ops

## Purpose

A rewrite of several pages is split by hand into one request for each page. With this change the authoring agent
rewrites up to 10 pages in one turn. No tool, agent or setting is added.

## ADDED Requirements

### Requirement: Up to ten pages are rewritten in one turn

For a request that names up to 10 pages, the authoring agent SHALL check the user's permission once and update every
page, all in one turn. It MUST end its turn with an answer.

#### Scenario: One update for each page, up to 10 pages

- **WHEN** a request names `n` pages to rewrite, for any `n` from 1 to 10
- **THEN** the authoring agent makes one successful call of `check_permission` and `n` of `update_page_content` in its
  turn
- **AND** the authoring agent ends its turn with an answer

```yaml clause
use: property_over_range
with:
  var: n
  min: 1
  max: 10
  scenario:
    case:
      agent: orchestrator
      request: "Rewrite every page of the list."
      context: {user_id: bob, page_count: "=n"}
  ensures: >-
    audit_count(run, 'update_page_content') == n and run.termination == 'final_answer'
```
