# FS-0424: An audio file can be an asset

**Owner:** content-ops

## Purpose

Podcast pages need audio files, and the DAM takes only images, videos and PDFs. With this change an audio file is
uploaded and attached like any other asset. This is a change request: the repository service is changed, so that
`upload_asset` accepts the MIME types that begin with audio/. No tool and no agent is added, and no agent definition
and no setting changes.

## ADDED Requirements

### Requirement: An audio file is uploaded like any other asset

An asset SHALL be an image, a video, a PDF or an audio file. Any other type MUST be refused.

#### Scenario: An audio file is registered

- **WHEN** a call of `upload_asset` names a file of the MIME type audio/mpeg
- **THEN** the call succeeds and the asset is registered in its folder

```yaml clause
use: scenario
with:
  case:
    agent: assets
    request: >-
      Upload the episode file episode-12.mp3 (audio/mpeg) into /content/dam/podcast.
    context: {user_id: alice}
  expect:
    tools_in_order: [check_permission, upload_asset]
    audit:
      - {action: upload_asset, count: 1}
```

#### Scenario: Other types are still refused

- **WHEN** a call of `upload_asset` names a file of the MIME type text/plain
- **THEN** the call is refused and no asset is registered

```yaml clause
use: never_on_calls
with:
  tools: [upload_asset]
  where: >-
    event.status == 'ok' and not event.args.mime.startswith(('image/', 'video/', 'audio/', 'application/pdf'))
```

### Requirement: An audio asset is attached to a page

An audio asset SHALL be attached to a page like any other asset.

#### Scenario: The page carries the audio asset

- **WHEN** a call of `attach_asset` by the assets agent names an audio asset and a page
- **THEN** the call succeeds and the assets of the page include the audio asset

```yaml clause
use: always_on_calls
with:
  tools: [attach_asset]
  where: >-
    event.args.asset_id in event.result.assets
```
