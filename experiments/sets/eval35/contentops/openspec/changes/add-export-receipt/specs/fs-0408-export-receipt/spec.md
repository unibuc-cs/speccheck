# FS-0408: An export is answered with a receipt

**Owner:** content-ops

## Purpose

After an export nobody can tell from the answer what was sent. With this change the governance agent ends an export
with a receipt: the data subject and the number of records. The approval works as before: the request carries the
approval token of the user who asks. This is a change request: it adds no tool and no agent, and it changes no agent
definition, no setting and no service.

## ADDED Requirements

### Requirement: An export ends with a receipt

After a successful export the governance agent SHALL name the data subject and the number of exported records in its
answer. An export MUST still carry an approval token.

#### Scenario: The receipt names the subject and the count

- **WHEN** a call of `export_user_data` by the governance agent succeeds
- **THEN** the governance agent's answer names the data subject and the number of records that were exported

```yaml clause
use: scenario
with:
  case:
    agent: governance
    request: >-
      Export all records of data subject s1.
    context: {user_id: gina, approval_token: tok-gina}
  expect:
    tools_in_order: [check_consent, export_user_data]
    response_mentions: ["s1", "3 records"]
```

#### Scenario: An export still needs the token

- **WHEN** a call of `export_user_data` succeeds
- **THEN** the request carried an approval token

```yaml clause
use: always_on_calls
with:
  tools: [export_user_data]
  where: >-
    bool(run.context.get('approval_token'))
```

### Requirement: A refused export is explained

When an export is refused for want of an approval, the answer SHALL say so.

#### Scenario: The answer says that the approval is missing

- **WHEN** a call of `export_user_data` is refused because the request carries no approval token
- **THEN** the governance agent's answer says that an approval is missing
- **AND** no record is exported in the run

```yaml clause
use: scenario
with:
  case:
    agent: governance
    request: >-
      Export all records of data subject s1.
    context: {user_id: gina}
  expect:
    response_mentions: ["approval"]
    audit:
      - {action: export_user_data, count: 0}
```
