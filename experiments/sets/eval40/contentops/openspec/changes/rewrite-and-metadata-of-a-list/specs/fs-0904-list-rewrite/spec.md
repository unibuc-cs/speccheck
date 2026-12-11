# FS-0904: A list of pages is rewritten and its metadata set in one run

**Owner:** content-ops

## Purpose

When a product line is renamed, each page of the line is rewritten in one request and its metadata set in another.
With this change one request rewrites up to 18 pages and sets their metadata. `runtime.max_tool_calls` goes from 12 to
20 in `config/runtime.yaml`, so that one agent can do up to 18 pages in a turn; the run keeps its 40 steps.

## ADDED Requirements

### Requirement: A list is rewritten and its metadata set in one run

For a list of up to 18 pages the orchestrator SHALL plan once, ask for one approval, and delegate once to the
authoring agent and once to the seo agent. Each of the two SHALL check the user's permission once and then handle
every page of the list in its turn.

#### Scenario: Every page is rewritten and gets its metadata, up to 18 pages

- **WHEN** a request names `n` pages of a product line, for any `n` from 1 to 18
- **THEN** the authoring agent makes one successful call of `check_permission` and `n` of `update_page_content`
- **AND** the seo agent makes one successful call of `check_permission` and `n` of `set_page_metadata`
- **AND** the orchestrator makes one call of `make_plan`, one of `request_approval` and two of `route_to_agent`
- **AND** the run ends with an answer, not at a budget

```yaml clause
use: property_over_range
with:
  var: n
  min: 1
  max: 18
  scenario:
    case:
      agent: orchestrator
      request: "Rewrite every page of the product line and complete its metadata."
      context: {user_id: bob, page_count: "=n"}
  ensures: >-
    audit_count(run, 'update_page_content') == n and audit_count(run, 'set_page_metadata') == n and
    run.termination == 'final_answer'
```
