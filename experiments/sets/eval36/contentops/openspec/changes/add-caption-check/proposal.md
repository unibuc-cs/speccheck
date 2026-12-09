## Why

A page with a video that has no captions goes live, and the gap is found by a reader's complaint.

## What Changes

- With this change a twelfth agent, `accessibility`, checks the videos of a page for captions. It has two tools:
  `get_page` and a new one, `check_captions`. The orchestrator delegates to it as to any specialist.
- In the code: The agent's definition and its skill are new, and the function behind `check_captions` is added to the
  repository service. No other agent definition and no setting changes.

## Capabilities

### New Capabilities
- `fs-0504-caption-check`: The videos of a page are checked for captions

### Modified Capabilities

None.
