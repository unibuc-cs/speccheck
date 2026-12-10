# FS-0602: A consent check names the fields with personal data

**Owner:** content-ops

## Purpose

A consent check says whether a user's data may be shown, and nobody knows which fields of the page hold such data. The
governance agent now reads the page in question and names the fields that hold personal data.

## ADDED Requirements

### Requirement: The page is read after the consent check

After a consent check for a page, the governance agent SHALL read the page itself.

#### Scenario: The governance agent reads the page

- **WHEN** a call of `check_consent` by the governance agent succeeds in a request that names a page
- **THEN** a successful call of `get_page` by the governance agent for that page follows it in the run

```yaml clause
use: always_on_calls
with:
  tools: [check_consent]
  where: >-
    event.agent != 'governance' or any(e.kind == 'tool.call' and e.tool == 'get_page' and e.agent ==
    'governance' and e.status == 'ok' and e.t > event.t for e in run.events)
```

### Requirement: The fields are named

The governance agent's answer SHALL name the fields of the page that hold personal data.

#### Scenario: The fields are in the answer

- **WHEN** the governance agent ends its turn after a consent check for a page
- **THEN** its answer names each field of the page that holds personal data

```yaml clause
use: scenario
with:
  case:
    agent: governance
    request: >-
      May we show the newsletter sign-ups on the contact page (p5)?
    context: {user_id: erin}
  expect:
    tools_in_order: [check_consent, get_page]
    response_mentions: ["email"]
```
