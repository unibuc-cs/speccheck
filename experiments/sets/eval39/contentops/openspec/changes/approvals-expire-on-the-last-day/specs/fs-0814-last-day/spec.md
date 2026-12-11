# FS-0814: An approval ends before its last day

**Owner:** content-ops

## Purpose

Editors read the window of an approval differently: some take its last day as still inside, some not. The window is
read the strict way: an approval is turned down on its last day.

## ADDED Requirements

### Requirement: The last day is outside the window

The age rule SHALL turn down an approval whose age equals the window.

#### Scenario: An approval on its last day is turned down

- **WHEN** `review_age_ok` receives an `age_days` equal to its `max_age_days`, for any `max_age_days` of at least 1
- **THEN** the result is false
