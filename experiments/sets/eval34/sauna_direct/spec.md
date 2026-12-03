# Requirements: Sauna

## Requirement 1

**User Story:** As the attendant of a public sauna, I want the sauna controller to run the rooms, so that guests are safe.

### Acceptance Criteria

- S1: WHEN a guest books a sauna room AND a room is free, THE Sauna Controller SHALL unlock the room for the guest.
- S2: WHEN a guest books a sauna room AND no room is free, THE Sauna Controller SHALL offer the guest the next free hour.
- S3: WHEN a guest presses the help button, THE Sauna Controller SHALL call the attendant.
- S4: WHEN the door of a room is left open for the third time in a day, THE Sauna Controller SHALL show a reminder on the door.
- S5: WHEN the humidity in a room is above 60 percent, THE Sauna Controller SHALL start the fan.
- S6: WHEN a guest presses the help button, THE Sauna Controller SHALL leave the attendant undisturbed.
