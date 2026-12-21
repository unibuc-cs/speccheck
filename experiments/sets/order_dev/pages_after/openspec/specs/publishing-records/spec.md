# publishing-records Specification

## Purpose

What the runs of the orchestrator leave behind.

## Requirements

### Requirement: Tagging records

Every tagging SHALL be recorded.

#### Scenario: Every tagging is recorded

- **WHEN** the seo agent tags a page
- **THEN** the run writes one tagging record that names the page
