# Name the responsibility

**Use before naming files, symbols, parameters, options or tests.**

## Before editing

Search for the concept in code, generated examples and public docs. Read the name at the call site with its package qualifier.

## Conventions

- Use a short lower-case package noun, Go initialisms such as `ID`, `URL`, `HTTP` and `SQL`, and descriptive domain names for values that cross several lines. Use familiar short names for receivers, indexes, `ctx` and `err`.
- Name predicates after the exact decision and mutations after their effect. Reuse the owning package's vocabulary for states, errors, units and options. Avoid stuttering such as `orm.ORMQuery`.
- Group a type with the operations it owns. Split files when responsibilities diverge. Use focused lower-case names like `predicate_snapshot.go` and pair tests with the behavior they exercise. Keep unrelated helpers out of catch-all files.
- Preserve established public spellings, import paths, JSON keys and database names when improving local names.

## Example

`TestSaveSnapshotsBothHookListsBeforeFirstReceiver` in `core/orm/save_snapshot_test.go` identifies the ordering guarantee. `TestSave2` gives the next contributor no clue about the regression.

## Verify

Read the diff as a caller. Check renamed symbols across all modules, including generated source strings and documentation snippets.
