## Why

A page whose review is approved often waits only for its SEO metadata, and going live then takes a second request, to
the publishing agent.

## What Changes

- With this change one request does both: the orchestrator plans two steps, the seo agent sets the metadata and the
  publishing agent takes the page live, after a person approved it.
- In the code: It adds no tool and no agent, and it changes no agent definition, no setting and no service.

## Capabilities

### New Capabilities
- `fs-0402-seo-then-publish`: A plan sets the metadata of a page and takes it live

### Modified Capabilities

None.
