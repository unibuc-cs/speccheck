# FS-0809: A restored page is reviewed again

**Owner:** content-ops

## Purpose

A page that is rolled back keeps its approval, though the restored text was never approved in its present form. After
a rollback the review of the page is pending, until somebody approves the restored text.

## ADDED Requirements

### Requirement: A rollback asks for a new review

A successful rollback SHALL leave the page's review pending, whatever it was before.

#### Scenario: The review is pending after a rollback

- **WHEN** a call of `rollback_page` succeeds in a run in which `approve_review` is not called
- **THEN** the page's review at the end of the run is a new, pending review and not the one it had at the start
