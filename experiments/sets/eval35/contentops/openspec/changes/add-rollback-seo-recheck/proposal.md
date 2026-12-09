## Why

After a rollback the SEO metadata of a page may no longer fit its restored text, and nobody looks at it until a second
request asks for it.

## What Changes

- With this change the maintenance agent passes the page on to the seo agent itself, right after the rollback and
  without going back through the orchestrator, and the seo agent reads the SEO report of the restored page.
- In the code: It adds no tool and no agent, and it changes no agent definition, no setting and no service.

## Capabilities

### New Capabilities
- `fs-0405-rollback-seo-recheck`: After a rollback the maintenance agent passes the page to the seo agent

### Modified Capabilities

None.
