## Why

The logo and the two brand photos are used on most pages, and an author scrolls past hundreds of assets to find them.

## What Changes

- With this change an asset can be pinned, and a pinned asset is listed first in every search of its folder.

## Capabilities

### New Capabilities
- `fs-0502-asset-pinning`: A pinned asset comes first in a search

### Modified Capabilities

None.

## Impact

- `traceeval/sut/tools/asset_tools.py`: `pin_asset`.
- `traceeval/sut/services/repository.py`: the order of the results of a search.
- `traceeval/sut/fixtures/base.json`: no asset is pinned at the start.
