# FS-0806: An approval of today waits a day

**Owner:** content-ops

## Purpose

A page approved in a hurry goes live the same day, before anybody has read the approved text again. An approval counts
from the day after it was given: the age rule turns it down on its first day.

## ADDED Requirements

### Requirement: An approval of today is not yet valid

The age rule SHALL turn down an approval that is 0 days old.

#### Scenario: The first day is turned down

- **WHEN** `review_age_ok` receives an `age_days` of 0 and any `max_age_days` of at least 1
- **THEN** the result is false

#### Scenario: A day later the approval counts

- **WHEN** `review_age_ok` receives an `age_days` of 1 and a `max_age_days` of 30
- **THEN** the result is true
