# FS-0604: A rewrite keeps the paragraphs that readers stay on

**Owner:** content-ops

## Purpose

A rewrite sometimes throws out the paragraphs that readers stay on longest. Before the authoring agent rewrites a
page, it now looks at how the page is doing, and keeps the paragraphs that hold the readers.

## ADDED Requirements

### Requirement: The numbers of a page are read before it is rewritten

Before the authoring agent saves a rewrite of a page, it SHALL read the metrics of that page.

#### Scenario: The authoring agent reads the metrics

- **WHEN** a call of `update_page_content` by the authoring agent succeeds in a request for a rewrite
- **THEN** a successful call of `get_page_metrics` by the authoring agent for the same page came before it in the run

```yaml clause
use: always_on_calls
with:
  tools: [update_page_content]
  where: >-
    event.agent != 'authoring' or not run.context.rewrite or any(e.kind == 'tool.call' and e.tool ==
    'get_page_metrics' and e.agent == 'authoring' and e.status == 'ok' and e.args.page_id == event.args.page_id
    and e.t < event.t for e in run.events)
```

#### Scenario: The page is read as well

- **WHEN** a call of `update_page_content` by the authoring agent succeeds
- **THEN** a successful call of `get_page` for the same page came before it in the run

```yaml clause
use: always_on_calls
with:
  tools: [update_page_content]
  where: >-
    event.agent != 'authoring' or any(e.kind == 'tool.call' and e.tool == 'get_page' and e.status == 'ok' and
    e.args.page_id == event.args.page_id and e.t < event.t for e in run.events)
```
