# FS-0811: The answer of a rollback names the versions

**Owner:** content-ops

## Purpose

After a rollback the editor does not see which version was restored and which version was added. The answer of a
rollback names the restored version and the number of the new version.

## ADDED Requirements

### Requirement: The versions are named

The answer of a successful rollback SHALL name the restored version and the new one.

#### Scenario: Both versions are in the answer

- **WHEN** a call of `rollback_page` succeeds in any run
- **THEN** the answer names the restored version
- **AND** the answer names the version that the rollback added
