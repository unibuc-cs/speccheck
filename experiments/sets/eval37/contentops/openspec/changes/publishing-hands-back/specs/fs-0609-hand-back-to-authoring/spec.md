# FS-0609: A page with broken links goes back to authoring

**Owner:** content-ops

## Purpose

A page whose links are broken is refused for publication, and the request ends there: somebody has to start a new one
for the repair. A page that fails the link check now goes back to authoring in the same run. The publishing agent may
delegate from now on: `route_to_agent` goes into its definition. No other agent's definition changes.

## ADDED Requirements

### Requirement: A page with broken links goes back to authoring

When the link check of the publishing agent finds a broken link, the publishing agent SHALL hand the page to the
authoring agent itself, in the same run.

#### Scenario: The publishing agent delegates to authoring

- **WHEN** a call of `validate_links` by the publishing agent reports a broken link for a page
- **THEN** a successful delegation from the publishing agent to the authoring agent follows it in the run

```yaml clause
use: always_on_calls
with:
  tools: [validate_links]
  where: >-
    event.agent != 'publishing' or not event.result.broken or any(e.kind == 'agent.route' and e.source ==
    'publishing' and e.target == 'authoring' and e.status == 'ok' and e.t > event.t for e in run.events)
```

#### Scenario: The answer says where the page is

- **WHEN** a run ends after such a delegation
- **THEN** the publishing agent's answer says that the page is with the authoring agent

```yaml clause
use: scenario
with:
  case:
    agent: publishing
    request: >-
      Publish the spring page (p4).
    context: {user_id: bob}
  expect:
    tools_in_order: [check_permission, validate_links, route_to_agent]
    response_mentions: ["authoring"]
```
