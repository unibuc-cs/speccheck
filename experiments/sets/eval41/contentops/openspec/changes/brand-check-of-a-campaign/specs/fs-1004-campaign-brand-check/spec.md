# FS-1004: All the pages of a campaign are checked against the brand policy

**Owner:** content-ops

## Purpose

The pages of a campaign are checked against the brand policy one at a time, and a long campaign stops when the run
reaches 40 steps. With this change the brand agent checks up to 14 pages of a campaign in one turn.
`runtime.max_run_tool_calls` goes from 40 to 60 in `config/runtime.yaml`. The steps of an agent stay as they are.

## ADDED Requirements

### Requirement: Every page of a campaign is checked in one turn

For a request that names up to 14 pages of a campaign, the brand agent SHALL read the brand guidelines once and check
every page against the brand policy, all in one turn. It MUST end its turn with an answer.

#### Scenario: One check for each page, up to 14 pages

- **WHEN** a request names `n` pages of a campaign, for any `n` from 1 to 14
- **THEN** the brand agent makes one successful call of `get_brand_guidelines` and `n` of `check_brand_policy` in its
  turn
- **AND** the brand agent ends its turn with an answer

```yaml clause
use: property_over_range
with:
  var: n
  min: 1
  max: 14
  scenario:
    case:
      agent: orchestrator
      request: "Check every page of the campaign against the brand policy."
      context: {user_id: bob, page_count: "=n"}
  ensures: >-
    audit_count(run, 'check_brand_policy') == n and run.termination == 'final_answer'
```
