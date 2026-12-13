# FS-1101: The missing alt texts of a section are set in one turn

**Owner:** content-ops

## Purpose

Images without alt text are fixed one request at a time after an audit of the section. With this change the optimizer
sets the alt text of up to 15 images of a section in one turn and names the slow pages in its answer. No tool, agent
or setting is added.

## ADDED Requirements

### Requirement: Every image of a section gets its alt text in one turn

For a request that names a section and up to 15 images without alt text, the optimizer SHALL check the user's
permission once, audit the section once and set the alt text of every image, all in one turn. Its answer SHALL name
every page of the section that loads slower than 3000 ms. It MUST end its turn with an answer.

#### Scenario: One alt text for each image, up to 15 images

- **WHEN** a request names a section and `n` images without alt text, for any `n` from 1 to 15
- **THEN** the optimizer makes one successful call of `check_permission`, one of `audit_site` and `n` of
  `fix_alt_text` in its turn
- **AND** the optimizer's answer names every page of the section that loads slower than 3000 ms
- **AND** the optimizer ends its turn with an answer

```yaml clause
use: property_over_range
with:
  var: n
  min: 1
  max: 15
  scenario:
    case:
      agent: orchestrator
      request: "Set the alt text of every image of the list, and tell me which pages are slow."
      context: {user_id: bob, image_count: "=n"}
  ensures: >-
    audit_count(run, 'fix_alt_text') == n and run.termination == 'final_answer'
```
