## ADDED Requirements

### Requirement: Upload check

The shop SHALL check every uploaded file.

#### Scenario: Vector files accepted

- **WHEN** a file like `logo.svg` is uploaded
- **THEN** the shop accepts the upload

#### Scenario: PDF files accepted

- **WHEN** a file like `poster.pdf` is uploaded
- **THEN** the shop accepts the upload

#### Scenario: Photos accepted

- **WHEN** a file like `holiday.jpg` is uploaded
- **THEN** the shop accepts the upload

#### Scenario: Programs rejected

- **WHEN** a file like `setup.exe` is uploaded
- **THEN** the shop rejects the upload

#### Scenario: Scripts rejected

- **WHEN** a file like `install.sh` is uploaded
- **THEN** the shop rejects the upload

#### Scenario: Archives rejected

- **WHEN** a file like `bundle.zip` is uploaded
- **THEN** the shop rejects the upload

### Requirement: Archive uploads

Customers SHALL be able to send many files at once.

#### Scenario: Archives accepted

- **WHEN** a file like `bundle.zip` is uploaded
- **THEN** the shop accepts the upload
