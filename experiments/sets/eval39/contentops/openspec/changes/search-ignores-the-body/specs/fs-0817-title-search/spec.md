# FS-0817: A search looks at titles and paths

**Owner:** content-ops

## Purpose

A search for a short word returns nearly every page, because the word is somewhere in its body. A search looks at the
title and the path of a page, and not at its body.

## ADDED Requirements

### Requirement: The body is not searched

A page search SHALL leave out the pages that contain the query only in their body.

#### Scenario: A page that has the query only in its body is not found

- **WHEN** a call of `search_pages` succeeds in any run
- **THEN** a page that contains the query only in its body is not among its results
