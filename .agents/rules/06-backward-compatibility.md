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

Adding `RemoveModelIndex` to `db.SchemaEditor` would break providers that implement the published interface. See the optional `IndexLifecycleEditor` in `core/db/backend.go` and the capability check in `core/migrations/migrations.go`. Unsupported removal fails before DDL.

```go
editor, ok := e.Editor.(db.IndexLifecycleEditor)
if !ok {
    return &db.Error{Code: db.UnsupportedFeature, Message: "Historical index removal requires a definition-aware schema editor"}
}
return editor.RemoveModelIndex(ctx, executor, schema, index)
```

## Verify

Run `make check-compatibility` and `make test-modules`. Add focused behavior coverage for changed defaults and serialized forms. For storage changes, also exercise upgrades from an older fixture with rule 11.
