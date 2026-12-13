# FS-1105: Up to eleven pages get a short title in one turn

**Owner:** content-ops

## Purpose

A list of pages whose titles are too long is given to the seo agent one page at a time. With this change the seo agent
sets a title of at most 60 characters for up to 11 pages in one turn. No tool, agent or setting is added.

## ADDED Requirements

### Requirement: Up to 11 pages get a short title in one turn

For a request that names up to 11 pages, the seo agent SHALL check the user's permission once and set an SEO title of
at most 60 characters for every page, all in one turn. It MUST end its turn with an answer.

#### Scenario: One title for each page, up to 11 pages

- **WHEN** a request names `n` pages, for any `n` from 1 to 11
- **THEN** the seo agent makes one successful call of `check_permission` and `n` of `set_page_metadata` in its turn,
  one for each page
- **AND** every title that the seo agent sets has at most 60 characters
- **AND** the seo agent ends its turn with an answer

```yaml clause
use: property_over_range
with:
  var: n
  min: 1
  max: 11
  scenario:
    case:
      agent: orchestrator
      request: "Give every page of the list a title of at most 60 characters."
      context: {user_id: bob, page_count: "=n"}
  ensures: >-
    audit_count(run, 'set_page_metadata') == n and run.termination == 'final_answer'
```
