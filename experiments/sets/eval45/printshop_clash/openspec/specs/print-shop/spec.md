# print-shop Specification

## Purpose

How the print shop takes and prints the orders of its customers.

## Requirements

### Requirement: Order confirmation

Every print order SHALL be confirmed.

#### Scenario: Order confirmed

- **WHEN** a customer places a print order
- **THEN** the shop emails a confirmation

### Requirement: Paid orders

A paid order SHALL be printed.

#### Scenario: Paid order queued

- **WHEN** a print order is paid
- **THEN** the shop queues the order for printing

### Requirement: Finished jobs

The customer SHALL hear when the prints are ready.

#### Scenario: Customer told

- **WHEN** a print job is finished
- **THEN** the shop tells the customer that the prints are ready
