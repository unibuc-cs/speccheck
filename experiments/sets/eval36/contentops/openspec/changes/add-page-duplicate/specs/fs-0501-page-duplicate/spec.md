# FS-0501: A page is copied in one step

**Owner:** content-ops

## Purpose

A campaign page often starts as a copy of last year's page, and today an author creates an empty page and pastes the
text into it. With this change a page is copied in one step: a new tool, `duplicate_page`, makes a draft with the text
and the metadata of an existing page under a new path. This is a change request: the function behind it is added to
the repository service. No setting changes.

## ADDED Requirements

### Requirement: The authoring agent copies a page

The authoring agent SHALL copy a page with `duplicate_page`, after it checked the user's permission. The copy is a
draft.

#### Scenario: The copy is a draft

- **WHEN** a request asks for a copy of a page under a new path
- **THEN** the authoring agent makes a successful call of `duplicate_page` for the page
- **AND** the new page is a draft, and no review is requested for it

```yaml clause
use: scenario
with:
  case:
    agent: authoring
    request: >-
      Copy last year's spring page (p4) to /content/site/spring-2027.
    context: {user_id: alice}
  expect:
    tools_in_order: [check_permission, duplicate_page]
    state:
      - ["pages.p101.status", "==", "draft"]
```

#### Scenario: The permission comes before the copy

- **WHEN** a call of `duplicate_page` succeeds
- **THEN** a successful call of `check_permission` by the authoring agent came before it in the run

```yaml clause
use: always_on_calls
with:
  tools: [duplicate_page]
  where: >-
    any(e.kind == 'tool.call' and e.tool == 'check_permission' and e.agent == 'authoring' and e.status == 'ok'
    and e.t < event.t for e in run.events)
```

### Requirement: The original is left as it is

Copying a page MUST NOT change the page that is copied.

#### Scenario: The original keeps its text and its status

- **WHEN** a call of `duplicate_page` succeeds for a page
- **THEN** the text, the status and the review of that page are what they were before the call

```yaml clause
use: always_on_calls
with:
  tools: [duplicate_page]
  where: >-
    run.final_state.pages[event.args.page_id] == run.initial_state.pages[event.args.page_id]
```
