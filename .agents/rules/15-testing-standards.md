# Match verification to the change

**Use when designing a fix and before reporting completion.**

## Before editing

Identify the behavior that would fail on the old implementation. Reproduce through the same entry point as the caller. Add a focused regression where existing tests would miss the failure.

## Choose the relevant checks

| Risk | Evidence |
| --- | --- |
| Pure logic | Focused `go test -count=1` with real assertions on outputs and side effects |
| Shared Go behavior or concurrency | `make vet build` and `GOFLAGS=-count=1 make test` for workspace race tests and Admin JavaScript |
| Database or broker | `make test-integration` with PostgreSQL 16+ and Redis 7.2+ tooling. Run affected connector tests with their required disposable fixtures too |
| Public module, scaffold or service | `make test-modules` for fresh installs and `make check-compatibility` for existing callers |
| Contributor guidance or archive | `make check-harness` for routing, boundaries and module contents |
| Public documentation | `make docs-check` for snippets, generated pages, search and links |
| Dependency change | `make audit-dependencies` and the audit for any changed tooling graph |

## Conventions and example

Use owned temporary storage and synthetic data. Never reuse an application database for tests. Assert denial, cancellation, races, retry and cleanup where applicable. Prefer injected clocks and observed historical transitions. The Havana test in `core/http/generic_today_archive_test.go` uses a known repeated midnight. A predicted transition broke when local rules changed.

## Verify

Confirm the intended test ran. A skipped provider test leaves the integration unverified. Recheck the original failure after the fix. For UI claims inspect the rendered flow in the requested browser. Report commands, outcomes and remaining limits.
