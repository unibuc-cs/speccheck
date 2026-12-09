## Why

The audit of a section lists the images that have no alt text, and today the optimizer fixes them one request at a
time.

## What Changes

- With this change it fixes all of them in the request that audits the section, for sections with up to 10 such
  images.
- In the code: It adds no tool and no agent, and it changes no agent definition, no setting and no service;
  `runtime.max_tool_calls` stays 12.

## Capabilities

### New Capabilities
- `fs-0410-alt-text-batch`: The optimizer fixes up to ten images of an audit in one request

### Modified Capabilities

None.
