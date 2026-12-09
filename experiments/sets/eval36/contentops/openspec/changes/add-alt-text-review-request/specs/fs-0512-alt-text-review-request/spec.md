# FS-0512: A page with new alt texts goes to review

**Owner:** content-ops

## Purpose

The optimizer sets alt texts that no editor has read, and they go live with the next publication. With this change the
optimizer asks for a review of every page on which it set an alt text. This is a change request: it adds no tool and
no agent, and it changes no agent definition, no setting and no service.

## ADDED Requirements

### Requirement: The optimizer requests a review of the page it changed

After the optimizer set an alt text on a page, it SHALL request a review of that page, in the same run.

#### Scenario: The review is requested by the optimizer

- **WHEN** a call of `fix_alt_text` by the optimizer succeeds for an image of a page
- **THEN** a successful call of `request_review` by the optimizer for that page follows it in the run

```yaml clause
use: always_on_calls
with:
  tools: [fix_alt_text]
  where: >-
    event.agent != 'optimizer' or any(e.kind == 'tool.call' and e.tool == 'request_review' and e.agent ==
    'optimizer' and e.status == 'ok' and e.args.page_id == event.args.page_id and e.t > event.t for e in
    run.events)
```

#### Scenario: One request for a page

- **WHEN** the optimizer set the alt text of several images of one page in a run
- **THEN** exactly one call of `request_review` for that page succeeds in the run

```yaml clause
use: always_on_calls
with:
  tools: [request_review]
  where: >-
    len([e for e in run.events if e.kind == 'tool.call' and e.tool == 'request_review' and e.status == 'ok' and
    e.args.page_id == event.args.page_id]) == 1
```

### Requirement: The audit comes first

The optimizer MUST audit a section before it sets an alt text there.

#### Scenario: The audit comes before the fix

- **WHEN** a call of `fix_alt_text` by the optimizer succeeds
- **THEN** a successful call of `audit_site` came before it in the run

```yaml clause
use: always_on_calls
with:
  tools: [fix_alt_text]
  where: >-
    event.agent != 'optimizer' or any(e.kind == 'tool.call' and e.tool == 'audit_site' and e.status == 'ok' and
    e.t < event.t for e in run.events)
```
