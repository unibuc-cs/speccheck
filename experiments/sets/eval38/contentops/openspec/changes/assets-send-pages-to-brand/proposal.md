## Why

An image that breaks the brand rules is found weeks after it was attached to a page.

## What Changes

- After the assets agent attaches an image to a page, it places the image in the text of the page and delegates the
  page to the brand agent directly, which checks it against the policy.

## Capabilities

### New Capabilities
- `fs-0705-brand-check-after-an-image`: A page with a new image is checked against the brand policy

### Modified Capabilities

None.

## Impact

- `traceeval/sut/agents/assets.yaml`, `agents/brand.yaml` (the hand-over).
- `traceeval/sut/skills/asset-management/SKILL.md`: one sentence on the brand check.
- `tests/assets.yaml`: two cases.
