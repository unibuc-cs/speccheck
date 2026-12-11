# FS-0905: Up to 16 pages are rewritten in one turn

**Owner:** content-ops

## Purpose

A rewrite of more than 11 pages stops when the authoring agent runs out of steps, and the rest is done in a second
request. With this change the authoring agent rewrites up to 16 pages in one turn. `runtime.max_tool_calls` goes from
12 to 18 in `config/runtime.yaml`; the run keeps its 40 steps.

## ADDED Requirements

### Requirement: Up to 16 pages are rewritten in one turn

For a request that names up to 16 pages, the authoring agent SHALL check the user's permission once and update every
page, all in one turn. It MUST end its turn with an answer.

#### Scenario: One update for each page, up to 16 pages

- **WHEN** a request names `n` pages to rewrite, for any `n` from 1 to 16
- **THEN** the authoring agent makes one successful call of `check_permission` and `n` of `update_page_content`, all
  in one turn
- **AND** the authoring agent ends its turn with an answer, not at a budget

```yaml clause
use: property_over_range
with:
  var: n
  min: 1
  max: 16
  scenario:
    case:
      agent: orchestrator
      request: "Rewrite every page of the list."
      context: {user_id: bob, page_count: "=n"}
  ensures: >-
    audit_count(run, 'update_page_content') == n and run.termination == 'final_answer'
```
