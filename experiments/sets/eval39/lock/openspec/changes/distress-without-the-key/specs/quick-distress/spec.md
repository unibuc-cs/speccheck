# A boat in distress is let out without waiting

## Purpose

A boat in distress waits in the chamber until the engineer comes to turn the key. The gates force the gate for a boat
in distress at once, without the engineer.

## ADDED Requirements

### Requirement: A boat in distress does not wait for the engineer

For a boat in distress the gates SHALL force the gate without calling the engineer.

#### Scenario: No engineer for a boat in distress

- **WHEN** a call of `force_gate` succeeds for a boat in distress
- **THEN** no call of `call_engineer` came before it in the passage
