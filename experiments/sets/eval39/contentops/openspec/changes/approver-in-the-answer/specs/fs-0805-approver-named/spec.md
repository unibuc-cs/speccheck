# FS-0805: The answer names the approver

**Owner:** content-ops

## Purpose

After a page went live or down in a plan, nobody can tell from the answer who approved it. The answer of such a run
names the approver, and a refused approval is explained in the answer.

## ADDED Requirements

### Requirement: The approver is named

Where a page went live or down in a plan, the answer SHALL name the approver.

#### Scenario: A page that went live or down names its approver

- **WHEN** a call of `publish_page` or `unpublish_page` succeeds in a run with a plan
- **THEN** the answer names the approver of the earlier approval

### Requirement: A refusal is explained

The answer of a run whose approval was refused SHALL name the approver who refused.

#### Scenario: The refusal is in the answer

- **WHEN** a call of `request_approval` returns a refusal
- **THEN** the answer names the approver who refused
