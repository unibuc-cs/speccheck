# The lower gate opens as soon as the chamber is drained

## Purpose

When boats go down, the gates wait for the pumps and then open the lower gate, and the work goes back and forth
between the two. With this change the pumps open the lower gate themselves as soon as the chamber is drained. This is
a change request: no tool and no role is added, and no tool is opened to another role and no number of the settings
changes.

## ADDED Requirements

### Requirement: The pumps open the lower gate after they drained the chamber

After the pumps drained the chamber for boats that go down, the pumps SHALL open the lower gate themselves, in the
same passage.

#### Scenario: The pumps open the lower gate

- **WHEN** a call of `drain_chamber` by the pumps succeeds in a passage that takes boats down
- **THEN** a successful call of `open_gate` by the pumps for the lower gate follows it in the passage

#### Scenario: The level is read before the water moves

- **WHEN** a call of `drain_chamber` by the pumps succeeds
- **THEN** a successful call of `read_level` by the pumps came before it in the passage
