# Trace parallel paths before changing shared behavior

**Use when a change may affect more than one entry point, implementation or representation.**

## Before editing

Find the source of truth and the parallel paths that interpret it. Check which paths promise equivalent behavior and which intentionally differ. Use the following pairs to start the search.

| Change | Inspect together |
| --- | --- |
| Field or relation | Schema, codec, ORM, migrations, generated references, supported forms, API and Admin mapping |
| Write policy | Single and bulk writes, partial updates, inline edits, audit and rollback |
| Command or setting | CLI, programmatic call, generated app, independent service, help and reload |
| Task or schedule | Producer, worker, result reader, scheduler, memory and Redis adapters |
| Public response or asset | Actual handler, schema, templates, installed asset URLs and examples |

## Conventions

Keep the shared decision in its owning package. Reuse it through the supported paths. Preserve explicit differences and document unsupported combinations. Each entry point still owns its authorization and lifecycle duties.

## Example

An empty `UpdateFields` selection, a normal save and a bulk update have different semantics in `core/orm/save.go`. Adding validation to one hook cannot cover a bulk path that bypasses that hook. Check the intended contract before sharing it.

## Verify

Exercise each affected path through its public interface. Explain intentional differences. A constructor or generated reference alone proves neither persistence nor UI behavior.
