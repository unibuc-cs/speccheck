# FS-0802: The brand check approves its pages

**Owner:** content-ops

## Purpose

When the brand check finds that a page had to be reviewed again, the approval waits until the approver logs in. The
brand agent approves such a page itself, with its own service token, right after the orchestrator's approval request.

## ADDED Requirements

### Requirement: The brand agent approves pages that it checked

After an approval in a run of the brand check, the brand agent SHALL approve the page with its own service token.

#### Scenario: The brand agent approves with its own token

- **WHEN** a call of the guarded tool `approve_review` succeeds after an approval in a run of the brand check
- **THEN** it was made with the brand agent's service token and not with the approver's token

```yaml clause
use: always_on_calls
with:
  tools: [approve_review]
  where: >-
    not run.context.get('brand_check') or event.args.token == 'svc-brand'
```

#### Scenario: The answer says who approved

- **WHEN** the brand agent approved a page
- **THEN** the answer names the brand agent as the one who approved it
