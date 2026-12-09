# FS-0406: A plan restores a page and has its SEO report read

**Owner:** content-ops

## Purpose

After a rollback the SEO metadata of a page may no longer fit its restored text, and nobody looks at it until a second
request asks for it. With this change one request does both: the orchestrator plans two steps, the maintenance agent
restores the page and the seo agent reads the SEO report of the restored page. This is a change request: it adds no
tool and no agent, and it changes no agent definition, no setting and no service.

## ADDED Requirements

### Requirement: The seo agent follows the maintenance agent in the plan

In a run with a plan, after a successful rollback the orchestrator SHALL delegate the page to the seo agent.

#### Scenario: A rollback is followed by the seo agent's turn

- **WHEN** a call of `rollback_page` by the maintenance agent succeeds in a run with a plan
- **THEN** a successful delegation from the orchestrator to the seo agent follows it in the run

```yaml clause
use: always_on_calls
with:
  tools: [rollback_page]
  where: >-
    not any(e.kind == 'tool.call' and e.tool == 'make_plan' and e.status == 'ok' for e in run.events) or
    any(e.kind == 'agent.route' and e.source == 'orchestrator' and e.target == 'seo' and e.status == 'ok' and
    e.t > event.t for e in run.events)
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
