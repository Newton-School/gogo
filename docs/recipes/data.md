# detail-connectors-postgres-constraints

A validation check in a handler can be bypassed by another writer. Put invariants that must hold for every write in the database schema as well.

## Reject negative inventory

Add this constraint to `Schema.Constraints` on a model with a numeric `stock` field. Keep the name stable so future migrations can identify it.

{{snippet docs/examples/schema_options_test.go constraint-check}}

Generate and review the [migration](migrations.md) before applying it. Existing rows must satisfy the check. After it is installed, a direct write setting stock to `-1` fails even if the writer skips model validation. Use a separate non-null constraint when a missing value must also fail.

# detail-connectors-postgres-field-indexes

Use a field index for repeated lookups on a single stored column. An index on a supplier code can help find all matching products without making the code unique.

## Index a supplier code

Declare the field in the model's `Fields` slice. Use a named index instead if you need multiple columns, a condition or a specific index name.

```go
models.CharField("supplier_code",
    models.WithMaxLength(48),
    models.WithDBIndex(true),
)
```

Generate the migration and inspect its SQL for a B-tree index. Two products may still share the same code. Whether a query uses the index depends on the database planner and your data.

# detail-connectors-postgres-named-indexes

A named index lets you describe which rows to index and which extra values to keep with the key. For an inventory lookup, you might search active products by SKU and read their stock.

## Index active inventory

The example schema has `sku`, `stock` and `active` fields and no existing indexes. Append to the existing slice when adding this to a model that already declares indexes.

{{snippet docs/examples/schema_options_test.go index-options}}

Only active rows enter the index. The included stock value is available to the query without becoming part of the lookup key. Inspect the [generated migration](migrations.md) and test the expected query plan against representative data.

# detail-core-migrations-dependencies

A foreign key can be installed only after its target exists. Let migration detection order these changes rather than relying on the order of your Go files.

## Add a dependency between models

Add this field to `Product` after defining `Category` with an `id` key.

{{snippet docs/examples/configuration_usage_test.go relation-options}}

Review the resulting plan from the application directory.

```sh
go run manage.go generate
go run manage.go makemigrations catalog
go run manage.go migrate --plan
```

On an empty database, create the target table before installing the reference. When removing both ends, remove the reference before the target. Keep previously applied migration files intact.

# detail-core-migrations-schema-transition

When a migration changes two related models, the schema at the start of the step can differ from the one it produces. A database connector needs both views to resolve references correctly.

## Bind the editor to one transition

This example is for connector authors. Use the migration's historical snapshots, even when the application's current model declarations have already moved on.

{{snippet docs/examples/operations_test.go transition-editor}}

Use the returned editor for that step only. Reversing the migration swaps the two snapshots. If the connector lacks this capability, report the error before issuing schema changes.

# detail-core-models-slug

A slug is a short identifier suitable for a URL path. Choose an alphabet that fits the names your readers enter. Validation does not generate a slug from a title.

## Validate Unicode slugs

In a model package, import `core/models`, `context` and `fmt`. Enable Unicode letters and numbers without admitting spaces.

{{snippet docs/examples/operations_test.go clean-slug}}

```text title="Output"
café-au-lait true
café au lait false
```

Add `models.UniqueValue` if the database also needs to prevent duplicate slugs. To suggest one while editing a title, see [Admin prepopulation](detail-admin-prepopulate.md).

# detail-core-orm-delete

Before deleting a record, show the user what else would change. A preview is only a snapshot. Related data and the caller's permissions may change before confirmation.

## Separate preview from confirmation

Use a scoped `orm.DeleteCollector` and a bound product record. Call the first function when showing the confirmation page. On submission, reload and authorize the selection before calling the second.

{{snippet docs/examples/operations_test.go deletion}}

Interpret the returned counts only after a successful operation. A newly created protected reference can block a deletion that looked possible at preview time. Refresh the preview after a conflict.

# detail-core-orm-routing

Route database operations when a project has several database aliases or read replicas. For a single database, a normal store is sufficient.

## Create a routed store

Prepare `db.RouterConfig` with the open database handles, a default alias and your placement rules. Reuse your application's registered model schemas.

{{snippet docs/examples/operations_test.go routed-store}}

Call `store.Using("primary")` when an operation requires that configured alias. Use the returned store for the query. The original store keeps its routing policy and a forbidden selection still fails.

# detail-core-cache-invalidation

If a transaction changes the public product list, remove the matching cached page only after the write commits. Deleting earlier lets a concurrent reader repopulate the cache with old data.

## Expire one page on commit

Call this from the [transaction callback](transactions.md) with its context, the same provider used for reads and the transaction's database alias. Keep the dimensions identical to the [cache lookup](cache.md).

{{snippet docs/examples/operations_test.go invalidate}}

Rollback discards the callback. After commit, a cache error cannot undo the product update. Reconcile the cache separately. If a change affects multiple pages, include all affected keys or use a versioned key strategy.

# detail-core-serialization-readme

Before importing a fixture, validate it against the target schema and the caller’s permissions. A dry run uses a database transaction, so point it at a database you control.

## Check a JSON fixture

Create a `serialization.Fixtures` instance for a registered `notes.Note` profile with a non-automatic primary key and import enabled. Use the [example fixture](fixtures.md#fixture-shape-and-commands) as the reader input.

{{snippet docs/examples/pages_test.go validate-fixture}}

After a successful dry run, expect `DryRun` to be true and `Committed` to be false. The database performs the checks and rolls back. Reopen the input before a real import, since the first pass consumes the reader.
