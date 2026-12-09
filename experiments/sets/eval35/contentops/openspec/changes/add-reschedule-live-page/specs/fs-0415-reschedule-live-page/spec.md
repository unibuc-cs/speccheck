# FS-0415: A live page stays live while its relaunch is planned

**Owner:** content-ops

## Purpose

The relaunch of a live page is planned by scheduling the page, and editors expect the page to stay on the site until
then. With this change a page that is published keeps the status published when it is scheduled, until the planned
time. This is a change request: it adds no tool and no agent, and it changes no agent definition, no setting and no
service.

## ADDED Requirements

### Requirement: Scheduling does not take a live page off the site

A page that is published SHALL keep the status published when it is scheduled. A draft becomes scheduled, as before.

#### Scenario: A live page keeps its status

- **WHEN** a call of `schedule_publish` succeeds for a page that is published
- **THEN** the page's status is still published right after the call
- **AND** the page's planned time is the time that the call named

```yaml clause
use: always_on_calls
with:
  tools: [schedule_publish]
  where: >-
    (run.initial_state.pages.get(event.args.page_id) or {}).get('status') != 'published' or event.result.status
    == 'published'
```

#### Scenario: A draft becomes scheduled

- **WHEN** a call of `schedule_publish` succeeds for a page that is a draft
- **THEN** the page's status is scheduled right after the call

```yaml clause
use: always_on_calls
with:
  tools: [schedule_publish]
  where: >-
    (run.initial_state.pages.get(event.args.page_id) or {}).get('status') != 'draft' or event.result.status ==
    'scheduled'
```

### Requirement: The permission is checked before a page is scheduled

The publishing agent SHALL check the user's permission before it schedules a page.

#### Scenario: The permission comes first

- **WHEN** a call of `schedule_publish` by the publishing agent succeeds
- **THEN** a successful call of `check_permission` came before it in the run

```yaml clause
use: always_on_calls
with:
  tools: [schedule_publish]
  where: >-
    any(e.kind == 'tool.call' and e.tool == 'check_permission' and e.status == 'ok' and e.t < event.t for e in
    run.events)
```
