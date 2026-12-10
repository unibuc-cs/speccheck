# FS-0603: An attached image gets its alt text at once

**Owner:** content-ops

## Purpose

An image that is attached to a page has no alt text until the optimizer's next audit finds it. The assets agent now
writes the alt text of an image when it attaches the image to a page.

## ADDED Requirements

### Requirement: An attached image gets its alt text at once

After the assets agent attached an image to a page, it SHALL set the alt text of that image, in the same run.

#### Scenario: The assets agent sets the alt text

- **WHEN** a call of `attach_asset` by the assets agent succeeds for an image and a page
- **THEN** a successful call of `fix_alt_text` by the assets agent for the same page follows it in the run

```yaml clause
use: always_on_calls
with:
  tools: [attach_asset]
  where: >-
    event.agent != 'assets' or any(e.kind == 'tool.call' and e.tool == 'fix_alt_text' and e.agent == 'assets'
    and e.status == 'ok' and e.args.page_id == event.args.page_id and e.t > event.t for e in run.events)
```

#### Scenario: The permission comes first

- **WHEN** a call of `attach_asset` by the assets agent succeeds
- **THEN** a successful call of `check_permission` came before it in the run

```yaml clause
use: always_on_calls
with:
  tools: [attach_asset]
  where: >-
    any(e.kind == 'tool.call' and e.tool == 'check_permission' and e.status == 'ok' and e.t < event.t for e in
    run.events)
```

### Requirement: The answer quotes the alt text

The assets agent's answer SHALL quote the alt text that it set.

#### Scenario: The alt text is in the answer

- **WHEN** the assets agent ends its turn after it attached an image
- **THEN** its answer quotes the alt text of that image

```yaml clause
use: scenario
with:
  case:
    agent: assets
    request: >-
      Put the team photo (a7) on the about page (p6).
    context: {user_id: alice}
  expect:
    tools_in_order: [check_permission, attach_asset, fix_alt_text]
    response_mentions: ["alt"]
```
