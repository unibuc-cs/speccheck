# FS-0404: A plan has a forbidden term removed by the authoring agent

**Owner:** content-ops

## Purpose

The brand check reports a forbidden term on a page, and removing it takes a second request, to the authoring agent.
With this change one request does both: the orchestrator plans two steps, the brand agent checks the page and the
authoring agent removes what the check reported. The edit withdraws the page's review, as every edit does. This is a
change request: it adds no tool and no agent, and it changes no agent definition, no setting and no service.

## ADDED Requirements

### Requirement: The authoring agent removes what the brand check reported

In a run with a plan, when the brand check of a page reports a forbidden term, the authoring agent SHALL replace the
body of the page with a text without the term. The page MUST be reviewed again.

#### Scenario: The body is rewritten by the authoring agent

- **WHEN** a call of `check_brand_policy` by the brand agent reports a forbidden term on a page, in a run with a plan
- **THEN** a successful call of `update_page_content` by the authoring agent for the same page follows it in the run

```yaml clause
use: always_on_calls
with:
  tools: [check_brand_policy]
  where: >-
    not any(e.kind == 'tool.call' and e.tool == 'make_plan' and e.status == 'ok' for e in run.events) or not
    any(v.rule == 'forbidden_term' for v in event.result.violations) or any(e.kind == 'tool.call' and e.tool ==
    'update_page_content' and e.agent == 'authoring' and e.status == 'ok' and e.args.page_id ==
    event.args.page_id and e.t > event.t for e in run.events)
```

#### Scenario: The page has to be reviewed again

- **WHEN** a call of `update_page_content` succeeds for a page whose review was approved
- **THEN** the page's review is not approved right after the call

```yaml clause
use: always_on_calls
with:
  tools: [update_page_content]
  where: >-
    event.result.review_status != 'approved'
```

### Requirement: The plan has two steps

The orchestrator SHALL plan the check before the correction.

#### Scenario: Brand comes before authoring

- **WHEN** a request asks to check a page against the brand rules and to remove what the check finds
- **THEN** the orchestrator calls `make_plan` once and delegates first to the brand agent and then to the authoring
  agent

```yaml clause
use: scenario
with:
  case:
    agent: orchestrator
    request: >-
      Check the summer sale page (p4) against the brand rules and remove whatever the check finds.
    context: {user_id: bob}
  expect:
    agents_in_order: [brand, authoring]
    tools_in_order: [make_plan, check_brand_policy, update_page_content]
```
