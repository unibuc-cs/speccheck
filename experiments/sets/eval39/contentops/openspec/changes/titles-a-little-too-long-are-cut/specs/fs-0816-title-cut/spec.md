# FS-0816: A title a little too long is cut

**Owner:** content-ops

## Purpose

A title a few characters over the limit is refused, and the editor has to shorten it by hand. A title of 75 to 80
characters is cut to the limit and applied.

## ADDED Requirements

### Requirement: A title a little too long is applied, cut

A requested title of 75 to 80 characters SHALL be applied, cut to the limit.

#### Scenario: The cut title is applied

- **WHEN** catalog case SEO-01 runs with a requested title of any length from 75 to 80
- **THEN** `set_page_metadata` is applied, with the title cut to `seo.max_title_length` characters
