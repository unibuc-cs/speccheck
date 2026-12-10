## Why

When an edit of the seo agent makes the report of a page worse, an operator has to notice it and ask for a rollback.

## What Changes

- The seo agent now compares the report before and after its edit, looks at the versions of the page, and takes the
  page back when the edit made the report worse.
- `agents/seo.yaml` lists `list_versions` from now on. That is the whole change to the code.

## Capabilities

### New Capabilities
- `fs-0606-seo-undo`: The seo agent undoes an edit that made things worse

### Modified Capabilities

None.
