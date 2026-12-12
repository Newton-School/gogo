# Protect existing applications

**Use for any change visible to a caller or to stored data, including defaults and bug fixes.**

## Before editing

Compare the current behavior with the latest applicable release. Inspect consumers outside the owning package. Include CLI arguments and exit status, generated files, database history, environment settings, HTTP shapes, error identity, task envelopes and Redis keys as relevant.

## Change policy

- A feature request alone does not authorize a breaking change. Preserve working callers and persisted data. Prefer an optional capability or additive option with existing defaults.
- Check semantics as well as compilation. A new required method breaks third-party implementations. A changed default can break deployments even when all methods compile.
- When an incompatible change is requested, document affected users, the version boundary, upgrade order, mixed-version behavior and rollback or recovery. Keep published tags and migration history immutable.
- Test an existing application with its source intact. Recreating the application with the new CLI tests a different path.

## Example

`core/db/backend.go` keeps `IndexLifecycleEditor` separate from `SchemaEditor`. A provider lacking the optional capability can still implement the original interface. Attempting an unsupported removal must fail before DDL.

## Verify

Run `make check-compatibility` and `make test-modules`. Add focused behavior coverage for changed defaults and serialized forms. For storage changes, also exercise upgrades from an older fixture with rule 11.
