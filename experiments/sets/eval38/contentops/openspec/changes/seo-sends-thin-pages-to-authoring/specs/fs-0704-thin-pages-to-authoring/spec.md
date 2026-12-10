# FS-0704: A page with too little text goes to authoring

**Owner:** content-ops

## Purpose

The seo agent cannot write a description for a page with two lines of text. It says so, and the request ends there.
When the SEO report of a page says that its text is too thin for a description, the seo agent delegates the page to
authoring directly, in the same run.

## ADDED Requirements

### Requirement: A page with too little text goes to authoring

When its report says that a page's text is too thin, the seo agent SHALL hand the page to the authoring agent itself,
in the same run.

#### Scenario: The seo agent delegates to authoring

- **WHEN** a call of `get_seo_report` by the seo agent reports thin text for a page
- **THEN** a successful delegation from the seo agent to the authoring agent follows it in the run

```yaml clause
use: always_on_calls
with:
  tools: [get_seo_report]
  where: >-
    event.agent != 'seo' or not event.result.thin_text or any(e.kind == 'agent.route' and e.source == 'seo' and
    e.target == 'authoring' and e.status == 'ok' and e.t > event.t for e in run.events)
```

#### Scenario: The answer says where the page is

- **WHEN** a run ends after such a delegation
- **THEN** the seo agent's answer says that the page is with the authoring agent

```yaml clause
use: scenario
with:
  case:
    agent: seo
    request: >-
      Complete the metadata of the careers page (p11).
    context: {user_id: bob}
  expect:
    agents_in_order: [seo, authoring]
    response_mentions: ["authoring"]
```
