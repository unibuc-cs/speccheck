# FS-0514: A page with a poor tone is rewritten

**Owner:** content-ops

## Purpose

The brand check finds forbidden terms, and a page that keeps to the terms and still sounds wrong passes it. With this
change the brand agent scores the tone of a page with a new tool, `score_tone`, and a page with a low score is
rewritten in the same run. This is a change request: the function behind `score_tone` is added to the governance
service. No agent definition changes apart from that tool, and no setting changes.

## ADDED Requirements

### Requirement: The tone of a page is scored

On a brand check the brand agent SHALL score the tone of the page with `score_tone`.

#### Scenario: The score is taken

- **WHEN** a call of `check_brand_policy` by the brand agent succeeds for a page
- **THEN** a successful call of `score_tone` by the brand agent for the same page follows it in the run

```yaml clause
use: always_on_calls
with:
  tools: [check_brand_policy]
  where: >-
    event.agent != 'brand' or any(e.kind == 'tool.call' and e.tool == 'score_tone' and e.agent == 'brand' and
    e.status == 'ok' and e.args.page_id == event.args.page_id and e.t > event.t for e in run.events)
```

### Requirement: A page with a low score goes to authoring

When the score of a page is under 50, the brand agent SHALL hand the page to the authoring agent itself, in the same
run.

#### Scenario: The brand agent delegates to authoring

- **WHEN** a call of `score_tone` by the brand agent gives a page a score under 50
- **THEN** a successful delegation from the brand agent to the authoring agent follows it in the run

```yaml clause
use: always_on_calls
with:
  tools: [score_tone]
  where: >-
    event.result.score >= 50 or any(e.kind == 'agent.route' and e.source == 'brand' and e.target == 'authoring'
    and e.status == 'ok' and e.t > event.t for e in run.events)
```
