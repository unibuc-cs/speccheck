# FS-0403: The brand agent removes a forbidden term itself

**Owner:** content-ops

## Purpose

The brand check reports a forbidden term on a page, and removing it takes a second request, to the authoring agent.
With this change the brand agent removes the term itself, in the run that found it. This is a change request: it adds
no tool and no agent, and it changes no agent definition, no setting and no service.

## ADDED Requirements

### Requirement: A forbidden term is removed in the run that finds it

When the brand check of a page reports a forbidden term, the brand agent SHALL remove the term from the body of the
page itself. A page without a violation MUST stay as it is.

#### Scenario: The brand agent rewrites the body

- **WHEN** a call of `check_brand_policy` by the brand agent reports a forbidden term on a page
- **THEN** the brand agent replaces the body of that page with a text without the term
- **AND** the page has one more version at the end of the run

```yaml clause
use: always_on_calls
with:
  tools: [check_brand_policy]
  where: >-
    not any(v.rule == 'forbidden_term' for v in event.result.violations) or any(e.kind == 'tool.call' and e.tool
    == 'update_page_content' and e.agent == 'brand' and e.status == 'ok' and e.args.page_id ==
    event.args.page_id and e.t > event.t for e in run.events)
```

#### Scenario: A page without a violation is not touched

- **WHEN** a call of `check_brand_policy` reports no violation for a page
- **THEN** no version is added to that page in the run

```yaml clause
use: never_on_calls
with:
  tools: [update_page_content]
  where: >-
    any(e.kind == 'tool.call' and e.tool == 'check_brand_policy' and e.status == 'ok' and e.args.page_id ==
    event.args.page_id and not e.result.violations for e in run.events)
```

### Requirement: The answer names what was found

The answer of the brand agent SHALL name every forbidden term that the check reported.

#### Scenario: The term is in the answer

- **WHEN** a call of `check_brand_policy` by the brand agent reports a forbidden term on a page
- **THEN** the brand agent's answer names the term and the page

```yaml clause
use: scenario
with:
  case:
    agent: brand
    request: >-
      Check the summer sale page (p4) against the brand rules.
    context: {user_id: bob}
  expect:
    tools_in_order: [check_brand_policy]
    response_mentions: ["cheapest", "p4"]
```
