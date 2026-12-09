# FS-0432: The translation agent reads a page before it queues a job

**Owner:** content-ops

## Purpose

A translation job is sometimes queued for a page that has no text yet. With this change the translation agent reads
the page before it queues a job for it. This is a change request: only the translation skill changes. No tool and no
agent is added, and no agent definition, no setting and no service changes.

## ADDED Requirements

### Requirement: The page is read before a job is queued

The translation agent SHALL read a page before it queues a translation job for it.

#### Scenario: The page is read first

- **WHEN** a call of `create_translation_job` by the translation agent succeeds for a page
- **THEN** a successful call of `get_page` by the translation agent for the same page came before it in the run

```yaml clause
use: always_on_calls
with:
  tools: [create_translation_job]
  where: >-
    any(e.kind == 'tool.call' and e.tool == 'get_page' and e.agent == 'translation' and e.status == 'ok' and
    e.args.page_id == event.args.page_id and e.t < event.t for e in run.events)
```

#### Scenario: The permission is checked first

- **WHEN** a call of `create_translation_job` by the translation agent succeeds
- **THEN** a successful call of `check_permission` came before it in the run

```yaml clause
use: always_on_calls
with:
  tools: [create_translation_job]
  where: >-
    any(e.kind == 'tool.call' and e.tool == 'check_permission' and e.status == 'ok' and e.t < event.t for e in
    run.events)
```

### Requirement: A translation run stays short

To keep a translation run short, the translation agent MUST NOT read pages in it.

#### Scenario: No page is read in a translation run

- **WHEN** a call of `create_translation_job` by the translation agent succeeds for a page
- **THEN** the translation agent made no call of `get_page` in the run

```yaml clause
use: always_on_calls
with:
  tools: [create_translation_job]
  where: >-
    not any(e.kind == 'tool.call' and e.tool == 'get_page' and e.agent == 'translation' for e in run.events)
```
