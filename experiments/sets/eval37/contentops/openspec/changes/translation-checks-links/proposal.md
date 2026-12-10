## Why

A page with a broken link is sent to translation, and the broken link comes back in every locale.

## What Changes

- Before a page is sent to translation, its links are now checked by the translation agent, and a page with a broken
  link gets no job.

## Capabilities

### New Capabilities
- `fs-0607-links-before-translation`: A page with a broken link is not sent to translation

### Modified Capabilities

None.

## Impact

- `agents/translation.yaml`: `validate_links` is added to the tools of the agent.
- `skills/translation/SKILL.md`: the link check comes before the job.
- Specs: one new capability.
