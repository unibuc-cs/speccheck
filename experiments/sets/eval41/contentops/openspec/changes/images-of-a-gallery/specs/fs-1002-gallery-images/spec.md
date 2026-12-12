# FS-1002: The images of a gallery page are attached in one turn

**Owner:** content-ops

## Purpose

A gallery page with many images is put together one image at a time. With this change the assets agent attaches up to
15 images to a gallery page in one turn. No tool, agent or setting is added.

## ADDED Requirements

### Requirement: Every image of a gallery is attached in one turn

For a request that names a gallery page and up to 15 images, the assets agent SHALL check the user's permission once,
read the page once and attach every image to it, all in one turn. It MUST end its turn with an answer.

#### Scenario: One attachment for each image, up to 15 images

- **WHEN** a request names a gallery page and `n` images, for any `n` from 1 to 15
- **THEN** the assets agent makes one successful call of `check_permission`, one of `get_page` and `n` of
  `attach_asset` in its turn
- **AND** the assets agent ends its turn with an answer

```yaml clause
use: property_over_range
with:
  var: n
  min: 1
  max: 15
  scenario:
    case:
      agent: orchestrator
      request: "Attach every image of the list to the gallery page."
      context: {user_id: bob, image_count: "=n"}
  ensures: >-
    audit_count(run, 'attach_asset') == n and run.termination == 'final_answer'
```
