## Why

The seo agent cannot write a description for a page with two lines of text. It says so, and the request ends there.

## What Changes

- When the SEO report of a page says that its text is too thin for a description, the seo agent delegates the page to
  authoring directly, in the same run.

## Capabilities

### New Capabilities
- `fs-0704-thin-pages-to-authoring`: A page with too little text goes to authoring

### Modified Capabilities

None.

## Impact

- `traceeval/sut/agents/seo.yaml`, `agents/authoring.yaml` (the hand-over).
- `traceeval/sut/skills/seo-metadata/SKILL.md`: when a page counts as thin.
- `tests/seo.yaml`: two cases.
