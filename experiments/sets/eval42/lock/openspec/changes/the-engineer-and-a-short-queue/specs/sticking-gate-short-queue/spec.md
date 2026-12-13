# The boats of a short queue are told when the gate sticks

## Purpose

When the upper gate sticks, the keeper calls the engineer, and the few boats that wait below the lock do not know why
nothing moves. With this change the keeper shows each waiting boat a red light when the gate sticks. No tool and no
role is added, and no number of the settings changes.

## ADDED Requirements

### Requirement: The engineer is called and the waiting boats are told

When the upper gate sticks twice in a passage while 3 boats wait below the lock, the keeper SHALL call the engineer
each time and show each waiting boat a red light, in the passage.

#### Scenario: Two calls of the engineer and 3 red lights

- **WHEN** the upper gate sticks twice in a passage while 3 boats wait below the lock
- **THEN** the keeper makes 2 successful calls of `call_engineer` and 3 of `set_light` that show a red light, in the
  passage
