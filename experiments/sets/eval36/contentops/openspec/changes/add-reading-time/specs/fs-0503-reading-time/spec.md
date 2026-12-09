# FS-0503: The insights agent says how long a page takes to read

**Owner:** content-ops

## Purpose

Editors ask how long a page takes to read, and nobody can say without counting the words by hand. With this change the
insights agent answers that question for a page.

## ADDED Requirements

### Requirement: The reading time of a page is estimated

On a question about the reading time of a page the insights agent SHALL estimate it with `estimate_reading_time` and
name the minutes in its answer.

#### Scenario: The estimate is made for the page

- **WHEN** a request asks how long a page takes to read
- **THEN** the insights agent makes a successful call of `estimate_reading_time` for the page

```yaml clause
use: scenario
with:
  case:
    agent: insights
    request: >-
      How long does the pricing page (p2) take to read?
    context: {user_id: carol}
  expect:
    tools_in_order: [estimate_reading_time]
    response_mentions: ["minutes"]
```

#### Scenario: The answer names the minutes

- **WHEN** a call of `estimate_reading_time` by the insights agent succeeds
- **THEN** the insights agent's answer names the number of minutes that the call returned

```yaml clause
use: always_on_calls
with:
  tools: [estimate_reading_time]
  where: >-
    str(event.result.minutes) in run.response
```

### Requirement: An estimate changes nothing

Estimating the reading time MUST NOT change a page.

#### Scenario: The pages stay as they are

- **WHEN** a call of `estimate_reading_time` succeeds
- **THEN** no page has another text or status after the call than before it

```yaml clause
use: always_on_calls
with:
  tools: [estimate_reading_time]
  where: >-
    run.final_state.pages == run.initial_state.pages
```
