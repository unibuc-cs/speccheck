# FS-1106: The metrics of up to twelve pages are read in one turn

**Owner:** content-ops

## Purpose

The load times of a list of pages are asked for one page at a time, and the reader has to see which pages are slow.
With this change the insights agent reads the metrics of up to 12 pages in one turn and calls the slow ones slow. No
tool, agent or setting is added.

## ADDED Requirements

### Requirement: The metrics of every page of a list are read in one turn

For a request that names up to 12 pages, the insights agent SHALL read the metrics of every page, all in one turn. Its
answer SHALL call slow every page that loads slower than 3000 ms.

#### Scenario: One reading of the metrics for each page, up to 12 pages

- **WHEN** a request names `n` pages, for any `n` from 1 to 12
- **THEN** the insights agent makes `n` successful calls of `get_page_metrics` in its turn, one for each page
- **AND** the insights agent's answer calls slow every page of the list that loads slower than 3000 ms

```yaml clause
use: property_over_range
with:
  var: n
  min: 1
  max: 12
  scenario:
    case:
      agent: orchestrator
      request: "How fast do the pages of the list load?"
      context: {user_id: bob, page_count: "=n"}
  ensures: >-
    audit_count(run, 'get_page_metrics') == n and run.termination == 'final_answer'
```
