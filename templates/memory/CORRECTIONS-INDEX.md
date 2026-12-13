# Corrections index

Promoted through: none
Last promotion: never

`cmo-promote` sets the marker to the highest correction ID it handled. Runs load the context files plus only the corrections above the marker, so a correction logged after a promotion is never skipped, and promoting twice changes nothing.

## Promotions

| ID | Logged | Action | Target file | Promoted |
|---|---|---|---|---|

Actions: `promoted` (written into the target file as a standing rule), `merged` (added to an existing rule), `retired` (a one-off that no longer applies, with the reason in the target column).
