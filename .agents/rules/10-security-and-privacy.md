# Enforce access at the operation

**Use for any externally influenced read, write, callback, file, task or diagnostic.**

## Before editing

Identify the actor, the resource, the permitted action and the data the response may reveal. Trace alternate paths such as counts, relation choices, bulk edits, exports, downloads and task inspection.

## Conventions

- Apply authorization and object scope before counting, aggregating, sorting, paginating, exporting or loading related data. Bind writes to the authorized target and recheck mutable decisions before the write. Treat IDs, hidden fields and client-side controls as untrusted.
- Validate type, size and allowed values before processing input. Bind query values, check identifiers against the model and quote through the dialect. Keep template escaping and established CSRF, session and proxy checks intact.
- Keep credentials, identifiers tied to real people, private payloads and machine paths out of fixtures, commits, logs, telemetry and public errors. Use the existing secret wrappers and bounded error vocabulary.

## Example

A visible book may reference a hidden author. Filtering only the books before `SelectRelated` can disclose the author through a computed field. Follow the scoped read and later callback mutation cases in `tests/integration/api_scope_snapshot_test.go`.

## Verify

Use a permitted and a denied actor, including a valid ID outside the allowed scope. Check the body, count, side effects and recorded diagnostics. Confirm denial leaves storage untouched.
