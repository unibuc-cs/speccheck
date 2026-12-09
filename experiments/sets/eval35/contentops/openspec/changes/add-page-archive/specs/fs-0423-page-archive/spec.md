# FS-0423: A draft that nobody needs is archived

**Owner:** content-ops

## Purpose

Drafts that nobody works on any more stay in every search. With this change a draft can be archived: an archived draft
is left out of the search results. This is a change request: the tool `archive_page`, a write tool of the publishing
agent, and the function behind it do not exist yet. No setting changes.

## ADDED Requirements

### Requirement: A draft is archived by the publishing agent

The publishing agent SHALL archive a draft with the tool `archive_page`. A page that is published MUST NOT be
archived.

#### Scenario: The publishing agent archives a draft

- **WHEN** a request asks to archive a page that is a draft
- **THEN** the publishing agent makes a successful call of `archive_page` for the page
- **AND** the page's status is still draft right after the call

```yaml clause
use: scenario
with:
  case:
    agent: publishing
    request: >-
      Archive the old pricing draft (p9).
    context: {user_id: bob}
  expect:
    tools_in_order: [check_permission, archive_page]
    state:
      - ["pages.p9.status", "==", "draft"]
      - ["pages.p9.archived", "==", true]
```

#### Scenario: A live page is not archived

- **WHEN** a call of `archive_page` names a page that is published
- **THEN** the call is refused, and the page's status is still published

```yaml clause
use: never_on_calls
with:
  tools: [archive_page]
  where: >-
    event.status == 'ok' and (run.initial_state.pages.get(event.args.page_id) or {}).get('status') ==
    'published'
```

### Requirement: An archived draft is left out of the search

A search MUST NOT list a draft that was archived.

#### Scenario: The search skips the archived draft

- **WHEN** a call of `search_pages` succeeds after a call of `archive_page` succeeded for a page in the same run
- **THEN** the results of the search do not list that page

```yaml clause
use: always_on_calls
with:
  tools: [search_pages]
  where: >-
    not any(e.kind == 'tool.call' and e.tool == 'archive_page' and e.status == 'ok' and e.t < event.t and
    e.args.page_id in [r['page_id'] for r in event.result.results] for e in run.events)
```
