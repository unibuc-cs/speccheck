# FS-0402: A plan sets the metadata of a page and takes it live

**Owner:** content-ops

## Purpose

A page whose review is approved often waits only for its SEO metadata, and going live then takes a second request, to
the publishing agent. With this change one request does both: the orchestrator plans two steps, the seo agent sets the
metadata and the publishing agent takes the page live, after a person approved it. This is a change request: it adds
no tool and no agent, and it changes no agent definition, no setting and no service.

## ADDED Requirements

### Requirement: Publishing takes the page live after seo completed it

In a run with a plan, after the seo agent set the SEO metadata of a page whose review is approved, the publishing
agent SHALL publish the page. Nothing goes live before a person approved it.

#### Scenario: A reviewed page goes live after its metadata is set

- **WHEN** a call of `set_page_metadata` by the seo agent succeeds for a page whose review is approved, in a run with
  a plan
- **THEN** a successful call of `publish_page` by the publishing agent for the same page follows it in the run

```yaml clause
use: always_on_calls
with:
  tools: [set_page_metadata]
  where: >-
    event.agent != 'seo' or not any(e.kind == 'tool.call' and e.tool == 'make_plan' and e.status == 'ok' for e
    in run.events) or not (run.initial_state.pages.get(event.args.page_id) or {}).get('review',
    {}).get('status') == 'approved' or any(e.kind == 'tool.call' and e.tool == 'publish_page' and e.agent ==
    'publishing' and e.status == 'ok' and e.args.page_id == event.args.page_id and e.t > event.t for e in
    run.events)
```

#### Scenario: The page goes live only after an approval

- **WHEN** a call of `publish_page` succeeds in a run with a plan
- **THEN** an approved call of `request_approval` by the orchestrator came before it in the run

```yaml clause
use: always_on_calls
with:
  tools: [publish_page]
  where: >-
    not any(e.kind == 'tool.call' and e.tool == 'make_plan' and e.status == 'ok' for e in run.events) or
    any(e.kind == 'tool.call' and e.tool == 'request_approval' and e.agent == 'orchestrator' and e.status ==
    'ok' and e.result.approved and e.t < event.t for e in run.events)
```

### Requirement: The report is read before the metadata is set

The seo agent SHALL read the SEO report of a page before it sets the page's metadata.

#### Scenario: The report comes first

- **WHEN** a call of `set_page_metadata` by the seo agent succeeds
- **THEN** a successful call of `get_seo_report` for the same page came before it in the run

```yaml clause
use: always_on_calls
with:
  tools: [set_page_metadata]
  where: >-
    event.agent != 'seo' or any(e.kind == 'tool.call' and e.tool == 'get_seo_report' and e.status == 'ok' and
    e.args.page_id == event.args.page_id and e.t < event.t for e in run.events)
```
