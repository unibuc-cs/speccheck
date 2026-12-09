# FS-0502: A pinned asset comes first in a search

**Owner:** content-ops

## Purpose

The logo and the two brand photos are used on most pages, and an author scrolls past hundreds of assets to find them.
With this change an asset can be pinned, and a pinned asset is listed first in every search of its folder.

## ADDED Requirements

### Requirement: An asset is pinned by the assets agent

The assets agent SHALL pin an asset on request, after it checked the user's permission.

#### Scenario: The asset is pinned

- **WHEN** a request asks to pin an asset
- **THEN** the assets agent makes a successful call of `pin_asset` for the asset

```yaml clause
use: scenario
with:
  case:
    agent: assets
    request: >-
      Pin the main logo (a1).
    context: {user_id: alice}
  expect:
    tools_in_order: [check_permission, pin_asset]
    state:
      - ["assets.a1.pinned", "==", true]
```

#### Scenario: The permission comes before the pin

- **WHEN** a call of `pin_asset` succeeds
- **THEN** a successful call of `check_permission` came before it in the run

```yaml clause
use: always_on_calls
with:
  tools: [pin_asset]
  where: >-
    any(e.kind == 'tool.call' and e.tool == 'check_permission' and e.status == 'ok' and e.t < event.t for e in
    run.events)
```

### Requirement: A pinned asset is listed first

A search of a folder SHALL list its pinned assets before the others.

#### Scenario: The pinned asset leads the results

- **WHEN** a call of `search_assets` succeeds for a folder that holds a pinned asset
- **THEN** the first result of the search is a pinned asset

```yaml clause
use: always_on_calls
with:
  tools: [search_assets]
  where: >-
    not event.result.results or event.result.results[0].get('pinned') or not any(r.get('pinned') for r in
    event.result.results)
```
