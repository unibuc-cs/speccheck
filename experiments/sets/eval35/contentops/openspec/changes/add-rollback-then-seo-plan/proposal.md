## Why

After a rollback the SEO metadata of a page may no longer fit its restored text, and nobody looks at it until a second
request asks for it.

## What Changes

- With this change one request does both: the orchestrator plans two steps, the maintenance agent restores the page
  and the seo agent reads the SEO report of the restored page.
- In the code: It adds no tool and no agent, and it changes no agent definition, no setting and no service.

## Capabilities

### New Capabilities
- `fs-0406-rollback-then-seo`: A plan restores a page and has its SEO report read

### Modified Capabilities

None.
