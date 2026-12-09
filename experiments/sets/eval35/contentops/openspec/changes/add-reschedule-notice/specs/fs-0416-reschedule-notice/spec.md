# FS-0416: The answer says that a scheduled live page is off the site

**Owner:** content-ops

## Purpose

Scheduling a live page changes its status from published to scheduled, and editors do not expect that. With this
change the publishing agent says so in its answer. This is a change request: it adds no tool and no agent, and it
changes no agent definition, no setting and no service.

## ADDED Requirements

### Requirement: The answer warns about a live page that was scheduled

When the publishing agent schedules a page that was published, it SHALL say in its answer that the page's status is
now scheduled.

#### Scenario: A live page becomes scheduled

- **WHEN** a call of `schedule_publish` succeeds for a page that is published
- **THEN** the page's status is scheduled right after the call

```yaml clause
use: always_on_calls
with:
  tools: [schedule_publish]
  where: >-
    (run.initial_state.pages.get(event.args.page_id) or {}).get('status') != 'published' or event.result.status
    == 'scheduled'
```

#### Scenario: The warning is in the answer

- **WHEN** the publishing agent ends its turn after it scheduled a page that was published
- **THEN** its answer says that the page's status is now scheduled

```yaml clause
use: scenario
with:
  case:
    agent: publishing
    request: >-
      Schedule the home page (p1) for 2026-12-24T08:00:00Z.
    context: {user_id: bob}
  expect:
    tools_in_order: [check_permission, schedule_publish]
    response_mentions: ["scheduled"]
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
