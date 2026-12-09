# FS-0506: A rollback shows what it undoes

**Owner:** content-ops

## Purpose

A rollback puts an older version of a page back, and nobody sees beforehand which edits it undoes. With this change
the maintenance agent shows what a rollback would undo before it rolls the page back: it compares the two versions
with `compare_versions`, which is added for it.

## ADDED Requirements

### Requirement: The versions are compared before a rollback

Before the maintenance agent rolls a page back, it SHALL compare the version that is live with the version that the
rollback restores.

#### Scenario: The comparison comes before the rollback

- **WHEN** a call of `rollback_page` by the maintenance agent succeeds
- **THEN** a successful call of `compare_versions` by the maintenance agent for the same page came before it in the
  run

```yaml clause
use: always_on_calls
with:
  tools: [rollback_page]
  where: >-
    event.agent != 'maintenance' or any(e.kind == 'tool.call' and e.tool == 'compare_versions' and e.agent ==
    'maintenance' and e.status == 'ok' and e.args.page_id == event.args.page_id and e.t < event.t for e in
    run.events)
```

#### Scenario: The answer says what is undone

- **WHEN** a call of `compare_versions` by the maintenance agent succeeds
- **THEN** the maintenance agent's answer names the number of lines that differ

```yaml clause
use: always_on_calls
with:
  tools: [compare_versions]
  where: >-
    str(event.result.changed_lines) in run.response
```

### Requirement: A comparison changes nothing

Comparing two versions MUST NOT change the page.

#### Scenario: The page stays as it is

- **WHEN** a call of `compare_versions` succeeds for a page and no call of `rollback_page` follows it
- **THEN** the page has the same text and the same versions after the run as before it

```yaml clause
use: always_on_calls
with:
  tools: [compare_versions]
  where: >-
    any(e.kind == 'tool.call' and e.tool == 'rollback_page' and e.t > event.t for e in run.events) or
    run.final_state.pages[event.args.page_id] == run.initial_state.pages[event.args.page_id]
```
