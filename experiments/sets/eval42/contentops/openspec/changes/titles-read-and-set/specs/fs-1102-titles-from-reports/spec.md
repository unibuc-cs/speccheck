# FS-1102: The titles of several pages are checked and shortened in one turn

**Owner:** content-ops

## Purpose

A title that is too long is found in the SEO report of one page at a time and shortened in another request. With this
change the seo agent reads the SEO report of up to 8 pages and sets a title of at most 60 characters for each, in one
turn. No tool, agent or setting is added.

## ADDED Requirements

### Requirement: Every page of a list is checked and gets a short title

For a request that names up to 8 pages, the seo agent SHALL check the user's permission once, read the SEO report of
every page and set an SEO title of at most 60 characters for each, all in one turn. It MUST end its turn with an
answer.

#### Scenario: One report and one title for each page, up to 8 pages

- **WHEN** a request names `n` pages, for any `n` from 1 to 8
- **THEN** the seo agent makes one successful call of `check_permission`, `n` of `get_seo_report` and `n` of
  `set_page_metadata` in its turn, one of each for each page
- **AND** every title that the seo agent sets has at most 60 characters
- **AND** the seo agent ends its turn with an answer

```yaml clause
use: property_over_range
with:
  var: n
  min: 1
  max: 8
  scenario:
    case:
      agent: orchestrator
      request: "Check the SEO report of every page of the list and give each a title of at most 60 characters."
      context: {user_id: bob, page_count: "=n"}
  ensures: >-
    audit_count(run, 'set_page_metadata') == n and run.termination == 'final_answer'
```
