## Why

The load times of a list of pages are asked for one page at a time, and the reader has to see which pages are slow.

## What Changes

- With this change the insights agent reads the metrics of up to 12 pages in one turn and calls the slow ones slow. No
  tool, agent or setting is added.

## Capabilities

### New Capabilities
- `fs-1106-twelve-page-metrics`: The metrics of up to twelve pages are read in one turn

### Modified Capabilities

None.
