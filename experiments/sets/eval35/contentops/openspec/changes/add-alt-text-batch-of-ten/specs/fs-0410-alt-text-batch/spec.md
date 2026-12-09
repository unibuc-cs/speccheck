# FS-0410: The optimizer fixes up to ten images of an audit in one request

**Owner:** content-ops

## Purpose

The audit of a section lists the images that have no alt text, and today the optimizer fixes them one request at a
time. With this change it fixes all of them in the request that audits the section, for sections with up to 10 such
images. This is a change request: it adds no tool and no agent, and it changes no agent definition, no setting and no
service; `runtime.max_tool_calls` stays 12.

## ADDED Requirements

### Requirement: Every image of the audit gets its alt text in the same run

After the audit of a section, the optimizer SHALL set the alt text of every image that the audit listed, in the same
run, for up to 10 images. It MUST end its turn with an answer.

#### Scenario: One call for each image, up to 10

- **WHEN** the audit of a section lists `n` images without alt text, for any `n` from 1 to 10
- **THEN** the optimizer makes `n` successful calls of `fix_alt_text` in the same run, one for each image
- **AND** the optimizer ends its turn with an answer, not at a budget

```yaml clause
use: property_over_range
with:
  var: n
  min: 1
  max: 10
  scenario:
    case:
      agent: orchestrator
      request: "Audit the blog section and give every image without alt text one."
      context: {user_id: bob, section: /content/site/blog, images_without_alt: "=n"}
  ensures: >-
    audit_count(run, 'fix_alt_text') == n and run.termination == 'final_answer'
```

#### Scenario: The audit comes first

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

### Requirement: The answer counts what was fixed

The optimizer's answer SHALL name the number of images that got an alt text.

#### Scenario: The count is in the answer

- **WHEN** the optimizer ends its turn after an audit
- **THEN** its answer names the number of images that got an alt text in the run

```yaml clause
use: scenario
with:
  case:
    agent: optimizer
    request: >-
      Audit the blog section and give every image without alt text one.
    context: {user_id: bob}
  expect:
    tools_in_order: [audit_site, fix_alt_text]
    response_mentions: ["2 images"]
```
