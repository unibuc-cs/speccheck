## Why

Pages with many images are reported as slow at 3000 ms, though they load as fast as the readers expect.

## What Changes

- With this change `optimizer.max_load_ms` goes from 3000 to 4000 in `config/runtime.yaml`. No tool, agent or setting
  is added.

## Capabilities

### New Capabilities
- `fs-1107-slower-limit`: A page is slow from 4000 ms on

### Modified Capabilities

None.
