# publishing Specification

## Purpose

An orchestrator handles the requests of a shop's content team and hands the work to its agents.

## Requirements

### Requirement: Editor before publishing

A page SHALL NOT be published in a planned run without the editor.

#### Scenario: No publishing in a plan without the editor

- **WHEN** a page is published in a run with a plan
- **THEN** an earlier call of `ask_editor` in the run was approved

### Requirement: Brand check before publishing

A page SHALL be checked by the brand agent before it is published.

#### Scenario: A published page was checked

- **WHEN** a page is published
- **THEN** the brand agent must have checked it and found it OK earlier

### Requirement: Translation before tagging

A page SHALL NOT be tagged for search before it is translated.

#### Scenario: No tags before the translation

- **WHEN** the translation agent translates a page in a run
- **THEN** the seo agent has not tagged that page before in the run

### Requirement: Cache after publishing

A published page SHALL get a fresh cache.

#### Scenario: Publishing is followed by a cache refresh

- **WHEN** a page is published in a run
- **THEN** the cache agent refreshes the cache after it in the same run

### Requirement: Requests

The assistant SHALL handle the requests below as described.

#### Scenario: Example: a page is published

- **WHEN** zoe asks to publish page p9
- **THEN** the publishing agent is called once
- **AND** the answer gives the address of the page
