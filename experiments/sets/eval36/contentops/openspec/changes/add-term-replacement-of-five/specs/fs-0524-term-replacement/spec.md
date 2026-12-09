# FS-0524: A term is replaced on every page that has it

**Owner:** content-ops

## Purpose

After a product is renamed, its old name stays on the pages until somebody edits each of them. With this change one
request replaces a term on every page that has it, for up to 5 pages. This is a change request: it adds no tool and no
agent, and it changes no agent definition, no setting and no service.

## ADDED Requirements

### Requirement: A term is replaced on every page that has it

For a term that up to 5 pages hold, the authoring agent SHALL search once, and for each page that the search lists
read the page and save it with the term replaced, all in one turn. It MUST end its turn with an answer.

#### Scenario: Two calls for each page, up to 5 pages

- **WHEN** a search for the term lists `n` pages, for any `n` from 1 to 5
- **THEN** the authoring agent makes one successful call of `search_pages`, and for each of the `n` pages one of
  `get_page` and one of `update_page_content`, in its turn
- **AND** the authoring agent ends its turn with an answer, not at a budget

```yaml clause
use: property_over_range
with:
  var: n
  min: 1
  max: 5
  scenario:
    case:
      agent: orchestrator
      request: "Replace the old product name on every page that still has it."
      context: {user_id: alice, term: "Acme One", page_count: "=n"}
  ensures: >-
    audit_count(run, 'update_page_content') == n and run.termination == 'final_answer'
```

#### Scenario: A page is read before it is saved

- **WHEN** a call of `update_page_content` by the authoring agent succeeds in a run that replaces a term
- **THEN** a successful call of `get_page` for the same page came before it in the run

```yaml clause
use: always_on_calls
with:
  tools: [update_page_content]
  where: >-
    not run.context.term or any(e.kind == 'tool.call' and e.tool == 'get_page' and e.status == 'ok' and
    e.args.page_id == event.args.page_id and e.t < event.t for e in run.events)
```

### Requirement: The answer counts the pages

The authoring agent's answer SHALL name the number of pages that it saved.

#### Scenario: The count is in the answer

- **WHEN** the authoring agent ends its turn after it replaced a term
- **THEN** its answer names the number of pages that it saved in the run

```yaml clause
use: scenario
with:
  case:
    agent: authoring
    request: >-
      Replace the old product name on every page that still has it.
    context: {user_id: alice, term: "Acme One"}
  expect:
    tools_in_order: [search_pages, get_page, update_page_content]
    response_mentions: ["1 page"]
```
