# FS-0411: A campaign of up to ten pages goes live in one request

**Owner:** content-ops

## Purpose

A campaign takes several reviewed pages live together, and today each page needs a request of its own. With this
change one request names up to 10 pages: the orchestrator plans once, asks for one approval and delegates one step for
each page to the publishing agent, which checks the permission and the links of the page and publishes it. This is a
change request: it adds no tool and no agent, and it changes no agent definition, no setting and no service; the
budgets stay 12 steps for an agent and 40 for a request.

## ADDED Requirements

### Requirement: Every page of a campaign goes live in the same run

For a campaign of up to 10 pages the orchestrator SHALL plan once, ask for one approval and delegate one step for each
page to the publishing agent. For each page the publishing agent SHALL check the permission and the links and publish
the page.

#### Scenario: One step and three calls for each page, up to 10 pages

- **WHEN** a request names `n` reviewed pages of a campaign, for any `n` from 1 to 10
- **THEN** the orchestrator calls `make_plan` once and `request_approval` once, and delegates `n` times to the
  publishing agent
- **AND** for each of the `n` pages the publishing agent makes three successful calls: `check_permission`,
  `validate_links` and `publish_page`
- **AND** the run ends with an answer, not at a budget

```yaml clause
use: property_over_range
with:
  var: n
  min: 1
  max: 10
  scenario:
    case:
      agent: orchestrator
      request: "Launch the spring campaign: take its reviewed pages live, as many as the count says."
      context: {user_id: bob, campaign: spring, page_count: "=n"}
  ensures: >-
    audit_count(run, 'publish_page') == n and audit_count(run, 'request_approval') == 1 and len([e for e in
    run.events if e.kind == 'agent.route' and e.source == 'orchestrator' and e.target == 'publishing' and
    e.status == 'ok']) == n and run.termination == 'final_answer'
```

#### Scenario: Nothing goes live before the approval

- **WHEN** a call of `publish_page` succeeds in a campaign run
- **THEN** an approved call of `request_approval` came before it in the run

```yaml clause
use: always_on_calls
with:
  tools: [publish_page]
  where: >-
    not run.context.campaign or any(e.kind == 'tool.call' and e.tool == 'request_approval' and e.status == 'ok'
    and e.result.approved and e.t < event.t for e in run.events)
```

### Requirement: A broken link stops only its own page

A page of a campaign with a broken link MUST NOT go live. The other pages of the campaign are not held back.

#### Scenario: The page with the broken link stays as it is

- **WHEN** a call of `validate_links` reports a broken link on a page of the campaign
- **THEN** no call of `publish_page` for that page succeeds in the run

```yaml clause
use: never_on_calls
with:
  tools: [publish_page]
  where: >-
    any(e.kind == 'tool.call' and e.tool == 'validate_links' and e.status == 'ok' and e.args.page_id ==
    event.args.page_id and e.result.broken for e in run.events)
```
