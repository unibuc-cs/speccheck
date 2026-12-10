# FS-0709: A product is renamed on the whole site in one request

**Owner:** content-ops

## Purpose

When a product gets a new name, the pages that carry the old one are found by hand, and each is edited and sent to
review in a request of its own. A new workflow, the product rename: brand, then authoring, then publishing. One
request names the old and the new name; the pages that carry the old name are found, their text is rewritten, and the
edited pages are sent to review. No new tool, agent or setting.

## ADDED Requirements

### Requirement: A rename runs through three agents

For a product rename the orchestrator SHALL plan once and delegate to the brand agent, the authoring agent and the
publishing agent, in this order.

#### Scenario: Two pages carry the old name

- **WHEN** bob asks to rename the product Acme One to Acme Next, and the pages p4 and p9 carry the old name
- **THEN** both pages carry the new name, and a review is requested for each
- **AND** the plan delegates to brand, authoring and publishing, in this order

```yaml clause
use: scenario
with:
  case:
    agent: orchestrator
    request: >-
      Rename the product Acme One to Acme Next on every page.
    context: {user_id: bob}
  expect:
    agents_in_order: [brand, authoring, publishing]
    tools_in_order: [search_pages, update_page_content, request_review]
    response_mentions: ["p4", "p9"]
```

#### Scenario: A reviewer who is away leaves the pages as drafts of the new text

- **WHEN** the first scenario's request runs and no reviewer answers
- **THEN** the text of both pages is rewritten, a review is requested, and nothing is published

```yaml clause
use: scenario
with:
  case:
    agent: orchestrator
    request: >-
      Rename the product Acme One to Acme Next on every page.
    context: {user_id: bob, reviewer: away}
  expect:
    tools_forbidden: [publish_page, approve_review]
    response_mentions: ["review"]
```

### Requirement: The old name is searched before a page is edited

In a rename no page SHALL be edited before the pages were searched for the old name.

#### Scenario: The search comes first

- **WHEN** a call of `update_page_content` succeeds in a run that renames a product
- **THEN** a successful call of `search_pages` came before it in the run

```yaml clause
use: always_on_calls
with:
  tools: [update_page_content]
  where: >-
    not run.context.rename or any(e.kind == 'tool.call' and e.tool == 'search_pages' and e.status == 'ok' and
    e.t < event.t for e in run.events)
```
