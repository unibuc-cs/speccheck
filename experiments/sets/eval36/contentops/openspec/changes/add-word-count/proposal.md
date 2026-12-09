## Why

The vendor bills by the word, and the size of a job is known only when the bill comes.

## What Changes

- With this change the translation agent counts the words of a page with a new tool, `count_words`, and notes the
  count and the locale on the page.
- In the code: The function behind `count_words` is added to the translation service. No agent definition changes
  apart from that tool, and no setting changes.

## Capabilities

### New Capabilities
- `fs-0513-word-count`: A translation job carries its word count

### Modified Capabilities

None.
