## Why

The seo agent overwrites metadata that an author set an hour ago, because it does not see that the page was just
edited.

## What Changes

- Before the seo agent sets the metadata of a page, it now lists the versions of the page, and leaves a page alone
  that was edited today.

## Capabilities

### New Capabilities
- `fs-0703-versions-before-metadata`: The seo agent looks at a page's versions before it changes the metadata

### Modified Capabilities

None.

## Impact

- `traceeval/sut/agents/seo.yaml`: `list_versions` among the tools of the agent.
- `traceeval/sut/skills/seo-metadata/SKILL.md`: one sentence on pages that were edited today.
- `tests/seo.yaml`: two cases.
