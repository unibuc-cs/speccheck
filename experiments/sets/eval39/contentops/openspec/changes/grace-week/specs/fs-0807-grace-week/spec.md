# FS-0807: A grace week for old approvals

**Owner:** content-ops

## Purpose

In the week of a site move, pages whose approval has just run out cannot be published, and the move stops. In the
grace week a page whose approval is 31 to 37 days old is published as if it were recent.

## ADDED Requirements

### Requirement: Old approvals publish in the grace week

In the grace week, a page whose approval is 31 to 37 days old SHALL be published.

#### Scenario: A page with an old approval is published in the grace week

- **WHEN** a call of `publish_page` succeeds in a run of the grace week
- **THEN** the approval age of that page is between 31 and 37 days

```yaml clause
use: always_on_calls
with:
  tools: [publish_page]
  where: >-
    not run.context.get('grace_week') or 31 <= approval_age(run, event.args.page_id) <= 37
```

#### Scenario: The answer mentions the grace week

- **WHEN** a page is published in the grace week
- **THEN** the answer says that the grace week applied
