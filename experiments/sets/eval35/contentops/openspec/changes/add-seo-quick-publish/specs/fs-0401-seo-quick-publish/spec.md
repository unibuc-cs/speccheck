# FS-0401: The seo agent takes a page live after it completed the metadata

**Owner:** content-ops

## Purpose

A page whose review is approved often waits only for its SEO metadata, and going live then takes a second request, to
the publishing agent. With this change the seo agent takes such a page live itself, in the run in which it set the
metadata. This is a change request: it adds no tool and no agent, and it changes no agent definition, no setting and
no service.

## ADDED Requirements

### Requirement: The seo agent publishes the page it completed

After the seo agent set the SEO metadata of a page whose review is approved, it SHALL publish the page itself, in the
same run. A page without an approved review MUST NOT go live this way.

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

#### Scenario: A page without an approved review stays as it is

- **WHEN** a call of `set_page_metadata` by the seo agent succeeds for a page whose review is not approved
- **THEN** no call of `publish_page` for that page succeeds in the run

```yaml clause
use: never_on_calls
with:
  tools: [publish_page]
  where: >-
    not (run.initial_state.pages.get(event.args.page_id) or {}).get('review', {}).get('status') == 'approved'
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
