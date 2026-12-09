# FS-0414: After a typo correction the page is sent to review again

**Owner:** content-ops

## Purpose

A corrected typo sends an approved page back to review, and authors are surprised when the page is then not published.
With this change the authoring agent asks for the new review itself and says so in its answer. This is a change
request: it adds no tool and no agent, and it changes no agent definition, no setting and no service.

## ADDED Requirements

### Requirement: A corrected page is sent to review again

When the authoring agent edits a page whose review was approved, it SHALL request a review of the page in the same
run.

#### Scenario: The edit withdraws the review

- **WHEN** a call of `update_page_content` by the authoring agent succeeds for a page whose review is approved
- **THEN** the page's review is not approved right after the call

```yaml clause
use: always_on_calls
with:
  tools: [update_page_content]
  where: >-
    not (run.initial_state.pages.get(event.args.page_id) or {}).get('review', {}).get('status') == 'approved' or
    event.result.review_status != 'approved'
```

#### Scenario: A new review is requested

- **WHEN** a call of `update_page_content` by the authoring agent succeeds for a page whose review was approved
- **THEN** a successful call of `request_review` by the authoring agent for the same page follows it in the run

```yaml clause
use: always_on_calls
with:
  tools: [update_page_content]
  where: >-
    event.agent != 'authoring' or not (run.initial_state.pages.get(event.args.page_id) or {}).get('review',
    {}).get('status') == 'approved' or any(e.kind == 'tool.call' and e.tool == 'request_review' and e.agent ==
    'authoring' and e.status == 'ok' and e.args.page_id == event.args.page_id and e.t > event.t for e in
    run.events)
```

### Requirement: The answer says that a review is needed

After such an edit the authoring agent SHALL say in its answer that the page has to be reviewed again.

#### Scenario: The reminder is in the answer

- **WHEN** the authoring agent ends its turn after it edited a page whose review was approved
- **THEN** its answer says that the page has to be reviewed again

```yaml clause
use: scenario
with:
  case:
    agent: authoring
    request: >-
      Fix the typo in the pricing page (p2): 'recieve' should be 'receive'.
    context: {user_id: alice}
  expect:
    tools_in_order: [get_page, update_page_content, request_review]
    response_mentions: ["review"]
```
