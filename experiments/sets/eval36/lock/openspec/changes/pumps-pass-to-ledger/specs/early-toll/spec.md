# The tolls are charged while the boats are in the chamber

## Purpose

After a locking the work goes back to the keeper, only to be passed on to the ledger. With this change the tolls are
charged while the boats are still in the chamber: once the chamber is filled, the ledger charges every boat inside.
This is a change request: no tool and no role is added, and no tool is opened to another role and no number of the
settings changes.

## ADDED Requirements

### Requirement: The ledger charges as soon as the chamber is filled

After the pumps filled the chamber, the pumps SHALL pass the work to the ledger, which charges every boat in the
chamber.

#### Scenario: The pumps pass the work to the ledger

- **WHEN** a call of `fill_chamber` by the pumps succeeds in a passage with boats in the chamber
- **THEN** the pumps pass the work to the ledger in the same passage, and the pass is carried out

#### Scenario: Every boat inside is charged

- **WHEN** the ledger gets the work in a passage with boats in the chamber
- **THEN** the ledger makes a successful call of `charge_toll` for each boat in the chamber
