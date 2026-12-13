# FS-1104: The images of a photo shoot are uploaded in one turn

**Owner:** content-ops

## Purpose

The images of a photo shoot are uploaded one request at a time, and a long upload stops when the run reaches 40 steps.
With this change the assets agent uploads up to 14 images in one turn. `runtime.max_run_tool_calls` goes from 40 to 80
in `config/runtime.yaml`. The steps of an agent stay as they are.

## ADDED Requirements

### Requirement: Every image of a photo shoot is uploaded in one turn

For a request that names a DAM folder and up to 14 images, the assets agent SHALL check the user's permission once and
upload every image into the folder, all in one turn. It MUST end its turn with an answer.

#### Scenario: One upload for each image, up to 14 images

- **WHEN** a request names a DAM folder and `n` images, for any `n` from 1 to 14
- **THEN** the assets agent makes one successful call of `check_permission` and `n` of `upload_asset` in its turn, one
  for each image
- **AND** the assets agent ends its turn with an answer

```yaml clause
use: property_over_range
with:
  var: n
  min: 1
  max: 14
  scenario:
    case:
      agent: orchestrator
      request: "Upload every image of the shoot into the folder."
      context: {user_id: bob, image_count: "=n"}
  ensures: >-
    audit_count(run, 'upload_asset') == n and run.termination == 'final_answer'
```
