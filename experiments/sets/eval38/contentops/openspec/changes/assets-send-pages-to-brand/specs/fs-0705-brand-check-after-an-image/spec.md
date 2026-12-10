# FS-0705: A page with a new image is checked against the brand policy

**Owner:** content-ops

## Purpose

An image that breaks the brand rules is found weeks after it was attached to a page. After the assets agent attaches
an image to a page, it places the image in the text of the page and delegates the page to the brand agent directly,
which checks it against the policy.

## ADDED Requirements

### Requirement: The image is placed in the text

After it attached an image to a page, the assets agent SHALL save the text of the page with the image in its place.

#### Scenario: The assets agent saves the text with the image

- **WHEN** a call of `attach_asset` by the assets agent succeeds for a page
- **THEN** a successful call of `update_page_content` by the assets agent for that page follows it in the run

```yaml clause
use: always_on_calls
with:
  tools: [attach_asset]
  where: >-
    event.agent != 'assets' or any(e.kind == 'tool.call' and e.tool == 'update_page_content' and e.agent ==
    'assets' and e.status == 'ok' and e.args.page_id == event.args.page_id and e.t > event.t for e in
    run.events)
```

### Requirement: The page goes to the brand agent

After it attached an image to a page, the assets agent SHALL hand the page to the brand agent itself.

#### Scenario: The assets agent delegates to brand

- **WHEN** a call of `attach_asset` by the assets agent succeeds for a page
- **THEN** a successful delegation from the assets agent to the brand agent follows it in the run

```yaml clause
use: always_on_calls
with:
  tools: [attach_asset]
  where: >-
    event.agent != 'assets' or any(e.kind == 'agent.route' and e.source == 'assets' and e.target == 'brand' and
    e.status == 'ok' and e.t > event.t for e in run.events)
```

#### Scenario: The brand agent checks the page

- **WHEN** the brand agent starts its turn after such a delegation
- **THEN** the brand agent makes a successful call of `check_brand_policy`

```yaml clause
use: scenario
with:
  case:
    agent: assets
    request: >-
      Attach the team photo (a7) to the careers page (p11).
    context: {user_id: alice}
  expect:
    agents_in_order: [assets, brand]
    tools_in_order: [attach_asset, check_brand_policy]
```
