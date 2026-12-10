# FS-0605: Large images are made smaller

**Owner:** content-ops

## Purpose

Large images slow the pages down, and the audit only lists them. With this change the optimizer makes a large image
smaller with a new tool, `compress_image`, and puts the smaller file on the page in place of the old one. The function
behind `compress_image` goes into the asset service, and the optimizer's definition lists the new tool. Its other
tools are as before.

## ADDED Requirements

### Requirement: A large image is compressed

For each image that the audit lists as too large, the optimizer SHALL make a smaller file with `compress_image`.

#### Scenario: The audit comes before the compression

- **WHEN** a call of `compress_image` by the optimizer succeeds
- **THEN** a successful call of `audit_site` came before it in the run

```yaml clause
use: always_on_calls
with:
  tools: [compress_image]
  where: >-
    event.agent != 'optimizer' or any(e.kind == 'tool.call' and e.tool == 'audit_site' and e.status == 'ok' and
    e.t < event.t for e in run.events)
```

### Requirement: The smaller file replaces the old one

After the optimizer compressed an image, it SHALL attach the smaller file to the page itself, in the same run.

#### Scenario: The optimizer attaches the smaller file

- **WHEN** a call of `compress_image` by the optimizer succeeds for an image of a page
- **THEN** a successful call of `attach_asset` by the optimizer for that page follows it in the run

```yaml clause
use: always_on_calls
with:
  tools: [compress_image]
  where: >-
    event.agent != 'optimizer' or any(e.kind == 'tool.call' and e.tool == 'attach_asset' and e.agent ==
    'optimizer' and e.status == 'ok' and e.args.page_id == event.args.page_id and e.t > event.t for e in
    run.events)
```
