# A loan is taken back on the day it arrives

## Purpose

A loan that comes back waits in the post room for the loans assistant's weekly round. With this change the loans
assistant takes a loan back in the request that reports its arrival. No tool and no assistant is added, and no number
of the limits changes.

## ADDED Requirements

### Requirement: A loan is taken back when it arrives

When a loan of 9 sheets comes back after 80 days, the loans assistant SHALL take it back, in the request.

#### Scenario: Nine sheets back after 80 days

- **WHEN** a loan of 9 sheets that was sent 80 days ago comes back
- **THEN** the loans assistant makes a successful call of `receive_loan` for it
