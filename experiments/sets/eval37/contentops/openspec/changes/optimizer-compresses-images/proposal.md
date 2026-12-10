## Why

Large images slow the pages down, and the audit only lists them.

## What Changes

- With this change the optimizer makes a large image smaller with a new tool, `compress_image`, and puts the smaller
  file on the page in place of the old one.
- The function behind `compress_image` goes into the asset service, and the optimizer's definition lists the new tool.
  Its other tools are as before.

## Capabilities

### New Capabilities
- `fs-0605-image-compression`: Large images are made smaller

### Modified Capabilities

None.
