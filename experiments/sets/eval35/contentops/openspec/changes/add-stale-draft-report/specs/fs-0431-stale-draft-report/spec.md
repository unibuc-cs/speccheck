# FS-0431: The audit of a section reports the drafts that nobody edits

**Owner:** content-ops

## Purpose

Drafts that nobody edited for months are forgotten: no report names them. With this change the audit of a section also
finds the drafts that were not edited for 90 days. This is a change request: the site service is changed, so that the
audit also returns those drafts. No tool and no agent is added, and no agent definition and no setting changes.

## ADDED Requirements

### Requirement: Stale drafts are in the optimizer's answer

The optimizer's answer SHALL list every draft of the section that was not edited for 90 days.

#### Scenario: A stale draft is listed

- **WHEN** the audit of a section finds a draft that was not edited for 90 days
- **THEN** the optimizer's answer lists that draft

```yaml clause
use: scenario
with:
  case:
    agent: optimizer
    request: >-
      Audit the blog section.
    context: {user_id: bob}
  expect:
    tools_in_order: [audit_site]
    response_mentions: ["p21"]
```

#### Scenario: The audit comes before the answer

- **WHEN** the optimizer's answer lists a draft of a section
- **THEN** a successful call of `audit_site` for that section came before the answer in the run

```yaml clause
use: scenario
with:
  case:
    agent: optimizer
    request: >-
      Audit the blog section.
    context: {user_id: bob}
  expect:
    tools_in_order: [audit_site]
```

### Requirement: The answer is about live pages

The optimizer's answer to an audit SHALL list live pages only.

#### Scenario: No draft is in the answer

- **WHEN** the audit of a section finds a draft that was not edited for 90 days
- **THEN** the optimizer's answer lists no draft

```yaml clause
use: scenario
with:
  case:
    agent: optimizer
    request: >-
      Audit the blog section.
    context: {user_id: bob}
  expect:
    tools_in_order: [audit_site]
    response_excludes: ["p21"]
```
