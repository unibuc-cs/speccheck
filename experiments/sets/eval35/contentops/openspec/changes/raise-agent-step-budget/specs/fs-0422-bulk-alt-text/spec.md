# FS-0422: The optimizer fixes every image of an audit in one request

**Owner:** content-ops

## Purpose

The audit of a section lists the images that have no alt text, and today the optimizer fixes them one request at a
time: with 12 steps an agent cannot do more than 11 after the audit. With this change it fixes all of them in the
request that audits the section, for sections with up to 20 such images. This is a change request: the budget of an
agent, `runtime.max_tool_calls`, is raised from 12 to 24, and FS-0210 is modified with it. No tool and no agent is
added, and no agent definition and no service changes.

## ADDED Requirements

### Requirement: Every image of the audit gets its alt text in the same run

After the audit of a section, the optimizer SHALL set the alt text of every image that the audit listed, in the same
run, for up to 20 images. It MUST end its turn with an answer.

#### Scenario: One call for each image, up to 20

- **WHEN** the audit of a section lists `n` images without alt text, for any `n` from 1 to 20
- **THEN** the optimizer makes `n` successful calls of `fix_alt_text` in the same run, one for each image
- **AND** the optimizer ends its turn with an answer, not at a budget

```yaml clause
use: property_over_range
with:
  var: n
  min: 1
  max: 20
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
