## ADDED Requirements

### Requirement: Tray labels

A label request SHALL list one label for each tray.

#### Scenario: Every number of labels up to 60 is listed

- **WHEN** ina asks for the labels of the first n trays of a bench, for any n from 1 to 60
- **THEN** `print_labels` is called once
- **AND** the answer lists n labels
