# FS-0513: A translation job carries its word count

**Owner:** content-ops

## Purpose

The vendor bills by the word, and the size of a job is known only when the bill comes. With this change the
translation agent counts the words of a page with a new tool, `count_words`, and notes the count and the locale on the
page. This is a change request: the function behind `count_words` is added to the translation service. No agent
definition changes apart from that tool, and no setting changes.

## ADDED Requirements

### Requirement: The words are counted before a job is created

Before the translation agent creates a job for a page, it SHALL count the words of the page with `count_words`.

#### Scenario: The count comes before the job

- **WHEN** a call of `create_translation_job` by the translation agent succeeds
- **THEN** a successful call of `count_words` by the translation agent for the same page came before it in the run

```yaml clause
use: always_on_calls
with:
  tools: [create_translation_job]
  where: >-
    event.agent != 'translation' or any(e.kind == 'tool.call' and e.tool == 'count_words' and e.agent ==
    'translation' and e.status == 'ok' and e.args.page_id == event.args.page_id and e.t < event.t for e in
    run.events)
```

### Requirement: The count is noted on the page

After the job is created, the translation agent SHALL note the word count and the locale in the metadata of the page.

#### Scenario: The translation agent sets the metadata

- **WHEN** a call of `create_translation_job` by the translation agent succeeds for a page
- **THEN** a successful call of `set_page_metadata` by the translation agent for the same page follows it in the run

```yaml clause
use: always_on_calls
with:
  tools: [create_translation_job]
  where: >-
    event.agent != 'translation' or any(e.kind == 'tool.call' and e.tool == 'set_page_metadata' and e.agent ==
    'translation' and e.status == 'ok' and e.args.page_id == event.args.page_id and e.t > event.t for e in
    run.events)
```
