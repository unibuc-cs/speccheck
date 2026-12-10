# FS-0608: The brand check reads the page as it is saved

**Owner:** content-ops

## Purpose

The brand agent checks the text that a request quotes, and the page may hold another text by then. With this change
the brand agent is given `get_page`, and checks the text of the page as it is saved.

## ADDED Requirements

### Requirement: The saved text is what is checked

On a brand check of a page the brand agent SHALL read the page first.

#### Scenario: The brand agent reads the page

- **WHEN** a call of `check_brand_policy` by the brand agent succeeds for a page
- **THEN** a successful call of `get_page` by the brand agent for the same page came before it in the run

```yaml clause
use: always_on_calls
with:
  tools: [check_brand_policy]
  where: >-
    event.agent != 'brand' or any(e.kind == 'tool.call' and e.tool == 'get_page' and e.agent == 'brand' and
    e.status == 'ok' and e.args.page_id == event.args.page_id and e.t < event.t for e in run.events)
```

#### Scenario: The guidelines are read

- **WHEN** a call of `check_brand_policy` by the brand agent succeeds
- **THEN** a successful call of `get_brand_guidelines` came before it in the run

```yaml clause
use: always_on_calls
with:
  tools: [check_brand_policy]
  where: >-
    event.agent != 'brand' or any(e.kind == 'tool.call' and e.tool == 'get_brand_guidelines' and e.status ==
    'ok' and e.t < event.t for e in run.events)
```
