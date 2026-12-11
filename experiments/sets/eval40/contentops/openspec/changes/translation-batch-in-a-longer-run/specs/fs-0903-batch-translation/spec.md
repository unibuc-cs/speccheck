# FS-0903: A list of pages is sent to translation in one run

**Owner:** content-ops

## Purpose

Pages are sent to translation one request at a time, and a campaign of a dozen pages takes a dozen requests. With this
change one request sends up to 12 pages to translation into one locale. `runtime.max_run_tool_calls` goes from 40 to
50 in `config/runtime.yaml` for it; an agent keeps its 12 steps.

## ADDED Requirements

### Requirement: Every page of a list is sent to translation in one turn

For a request that names one locale and up to 12 pages, the translation agent SHALL check the user's permission once
and create one translation job for each page, all in one turn. It MUST end its turn with an answer.

#### Scenario: One job for each page, up to 12 pages

- **WHEN** a request names one locale and `n` pages, for any `n` from 1 to 12
- **THEN** the translation agent makes one successful call of `check_permission` and `n` of `create_translation_job`
  in its turn, one for each page
- **AND** the translation agent ends its turn with an answer, not at a budget

```yaml clause
use: property_over_range
with:
  var: n
  min: 1
  max: 12
  scenario:
    case:
      agent: orchestrator
      request: "Send every page of the list to translation into French."
      context: {user_id: bob, locale: fr-FR, page_count: "=n"}
  ensures: >-
    audit_count(run, 'create_translation_job') == n and run.termination == 'final_answer'
```
