## Why

Podcast pages need audio files, and the DAM takes only images, videos and PDFs.

## What Changes

- With this change an audio file is uploaded and attached like any other asset.
- In the code: The repository service is changed, so that `upload_asset` accepts the MIME types that begin with
  audio/. No tool and no agent is added, and no agent definition and no setting changes.

## Capabilities

### New Capabilities
- `fs-0424-audio-assets`: An audio file can be an asset

### Modified Capabilities

None.
