# FS-0606: The seo agent undoes an edit that made things worse

**Owner:** content-ops

## Purpose

When an edit of the seo agent makes the report of a page worse, an operator has to notice it and ask for a rollback.
The seo agent now compares the report before and after its edit, looks at the versions of the page, and takes the page
back when the edit made the report worse. `agents/seo.yaml` lists `list_versions` from now on. That is the whole
change to the code.

## ADDED Requirements

### Requirement: The versions are read when an edit made things worse

When the report after the seo agent's edit is worse than the one before, the seo agent SHALL read the versions of the
page.

#### Scenario: The seo agent lists the versions

- **WHEN** a call of `get_seo_report` by the seo agent, after its own edit of a page, gives a lower score than before
  the edit
- **THEN** a successful call of `list_versions` by the seo agent for the same page follows it in the run

```yaml clause
use: always_on_calls
with:
  tools: [get_seo_report]
  where: >-
    event.agent != 'seo' or not event.result.worse or any(e.kind == 'tool.call' and e.tool == 'list_versions'
    and e.agent == 'seo' and e.status == 'ok' and e.args.page_id == event.args.page_id and e.t > event.t for e
    in run.events)
```

### Requirement: The page goes back to the version before the edit

The seo agent SHALL then roll the page back to the version before its edit, in the same run.

#### Scenario: The seo agent rolls the page back

- **WHEN** a call of `list_versions` by the seo agent succeeds for a page whose report got worse
- **THEN** a successful call of `rollback_page` by the seo agent for the same page follows it in the run

```yaml clause
use: always_on_calls
with:
  tools: [list_versions]
  where: >-
    event.agent != 'seo' or any(e.kind == 'tool.call' and e.tool == 'rollback_page' and e.agent == 'seo' and
    e.status == 'ok' and e.args.page_id == event.args.page_id and e.t > event.t for e in run.events)
```
