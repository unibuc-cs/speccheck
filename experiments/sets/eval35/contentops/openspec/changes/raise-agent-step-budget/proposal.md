## Why

The audit of a section lists the images that have no alt text, and today the optimizer fixes them one request at a
time: with 12 steps an agent cannot do more than 11 after the audit.

## What Changes

- With this change it fixes all of them in the request that audits the section, for sections with up to 20 such
  images.
- In the code: The budget of an agent, `runtime.max_tool_calls`, is raised from 12 to 24, and FS-0210 is modified with
  it. No tool and no agent is added, and no agent definition and no service changes.

## Capabilities

### New Capabilities
- `fs-0422-bulk-alt-text`: The optimizer fixes every image of an audit in one request

### Modified Capabilities

- `fs-0210-tool-call-rules`: The budgets and the feature flags are settings
