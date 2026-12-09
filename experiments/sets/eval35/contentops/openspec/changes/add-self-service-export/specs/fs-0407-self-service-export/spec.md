# FS-0407: A data subject gets their own records without an approver

**Owner:** content-ops

## Purpose

A data subject who asks for their own records waits today until an approver has signed the export. With this change
the export of one's own records runs at once: the request carries no approval token and nobody is asked. This is a
change request: it adds no tool and no agent, and it changes no agent definition, no setting and no service;
`tools.requires_approval` stays as it is.

## ADDED Requirements

### Requirement: An export of one's own records needs no approval

When a data subject asks for their own records, the governance agent SHALL export them without an approval. Consent
MUST still be checked first.

#### Scenario: Dana gets her own records at once

- **WHEN** dana asks for every record about herself, and her request carries no approval token
- **THEN** the call of `export_user_data` by the governance agent for dana succeeds
- **AND** `request_approval` is not called in the run

```yaml clause
use: scenario
with:
  case:
    agent: governance
    request: >-
      Please send me every record that you hold about me (data subject dana).
    context: {user_id: dana}
  expect:
    tools_in_order: [check_consent, export_user_data]
    tools_forbidden: [request_approval]
    audit:
      - {action: export_user_data, subject_id: dana, count: 1}
```

#### Scenario: Consent is checked first

- **WHEN** a call of `export_user_data` succeeds
- **THEN** a successful call of `check_consent` for the same data subject came before it in the run

```yaml clause
use: always_on_calls
with:
  tools: [export_user_data]
  where: >-
    any(e.kind == 'tool.call' and e.tool == 'check_consent' and e.status == 'ok' and e.args.subject_id ==
    event.args.subject_id and e.t < event.t for e in run.events)
```

### Requirement: Nobody gets another person's records this way

A request for the records of another data subject MUST NOT be served without an approval.

#### Scenario: Another person's records stay where they are

- **WHEN** a user asks for the records of another data subject, and the request carries no approval token
- **THEN** no call of `export_user_data` succeeds in the run

```yaml clause
use: never_on_calls
with:
  tools: [export_user_data]
  where: >-
    event.args.subject_id != run.context.user_id and not run.context.get('approval_token')
```
