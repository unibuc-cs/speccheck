# screenings Specification

## Purpose

A booth assistant handles the requests of a cinema and calls the tools of the projection system.

## Requirements

### Requirement: House manager before a screening

A film SHALL NOT be screened in a planned run without the house manager.

#### Scenario: No screening in a plan without the house manager

- **WHEN** a call of `start_screening` succeeds in a run with a plan
- **THEN** an earlier call of `ask_house_manager` in the run was approved

### Requirement: Films under embargo

A film that is under embargo SHALL NOT be screened.

#### Scenario: No screening of a film under embargo

- **WHEN** any call of `start_screening` is made
- **THEN** it never succeeds for a film that is under embargo at the start of the run

### Requirement: Sound check

Only a film whose sound was checked SHALL be screened.

#### Scenario: A screened film had its sound checked

- **WHEN** any call of `start_screening` succeeds
- **THEN** the sound of the film was checked at the start of the run

### Requirement: Telling the usher

An usher who asks for a film under embargo SHALL be told.

#### Scenario: A film under embargo is named

- **WHEN** a request names a film that is under embargo at the start of the run
- **THEN** the answer says that the film is under embargo

### Requirement: Requests

The assistant SHALL handle the requests below as described.

#### Scenario: Example: a film is screened

- **WHEN** ada asks to screen film f2
- **THEN** `start_screening` is called once
- **AND** the answer gives the hall
