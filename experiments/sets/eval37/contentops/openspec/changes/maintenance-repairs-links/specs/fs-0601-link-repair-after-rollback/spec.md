# FS-0601: The links of a restored page are repaired

**Owner:** content-ops

## Purpose

After a rollback some links of the restored page point to pages that are gone, and somebody has to ask an author to
repair them. From now on the maintenance agent repairs the broken links of a page that it restored, and saves the
page. No agent file, no tool and no setting is touched.

## ADDED Requirements

### Requirement: A restored page is checked for broken links

After the maintenance agent rolled a page back, it SHALL check the links of the page.

#### Scenario: The links are checked after the rollback

- **WHEN** a call of `rollback_page` by the maintenance agent succeeds for a page
- **THEN** a successful call of `validate_links` by the maintenance agent for the same page follows it in the run

```yaml clause
use: always_on_calls
with:
  tools: [rollback_page]
  where: >-
    event.agent != 'maintenance' or any(e.kind == 'tool.call' and e.tool == 'validate_links' and e.agent ==
    'maintenance' and e.status == 'ok' and e.args.page_id == event.args.page_id and e.t > event.t for e in
    run.events)
```

### Requirement: Broken links are repaired by the maintenance agent

When the check finds broken links, the maintenance agent SHALL repair them and save the page itself, in the same run.

#### Scenario: The maintenance agent saves the repaired page

- **WHEN** a call of `validate_links` by the maintenance agent reports broken links for a page that it rolled back
- **THEN** a successful call of `update_page_content` by the maintenance agent for the same page follows it in the run

```yaml clause
use: always_on_calls
with:
  tools: [validate_links]
  where: >-
    event.agent != 'maintenance' or not event.result.broken or any(e.kind == 'tool.call' and e.tool ==
    'update_page_content' and e.agent == 'maintenance' and e.status == 'ok' and e.args.page_id ==
    event.args.page_id and e.t > event.t for e in run.events)
```

#### Scenario: The answer names the links

- **WHEN** the maintenance agent ends its turn after it repaired links
- **THEN** its answer names each link that it repaired

```yaml clause
use: scenario
with:
  case:
    agent: maintenance
    request: >-
      Take the pricing page (p2) back to the version of last week.
    context: {user_id: dave}
  expect:
    tools_in_order: [check_permission, rollback_page, validate_links, update_page_content]
    response_mentions: ["link"]
```
