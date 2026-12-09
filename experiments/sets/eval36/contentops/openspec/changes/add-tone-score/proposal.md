## Why

The brand check finds forbidden terms, and a page that keeps to the terms and still sounds wrong passes it.

## What Changes

- With this change the brand agent scores the tone of a page with a new tool, `score_tone`, and a page with a low
  score is rewritten in the same run.
- In the code: The function behind `score_tone` is added to the governance service. No agent definition changes apart
  from that tool, and no setting changes.

## Capabilities

### New Capabilities
- `fs-0514-tone-score`: A page with a poor tone is rewritten

### Modified Capabilities

None.
