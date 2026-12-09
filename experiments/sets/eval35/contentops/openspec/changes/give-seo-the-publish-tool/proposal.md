## Why

A page whose review is approved often waits only for its SEO metadata, and going live then takes a second request, to
the publishing agent.

## What Changes

- With this change the seo agent takes such a page live itself, in the run in which it set the metadata.
- In the code: The definition of the `seo` agent gets the tool `publish_page`, and its skill gains the permission
  check of publishing. No tool is new, and no setting and no service changes.

## Capabilities

### New Capabilities
- `fs-0421-seo-publishes`: The seo agent gets the tool to take a page live

### Modified Capabilities

None.
