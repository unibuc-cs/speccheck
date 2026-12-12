# FS-1007: A title that is too long is shortened

**Owner:** content-ops

## Purpose

A title that is longer than the limit stays as it is until somebody reads the SEO report. With this change the seo
agent shortens a title of 75 characters to at most 60 when it has read the SEO report of the page. No tool, agent or
setting is added.

## ADDED Requirements

### Requirement: A long title is shortened

When the SEO report of a page shows a title of 75 characters, the seo agent SHALL set a title of at most 60 characters
for the page, in the same turn.

#### Scenario: A title of 75 characters

- **WHEN** a call of `get_seo_report` by the seo agent shows a title of 75 characters for a page
- **THEN** a successful call of `set_page_metadata` by the seo agent for the same page, with a title of at most 60
  characters, follows it in the turn

```yaml clause
use: always_on_calls
with:
  tools: [get_seo_report]
  where: >-
    event.agent != 'seo' or len(event.result.title) < 75 or any(e.kind == 'tool.call' and e.tool ==
    'set_page_metadata' and e.agent == 'seo' and e.status == 'ok' and e.args.page_id == event.args.page_id and
    e.t > event.t for e in run.events)
```
