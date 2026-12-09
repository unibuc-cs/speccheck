## Why

A request with a long list of locales fills the queue of the translation vendor with jobs for one page, and the other
pages wait.

## What Changes

- With this change a page has at most six translation jobs open at a time. A new setting, `translation.max_open_jobs`
  (1 to 20, set to 6), gives the number, and `create_translation_job` is refused for a page that has that many jobs
  open.
- In the code: The check is added to the translation service. No tool and no agent is added, and no agent definition
  changes.

## Capabilities

### New Capabilities
- `fs-0505-translation-queue-limit`: A page has at most six translation jobs open

### Modified Capabilities

None.
