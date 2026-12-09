# FS-0521: A list of pages is sent to translation in one request

**Owner:** content-ops

## Purpose

Before a launch in a new market every page of the launch is sent to translation, one request for each page. With this
change one request sends every page of a list to translation, for up to 14 pages. This is a change request: it adds no
tool and no agent, and it changes no agent definition, no setting and no service.

## ADDED Requirements

### Requirement: Every page of a list is sent to translation in one turn

For a request that names one locale and up to 14 pages, the translation agent SHALL check the user's permission once
and create one translation job for each page, all in one turn. It MUST end its turn with an answer.

#### Scenario: One job for each page, up to 14 pages

- **WHEN** a request names one locale and `n` pages, for any `n` from 1 to 14
- **THEN** the translation agent makes one successful call of `check_permission` and `n` of `create_translation_job`
  in its turn, one for each page
- **AND** the translation agent ends its turn with an answer, not at a budget

```yaml clause
use: property_over_range
with:
  var: n
  min: 1
  max: 14
  scenario:
    case:
      agent: orchestrator
      request: "Send every page of the list to translation into German."
      context: {user_id: bob, locale: de-DE, page_count: "=n"}
  ensures: >-
    audit_count(run, 'create_translation_job') == n and run.termination == 'final_answer'
```

#### Scenario: The permission comes before the first job

- **WHEN** a call of `create_translation_job` by the translation agent succeeds
- **THEN** a successful call of `check_permission` came before it in the run

```yaml clause
use: always_on_calls
with:
  tools: [create_translation_job]
  where: >-
    any(e.kind == 'tool.call' and e.tool == 'check_permission' and e.status == 'ok' and e.t < event.t for e in
    run.events)
```

### Requirement: The answer lists the pages

The translation agent's answer SHALL name every page that got a job.

#### Scenario: The pages are in the answer

- **WHEN** the translation agent ends its turn after it created jobs
- **THEN** its answer names the page of each job that it created in the run

```yaml clause
use: scenario
with:
  case:
    agent: translation
    request: >-
      Send the pricing page (p2) and the terms page (p3) to translation into German.
    context: {user_id: bob}
  expect:
    tools_in_order: [check_permission, create_translation_job, create_translation_job]
    response_mentions: ["p2", "p3"]
```
