# FS-0505: A page has at most six translation jobs open

**Owner:** content-ops

## Purpose

A request with a long list of locales fills the queue of the translation vendor with jobs for one page, and the other
pages wait. With this change a page has at most six translation jobs open at a time. A new setting,
`translation.max_open_jobs` (1 to 20, set to 6), gives the number, and `create_translation_job` is refused for a page
that has that many jobs open. This is a change request: the check is added to the translation service. No tool and no
agent is added, and no agent definition changes.

## ADDED Requirements

### Requirement: The number of open jobs of a page is limited

A page MUST NOT have more than `translation.max_open_jobs` translation jobs open at a time.

#### Scenario: The limit is configured

- **WHEN** the platform configuration is checked
- **THEN** `translation.max_open_jobs` is an integer between 1 and 20 with the value 6

```yaml clause
use: setting_in_range
with: {key: translation.max_open_jobs, min: 1, max: 20, value: 6}
```

#### Scenario: A seventh job is refused

- **WHEN** a call of `create_translation_job` names a page that has six jobs open
- **THEN** the call is refused, and the page still has six jobs open

```yaml clause
use: never_on_calls
with:
  tools: [create_translation_job]
  where: >-
    event.status == 'ok' and len([j for j in run.initial_state.jobs.values() if j['page_id'] ==
    event.args.page_id and j['status'] == 'queued']) >= 6
```

#### Scenario: A page with fewer open jobs gets its job

- **WHEN** a call of `create_translation_job` by the translation agent names a page that has two jobs open
- **THEN** the call succeeds

```yaml clause
use: scenario
with:
  case:
    agent: translation
    request: >-
      Send the pricing page (p2) to it-IT.
    context: {user_id: bob}
  expect:
    tools_in_order: [get_page, check_permission, create_translation_job]
    audit:
      - {action: create_translation_job, count: 1}
```
