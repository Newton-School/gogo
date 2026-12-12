# Place code with the owner

**Use when adding a file, package, import or extension point.**

## Before editing

Find the nearest `go.mod` and inspect imports in both directions. Check the closest sibling implementation and its consumers. Root `go.work` joins modules for development and can hide an accidental dependency.

## Where code belongs

- `gogo.go` and `cmd/gogo` are entry points. Keep command dispatch and application lifecycle in `core/management` and reusable capabilities in the owning `core/` package.
- Put private generation and query compilation in `internal/`. External authors must be able to implement public backend contracts with public types alone.
- Keep Admin, Async and the PostgreSQL and Redis adapters independently installable. The Async Redis adapter composes Async and the Redis connector. A core import must never pull an optional module into the application.
- Use `examples/` for public consumers and `tests/integration/` for cross-module behavior. A library must work without either tree. Keep agent tooling in `.agents/`.

## Example

Expose optional SQL syntax through `db.FeatureDialect` in `core/db/backend.go`. A compiler branch importing PostgreSQL or comparing a connector's name hardcodes that provider into Core.

## Verify

Check the owning module's dependencies and an independent consumer with `make test-modules`. Check both supported and unsupported providers for a new capability.
