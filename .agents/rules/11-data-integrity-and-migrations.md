# Preserve data across upgrades and retries

**Use for persistence, migration generation, fixtures, caches, task publication or changes to stored formats.**

## Before editing

Identify the schema owner, database alias, transaction owner, existing data format and recovery path. Check both a clean install and an upgrade. Treat introspection as evidence of structure, never as authority to take ownership of a table.

## Conventions

- In an application, use `go run manage.go generate` and `go run manage.go makemigrations <app>`. Review the generated migration, registry, plan and SQL. Correct the source or generator and regenerate. Preserve published or applied migrations, checksums, dependencies and historical field definitions.
- Keep data repairs separate from schema changes unless explicitly requested. Preserve unmanaged and proxy ownership. Verify the catalog owner and definition before destructive DDL.
- Use the transaction context and bound alias throughout an operation. Keep external network calls outside database locks. Use the appropriate commit hook or durable outbox where side effects depend on commit.
- Give repeated writes and task retries an explicit identity. Handle old keys, queued messages and mixed versions during transitions. Keep destructive cutovers separately authorized.

## Example

Existing UUID accounts require a consistent explicit account model across registration, migrations and services. Taking a new project's integer default and rebuilding old migration history would break existing users. See `docs/guides/auth.md`.

## Verify

Run `generate --check` and `makemigrations <app> --check` through the project entry point. Use disposable data for forward, repeated, failed and supported reverse cases. Verify stored values and history after rollback. See `docs/guides/migrations.md`.
