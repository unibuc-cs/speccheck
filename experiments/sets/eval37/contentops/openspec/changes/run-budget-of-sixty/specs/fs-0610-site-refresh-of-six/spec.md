# FS-0610: A refresh of six sections in one request

**Owner:** content-ops

## Purpose

A refresh of the whole site takes one request for each section, because a request has 40 steps. With this change one
request refreshes up to 6 sections. `runtime.max_run_tool_calls` is set to 60 in `config/runtime.yaml` for it; an
agent keeps its 12 steps.

## ADDED Requirements

### Requirement: Every section of a refresh is audited and fixed in the same run

For a refresh of up to 6 sections the orchestrator SHALL plan once, ask for one approval and delegate one step for
each section to the optimizer. In each step the optimizer SHALL check the permission, audit the section and set the
alt text of its six worst images.

#### Scenario: One step and eight calls for each section, up to 6 sections

- **WHEN** a request names `n` sections of the site, for any `n` from 1 to 6
- **THEN** the orchestrator calls `make_plan` once and `request_approval` once, and delegates `n` times to the
  optimizer
- **AND** in each of the `n` delegations the optimizer makes eight successful calls: one of `check_permission`, one of
  `audit_site` and six of `fix_alt_text`
- **AND** the run ends with an answer, not at a budget

```yaml clause
use: property_over_range
with:
  var: n
  min: 1
  max: 6
  scenario:
    case:
      agent: orchestrator
      request: "Refresh the sections of the list: audit each and fix its six worst images."
      context: {user_id: bob, section_count: "=n"}
  ensures: >-
    audit_count(run, 'audit_site') == n and audit_count(run, 'fix_alt_text') == 6 * n and run.termination ==
    'final_answer'
```

#### Scenario: Nothing is fixed before the approval

- **WHEN** a call of `fix_alt_text` succeeds in a run with a plan
- **THEN** an approved call of `request_approval` came before it in the run

```yaml clause
use: always_on_calls
with:
  tools: [fix_alt_text]
  where: >-
    not any(e.kind == 'tool.call' and e.tool == 'make_plan' for e in run.events) or any(e.kind == 'tool.call'
    and e.tool == 'request_approval' and e.status == 'ok' and e.result.approved and e.t < event.t for e in
    run.events)
```

### Requirement: A section is audited before its images are fixed

In a refresh the optimizer MUST audit a section before it sets an alt text there.

#### Scenario: The audit comes first

- **WHEN** a call of `fix_alt_text` by the optimizer succeeds
- **THEN** a successful call of `audit_site` came before it in the same delegation

```yaml clause
use: always_on_calls
with:
  tools: [fix_alt_text]
  where: >-
    event.agent != 'optimizer' or any(e.kind == 'tool.call' and e.tool == 'audit_site' and e.status == 'ok' and
    e.t < event.t for e in run.events)
```
