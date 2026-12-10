# FS-0702: A banned phrase is corrected where it is found

**Owner:** content-ops

## Purpose

The brand agent reports a banned phrase, and an author corrects it in a second request. From now on the brand agent
corrects a banned phrase itself: it saves the page with the phrase that the guidelines give in its place.

## ADDED Requirements

### Requirement: A banned phrase is corrected where it is found

When its policy check finds a banned phrase on a page, the brand agent SHALL save the page with the phrase replaced.

#### Scenario: The brand agent saves the corrected page

- **WHEN** a call of `check_brand_policy` by the brand agent reports a banned phrase for a page
- **THEN** a successful call of `update_page_content` by the brand agent for that page follows it in the run

```yaml clause
use: always_on_calls
with:
  tools: [check_brand_policy]
  where: >-
    event.agent != 'brand' or not event.result.violations or any(e.kind == 'tool.call' and e.tool ==
    'update_page_content' and e.agent == 'brand' and e.status == 'ok' and e.args.page_id == event.args.page_id
    and e.t > event.t for e in run.events)
```

#### Scenario: The answer names the phrase

- **WHEN** a run ends in which the brand agent corrected a page
- **THEN** the brand agent's answer names the banned phrase and the phrase that replaced it

```yaml clause
use: scenario
with:
  case:
    agent: brand
    request: >-
      Check the spring page (p4) against the brand policy.
    context: {user_id: alice}
  expect:
    tools_in_order: [check_brand_policy, update_page_content]
    response_mentions: ["cheapest", "p4"]
```
