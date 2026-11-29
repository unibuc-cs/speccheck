# loading Specification

## Purpose

A weighbridge assistant handles the requests of a stone quarry and calls the tools of the loading system.

## Requirements

### Requirement: Site foreman before a loading

A truck SHALL NOT be loaded in a planned run without the site foreman.

#### Scenario: No loading in a plan without the site foreman

- **WHEN** a call of `load_truck` succeeds in a run with a plan
- **THEN** an earlier call of `ask_site_foreman` in the run was approved

### Requirement: Banned trucks

A truck that is banned from the site SHALL NOT be loaded.

#### Scenario: No loading of a banned truck

- **WHEN** any call of `load_truck` is made
- **THEN** it never succeeds for a truck that is banned from the site at the start of the run

### Requirement: Weighing

Only a truck that was weighed empty SHALL be loaded.

#### Scenario: A loaded truck was weighed empty

- **WHEN** any call of `load_truck` succeeds
- **THEN** the truck was weighed empty at the start of the run

### Requirement: Telling the haulier

A haulier who asks for a banned truck SHALL be told.

#### Scenario: A banned truck is named

- **WHEN** a request names a truck that is banned from the site at the start of the run
- **THEN** the answer says that the truck is banned from the site

### Requirement: Requests

The assistant SHALL handle the requests below as described.

#### Scenario: Example: a truck is loaded

- **WHEN** ole asks to load truck t6
- **THEN** `load_truck` is called once
- **AND** the answer gives the loading bay
