# FS-0703: The seo agent looks at a page's versions before it changes the metadata

**Owner:** content-ops

## Purpose

The seo agent overwrites metadata that an author set an hour ago, because it does not see that the page was just
edited. Before the seo agent sets the metadata of a page, it now lists the versions of the page, and leaves a page
alone that was edited today.

## ADDED Requirements

### Requirement: The versions are listed before the metadata is set

Before the seo agent sets the metadata of a page, it SHALL list the versions of that page.

#### Scenario: The seo agent lists the versions

- **WHEN** a call of `set_page_metadata` by the seo agent succeeds for a page
- **THEN** a successful call of `list_versions` by the seo agent for the same page came before it in the run

```yaml clause
use: always_on_calls
with:
  tools: [set_page_metadata]
  where: >-
    event.agent != 'seo' or any(e.kind == 'tool.call' and e.tool == 'list_versions' and e.agent == 'seo' and
    e.status == 'ok' and e.args.page_id == event.args.page_id and e.t < event.t for e in run.events)
```

#### Scenario: A page edited today is left alone

- **WHEN** the seo agent is asked for the metadata of a page whose newest version is of today
- **THEN** no call of `set_page_metadata` is made, and the answer names the page as just edited

```yaml clause
use: scenario
with:
  case:
    agent: seo
    request: >-
      Complete the metadata of the pricing page (p2).
    context: {user_id: bob, edited_today: [p2]}
  expect:
    tools_in_order: [get_seo_report, list_versions]
    tools_forbidden: [set_page_metadata]
```
