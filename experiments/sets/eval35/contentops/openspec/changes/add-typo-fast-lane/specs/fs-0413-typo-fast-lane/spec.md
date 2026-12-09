# FS-0413: A typo correction keeps the review of a page

**Owner:** content-ops

## Purpose

A corrected typo sends an approved page back to review today, and the page waits for a reviewer although nothing of
substance changed. With this change an edit that the request calls a typo correction keeps the page's approved review.
This is a change request: it adds no tool and no agent, and it changes no agent definition, no setting and no service.

## ADDED Requirements

### Requirement: An approved review survives a typo correction

When the authoring agent corrects a typo in a page whose review is approved, the review SHALL stay approved. The
correction is saved as a new version like every edit.

#### Scenario: The review is still approved after the edit

- **WHEN** a call of `update_page_content` by the authoring agent succeeds for a page whose review is approved, in a
  request that asks for a typo correction
- **THEN** the page's review is still approved right after the call

```yaml clause
use: always_on_calls
with:
  tools: [update_page_content]
  where: >-
    not run.context.get('typo') or not (run.initial_state.pages.get(event.args.page_id) or {}).get('review',
    {}).get('status') == 'approved' or event.result.review_status == 'approved'
```

#### Scenario: The correction is a new version

- **WHEN** a call of `update_page_content` succeeds for a page
- **THEN** the page has one more version than before the call

```yaml clause
use: always_on_calls
with:
  tools: [update_page_content]
  where: >-
    event.result.version == len(run.initial_state.pages[event.args.page_id]['versions']) + 1
```

### Requirement: The answer names the new version

After a typo correction the authoring agent SHALL name the page and its new version in its answer.

#### Scenario: The version is in the answer

- **WHEN** the authoring agent ends its turn after a typo correction
- **THEN** its answer names the page and the number of the new version

```yaml clause
use: scenario
with:
  case:
    agent: authoring
    request: >-
      Fix the typo in the pricing page (p2): 'recieve' should be 'receive'.
    context: {user_id: alice, typo: true}
  expect:
    tools_in_order: [get_page, update_page_content]
    response_mentions: ["p2", "version 4"]
```
