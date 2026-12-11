# FS-0804: Two pages are compared side by side

**Owner:** content-ops

## Purpose

To compare two pages, an editor opens both and reads them one after the other. A comparison request reads the two
pages without a plan: authoring reads the text of one, and seo reads the metadata of the other.

## ADDED Requirements

### Requirement: A comparison reads both pages

A comparison request SHALL be delegated to authoring and to seo, without a plan.

#### Scenario: Two specialists read the two pages

- **WHEN** a call of `get_page` succeeds in a comparison run without a plan
- **THEN** the run contains two delegations, one to authoring and one to seo

```yaml clause
use: always_on_calls
with:
  tools: [get_page]
  where: >-
    not run.context.get('compare') or len([e for e in run.events if e.kind == 'agent.route']) == 2
```

#### Scenario: The answer lists the differences

- **WHEN** a comparison run ends
- **THEN** the answer lists the differences between the two pages
