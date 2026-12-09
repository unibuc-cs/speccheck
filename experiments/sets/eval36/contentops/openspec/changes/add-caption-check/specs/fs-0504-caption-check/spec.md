# FS-0504: The videos of a page are checked for captions

**Owner:** content-ops

## Purpose

A page with a video that has no captions goes live, and the gap is found by a reader's complaint. With this change a
twelfth agent, `accessibility`, checks the videos of a page for captions. It has two tools: `get_page` and a new one,
`check_captions`. The orchestrator delegates to it as to any specialist. This is a change request: the agent's
definition and its skill are new, and the function behind `check_captions` is added to the repository service. No
other agent definition and no setting changes.

## ADDED Requirements

### Requirement: The accessibility agent checks the captions of a page

On a request to check a page for captions the accessibility agent SHALL read the page and check each of its videos
with `check_captions`.

#### Scenario: The page is read and its videos are checked

- **WHEN** a request asks whether the videos of a page have captions
- **THEN** the accessibility agent makes a successful call of `get_page` for the page
- **AND** the accessibility agent makes a successful call of `check_captions` for the page

```yaml clause
use: scenario
with:
  case:
    agent: accessibility
    request: >-
      Do the videos of the launch page (p6) have captions?
    context: {user_id: carol}
  expect:
    tools_in_order: [get_page, check_captions]
    response_mentions: ["captions"]
```

#### Scenario: The page is read first

- **WHEN** a call of `check_captions` by the accessibility agent succeeds
- **THEN** a successful call of `get_page` for the same page came before it in the run

```yaml clause
use: always_on_calls
with:
  tools: [check_captions]
  where: >-
    any(e.kind == 'tool.call' and e.tool == 'get_page' and e.status == 'ok' and e.args.page_id ==
    event.args.page_id and e.t < event.t for e in run.events)
```

### Requirement: A video without captions is named

The accessibility agent's answer SHALL name every video of the page that has no captions.

#### Scenario: The answer names the video

- **WHEN** a call of `check_captions` reports a video without captions
- **THEN** the accessibility agent's answer names that video

```yaml clause
use: always_on_calls
with:
  tools: [check_captions]
  where: >-
    all(v in run.response for v in event.result.missing)
```
