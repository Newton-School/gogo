# Preserve the outcome of an operation

**Use when reporting failures across a package, command, request, transaction or broker boundary.**

## Before editing

Find the caller's error checks, retry policy and public response mapping. Identify the last point at which the operation can safely be repeated.

## Conventions

- Return errors from libraries. Keep process exit in the executable entry point. Preserve cancellation, typed errors and wrapping where callers depend on `errors.Is` or `errors.As`. Expose a safe message and stable code at the transport boundary.
- Handle missing, invalid, denied, unsupported and unavailable results deliberately. An unknown identifier must never select another account, database, queue or route by default.
- Distinguish failure before a write, proven rollback, unknown commit or acknowledgement, and failure after success. Only the transaction or broker owner can establish the outcome. Take cleanup errors seriously without erasing the original result.
- Retry only when identity, safety, deadline and attempt limit are clear. Keep retryable inputs stable.

## Example

A failed callback after `db.Atomic` commits can yield `db.CommittedCallbackError`. Retrying the entire insert on any error can duplicate a committed row. A callback returning a similarly shaped error is also insufficient evidence of a commit. See `core/orm/update_outcome_test.go`.

## Verify

Inject failures before, during and after the side effect. Assert both the public error and the actual stored result, including a repeated attempt where supported.
