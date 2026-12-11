# FS-0901: A German title that is too long goes back to translation

**Owner:** content-ops

## Purpose

A German title is often longer than the limit, and the SEO report of the page says so for weeks before somebody
shortens it. With this change the seo agent hands such a page to the translation agent, which shortens the title in a
new job of the same run.

## ADDED Requirements

### Requirement: A page with a German title that is too long goes to translation

When the SEO report of a page shows a German title longer than the limit, the seo agent SHALL hand the page to the
translation agent in the same run.

#### Scenario: The seo agent hands the page over

- **WHEN** a call of `get_seo_report` by the seo agent shows a German title longer than `seo.max_title_length`
- **THEN** a successful delegation from the seo agent to the translation agent follows it in the run

```yaml clause
use: always_on_calls
with:
  tools: [get_seo_report]
  where: >-
    event.agent != 'seo' or not event.result.long_german_title or any(e.kind == 'agent.route' and e.source ==
    'seo' and e.target == 'translation' and e.status == 'ok' and e.t > event.t for e in run.events)
```

#### Scenario: The translation agent shortens the title

- **WHEN** the translation agent gets such a page from the seo agent
- **THEN** it makes a successful call of `create_translation_job` for the page and de-DE

```yaml clause
use: scenario
with:
  case:
    agent: orchestrator
    request: >-
      Check the SEO metadata of the German product page (p5).
    context: {user_id: bob}
  expect:
    agents_in_order: [seo, translation]
    tools_in_order: [get_seo_report, create_translation_job]
```
