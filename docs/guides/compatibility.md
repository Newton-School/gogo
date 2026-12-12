# Compatibility and upgrades

**v1.0.0** is the first stable release of the rebuilt framework. The tables below describe the supported features and their limits. Review the upgrade instructions for your starting version before deploying.

## Known boundaries

| Area | Boundary |
| --- | --- |
| Model fields | All 40 kinds are declared; advanced extension/GIS kinds are not universally supported through persistence, forms, API and Admin |
| Forms | 29 kinds and explicit widgets; no ClearableFileInput or SelectDateWidget |
| Generic model HTML views | Supported scalar projections only; read each view's relation/file/custom-field restrictions |
| APIs | Explicit resource/write policies; no automatic nested persistence, reverse cursor navigation or universal browsable API |
| Admin | Explicit registrations and supported combinations, not every Django ModelAdmin hook/widget |
| Authentication | No built-in JWT/OIDC provider, complete legacy hasher catalog or encrypted durable reset-mail subsystem |
| Sessions | PostgreSQL and Redis stores; signed-cookie/cached-db names in settings are not complete backend implementations |
| Fixtures | JSON/JSONL scalar exports and non-auto-key insert-only imports; no relation/natural-key/upsert/asset transfer |
| Async | Repeated delivery is possible; no exactly-once external effects or Python/Celery wire compatibility |
| Scheduler | Per-schedule fencing; no completed database-wide leader lifecycle |
| Operations | [Read-only Async dashboard](async-dashboard.md); no complete Flower parity or universal production deployment/restore certification. Workflow-record cleanup and an automatically wired showcase maintenance runner remain pending |
| Go scripts | [Runscript](runscript.md) requires source/toolchain, with no interactive shell, live-process evaluation or hostile-code sandbox |
| Connectors | PostgreSQL and Redis first; other backends need actual implementations |
| Files | Explicit local provider/service/downloads; no direct cloud upload ecosystem |
| Independent services | Separate binaries under `services/`, explicit project factories and command separation; no global mode registry or automatic service discovery |
| Telemetry | Explicit instrumentation; no automatic full-stack coverage |

Constructor presence, schema validation, compile-only wiring, unit tests, real-provider integration and browser verification are different evidence levels. Consult the showcase coverage map and the feature's technical guide when choosing a capability.

## Version pinning

All six public module dependency versions use `v1.0.0`. Git tags for submodules have directory prefixes, but `go get` still receives the plain version:

```sh
go get github.com/Newton-School/gogo/admin@v1.0.0
```

Do not use `@admin/v1.0.0` as the module version. Pin a specific version so all modules use the same release.

## Upgrading from alpha.4

Use Go 1.26.12 or later. Update the CLI and all selected modules to `v1.0.0`, run `go mod tidy`, test and rebuild your binaries. The stable release requires no schema migration, Redis key conversion or configuration change from alpha.4.

## Upgrading from alpha.3

Update your Gogo dependencies to `v1.0.0` and rebuild the application. This restores the bundled Admin widget libraries for applications installed from Go modules. Asset URLs and data schemas are unchanged.

## Upgrading from alpha.2

Update all selected Gogo modules and the CLI to `v1.0.0`. Service scaffolding and selected-package builds/reload are additive; this release introduces no database migrations or Redis key changes.

Existing projects can keep `MainPackage` empty to preserve the `manage.go` entrypoint. Use `startservice NAME` to create an isolated executable, then explicitly register the apps, routes and resources it needs. Installing or scaffolding a service starts no process. See [Services](project-services.md).

## Upgrading from alpha.1

Update all selected Gogo modules together to `v1.0.0`. The breaking Redis configuration/key changes and default User/Group ID changes introduced in alpha.2 still apply when upgrading from alpha.1:

- Follow the [Redis cutover procedure](connectors.md#upgrade-from-prefixed-keys). Old prefixed data is not moved or deleted automatically, and old/new workers must not share a deployment during cutover.
- Existing UUID accounts must explicitly select `auth.NewAccountModels(models.UUID)` throughout registration, migrations and account services. See [existing UUID databases](auth.md#existing-uuid-databases). Do not reset migration history or expect automatic primary-key conversion.
- Custom Admin templates and CSS need review against the new Django-style presentation. Backend routes and authorization contracts remain explicit.
- The dashboard and `runscript` are now released, but must still be mounted/configured or invoked explicitly. Installing modules starts no background processes.

## Migrating from v0.x

The repository was rebuilt after v0.11.0. Old flat imports and queue APIs are not source-compatible. There is no automatic old-data or migration-history converter.

Create a separate client, port code/configuration explicitly, and rehearse any data migration and rollback against a backup. Do not point new migrations at an old production schema and assume they constitute an upgrade path.

## Documentation scope

Use the `v1.0.0` checkout for documentation matching this release. The standalone showcase, independent-services example and documentation are included in the repository release; they are not runtime dependencies of the public framework modules. Later source changes do not modify an already published module version.

Review the boundaries above and the [Redis upgrade instructions](connectors.md#upgrade-from-prefixed-keys) before upgrading. Planned features are not implemented capabilities; rely on the documented behavior and its verification results.
