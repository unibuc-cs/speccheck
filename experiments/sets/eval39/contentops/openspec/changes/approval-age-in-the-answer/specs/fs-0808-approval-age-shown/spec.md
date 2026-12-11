# FS-0808: The answer gives the approval's age

**Owner:** content-ops

## Purpose

When a page goes live, the editor does not learn how old its approval was. The answer of a publish or a schedule
states the age of the approval in days.

## ADDED Requirements

### Requirement: The age of the approval is stated

The answer of a successful publish or schedule SHALL state the age of the page's approval in days.

#### Scenario: The age is in the answer

- **WHEN** a call of `publish_page` or `schedule_publish` succeeds in any run
- **THEN** the answer states the approval age of that page in days

#### Scenario: The window is in the answer as well

- **WHEN** the answer states the approval age of a page
- **THEN** it also states `publishing.review_max_age_days`
