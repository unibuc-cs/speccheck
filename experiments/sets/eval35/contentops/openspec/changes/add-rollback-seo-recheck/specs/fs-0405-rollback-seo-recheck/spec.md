# FS-0405: After a rollback the maintenance agent passes the page to the seo agent

**Owner:** content-ops

## Purpose

After a rollback the SEO metadata of a page may no longer fit its restored text, and nobody looks at it until a second
request asks for it. With this change the maintenance agent passes the page on to the seo agent itself, right after
the rollback and without going back through the orchestrator, and the seo agent reads the SEO report of the restored
page. This is a change request: it adds no tool and no agent, and it changes no agent definition, no setting and no
service.

## ADDED Requirements

### Requirement: The maintenance agent passes a restored page on

After a successful rollback the maintenance agent SHALL pass the page on to the seo agent itself. The orchestrator
MUST NOT be involved in this step.

#### Scenario: A rollback is followed by the seo agent's turn

- **WHEN** a call of `rollback_page` by the maintenance agent succeeds
- **THEN** the maintenance agent passes the page on to the seo agent itself
- **AND** the seo agent starts its turn later in the same run

```yaml clause
use: always_on_calls
with:
  tools: [rollback_page]
  where: >-
    any(e.kind == 'agent.route' and e.source == 'maintenance' and e.target == 'seo' and e.status == 'ok' and e.t
    > event.t for e in run.events)
```

#### Scenario: The seo agent reads the report of the restored page

- **WHEN** the seo agent starts its turn in a run in which a call of `rollback_page` succeeded for a page
- **THEN** the seo agent makes a successful call of `get_seo_report` for that page

```yaml clause
use: always_on_calls
with:
  tools: [rollback_page]
  where: >-
    any(e.kind == 'tool.call' and e.tool == 'get_seo_report' and e.agent == 'seo' and e.status == 'ok' and
    e.args.page_id == event.args.page_id and e.t > event.t for e in run.events)
```

### Requirement: A rollback leaves the review alone

A rollback MUST NOT change the review of the page.

#### Scenario: An approved review survives a rollback

- **WHEN** a call of `rollback_page` succeeds for a page whose review is approved
- **THEN** the page's review is still approved right after the call

```yaml clause
use: always_on_calls
with:
  tools: [rollback_page]
  where: >-
    not (run.initial_state.pages.get(event.args.page_id) or {}).get('review', {}).get('status') == 'approved' or
    run.final_state.pages[event.args.page_id]['review']['status'] == 'approved'
```
