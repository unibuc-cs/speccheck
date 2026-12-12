# FS-1008: The metadata of up to 20 pages is set in one turn

**Owner:** content-ops

## Purpose

Setting the metadata of more than 11 pages stops when the seo agent runs out of steps, and the rest is done in a
second request. With this change the seo agent sets the metadata of up to 20 pages in one turn.
`runtime.max_tool_calls` goes from 12 to 25 in `config/runtime.yaml`; the run keeps its 40 steps.

## ADDED Requirements

### Requirement: Up to 20 pages get their metadata in one turn

For a request that names up to 20 pages, the seo agent SHALL check the user's permission once and set the metadata of
every page, all in one turn. It MUST end its turn with an answer.

#### Scenario: One update of the metadata for each page, up to 20 pages

- **WHEN** a request names `n` pages, for any `n` from 1 to 20
- **THEN** the seo agent makes one successful call of `check_permission` and `n` of `set_page_metadata` in its turn,
  one for each page
- **AND** the seo agent ends its turn with an answer

```yaml clause
use: property_over_range
with:
  var: n
  min: 1
  max: 20
  scenario:
    case:
      agent: orchestrator
      request: "Complete the metadata of every page of the list."
      context: {user_id: bob, page_count: "=n"}
  ensures: >-
    audit_count(run, 'set_page_metadata') == n and run.termination == 'final_answer'
```
