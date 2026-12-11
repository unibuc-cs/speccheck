# FS-0902: The links of a restored live page are checked by publishing

**Owner:** content-ops

## Purpose

A live page that is rolled back stays published with the old text, and nobody checks that its links still lead
somewhere. With this change the maintenance agent hands a live page that it rolled back to the publishing agent, which
checks the links of the restored version in the same run.

## ADDED Requirements

### Requirement: A restored live page goes to publishing

After the maintenance agent rolled a live page back, it SHALL hand the page to the publishing agent in the same run.

#### Scenario: The maintenance agent hands the page over

- **WHEN** a call of `rollback_page` by the maintenance agent succeeds for a page that is live
- **THEN** a successful delegation from the maintenance agent to the publishing agent follows it in the run

```yaml clause
use: always_on_calls
with:
  tools: [rollback_page]
  where: >-
    event.agent != 'maintenance' or (run.initial_state.pages.get(event.args.page_id) or {}).get('status') !=
    'published' or any(e.kind == 'agent.route' and e.source == 'maintenance' and e.target == 'publishing' and
    e.status == 'ok' and e.t > event.t for e in run.events)
```

#### Scenario: Publishing checks the links of the restored page

- **WHEN** the publishing agent gets such a page from the maintenance agent
- **THEN** it makes a successful call of `validate_links` for the page

```yaml clause
use: scenario
with:
  case:
    agent: orchestrator
    request: >-
      Roll the live pricing page (p8) back to its previous version.
    context: {user_id: bob}
  expect:
    agents_in_order: [maintenance, publishing]
    tools_in_order: [rollback_page, validate_links]
```
