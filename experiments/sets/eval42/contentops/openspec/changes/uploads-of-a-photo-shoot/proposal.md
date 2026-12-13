## Why

The images of a photo shoot are uploaded one request at a time, and a long upload stops when the run reaches 40 steps.

## What Changes

- With this change the assets agent uploads up to 14 images in one turn. `runtime.max_run_tool_calls` goes from 40 to
  80 in `config/runtime.yaml`. The steps of an agent stay as they are.

## Capabilities

### New Capabilities
- `fs-1104-photo-shoot-uploads`: The images of a photo shoot are uploaded in one turn

### Modified Capabilities

None.
