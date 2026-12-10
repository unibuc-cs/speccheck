# FS-0607: A page with a broken link is not sent to translation

**Owner:** content-ops

## Purpose

A page with a broken link is sent to translation, and the broken link comes back in every locale. Before a page is
sent to translation, its links are now checked by the translation agent, and a page with a broken link gets no job.

## ADDED Requirements

### Requirement: The links of a page are checked before a job is created

Before the translation agent creates a job for a page, it SHALL check the links of the page.

#### Scenario: The check comes before the job

- **WHEN** a call of `create_translation_job` by the translation agent succeeds for a page
- **THEN** a successful call of `validate_links` by the translation agent for the same page came before it in the run

```yaml clause
use: always_on_calls
with:
  tools: [create_translation_job]
  where: >-
    event.agent != 'translation' or any(e.kind == 'tool.call' and e.tool == 'validate_links' and e.agent ==
    'translation' and e.status == 'ok' and e.args.page_id == event.args.page_id and e.t < event.t for e in
    run.events)
```

### Requirement: A page with a broken link gets no job

The translation agent MUST NOT create a job for a page whose link check reports a broken link.

#### Scenario: No job after a failed check

- **WHEN** a call of `validate_links` by the translation agent reports a broken link for a page
- **THEN** no call of `create_translation_job` for that page succeeds later in the run

```yaml clause
use: never_on_calls
with:
  tools: [create_translation_job]
  where: >-
    any(e.kind == 'tool.call' and e.tool == 'validate_links' and e.result.broken and e.args.page_id ==
    event.args.page_id and e.t < event.t for e in run.events)
```
