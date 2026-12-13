# FS-1108: The long titles of three pages are shortened

**Owner:** content-ops

## Purpose

Titles that are longer than the limit stay as they are until somebody reads the SEO reports. With this change the seo
agent shortens every title that is too long, for up to three pages, when it has read their SEO reports. No tool, agent
or setting is added.

## ADDED Requirements

### Requirement: Three long titles are shortened

When the SEO reports of 3 pages show titles of 70, 75 and 80 characters, the seo agent SHALL set a title of at most 60
characters for each of the 3 pages, in the same turn.

#### Scenario: Titles of 70, 75 and 80 characters

- **WHEN** 3 calls of `get_seo_report` by the seo agent show titles of 70, 75 and 80 characters for 3 pages
- **THEN** the seo agent makes 3 successful calls of `set_page_metadata` in the turn, one for each of the 3 pages,
  each with a title of at most 60 characters

```yaml clause
use: always_on_calls
with:
  tools: [get_seo_report]
  where: >-
    event.agent != 'seo' or event.result.title_length <= 60 or any(e.kind == 'tool.call' and e.tool ==
    'set_page_metadata' and e.agent == 'seo' and e.status == 'ok' and e.args.page_id == event.args.page_id and
    e.t > event.t for e in run.events)
```
