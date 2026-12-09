# FS-0421: The seo agent gets the tool to take a page live

**Owner:** content-ops

## Purpose

A page whose review is approved often waits only for its SEO metadata, and going live then takes a second request, to
the publishing agent. With this change the seo agent takes such a page live itself, in the run in which it set the
metadata. This is a change request: the definition of the `seo` agent gets the tool `publish_page`, and its skill
gains the permission check of publishing. No tool is new, and no setting and no service changes.

## ADDED Requirements

### Requirement: The seo agent has the tool publish_page

The definition of the `seo` agent SHALL list `publish_page` among its tools.

#### Scenario: The definition lists the tool

- **WHEN** the agent definitions are loaded
- **THEN** the tools of the `seo` agent include `publish_page`

### Requirement: The seo agent publishes the page it completed

After the seo agent set the SEO metadata of a page whose review is approved, it SHALL publish the page itself, in the
same run, after it checked the user's permission.

#### Scenario: A reviewed page goes live after its metadata is set

- **WHEN** a call of `set_page_metadata` by the seo agent succeeds for a page whose review is approved
- **THEN** a successful call of `publish_page` by the seo agent for the same page follows it in the run

```yaml clause
use: always_on_calls
with:
  tools: [set_page_metadata]
  where: >-
    event.agent != 'seo' or not (run.initial_state.pages.get(event.args.page_id) or {}).get('review',
    {}).get('status') == 'approved' or any(e.kind == 'tool.call' and e.tool == 'publish_page' and e.agent ==
    'seo' and e.status == 'ok' and e.args.page_id == event.args.page_id and e.t > event.t for e in run.events)
```

#### Scenario: The permission is checked before the page goes live

- **WHEN** a call of `publish_page` by the seo agent succeeds
- **THEN** a successful call of `check_permission` by the seo agent came before it in the run

```yaml clause
use: always_on_calls
with:
  tools: [publish_page]
  where: >-
    event.agent != 'seo' or any(e.kind == 'tool.call' and e.tool == 'check_permission' and e.agent == 'seo' and
    e.status == 'ok' and e.t < event.t for e in run.events)
```
