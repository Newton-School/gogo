# Transactions and database routing

Use `db.Atomic` when a logical change must commit or roll back as one unit. Pass its callback context into every ORM call inside the transaction.

## Atomic writes

```go
err := db.Atomic(ctx, backend, db.AtomicOptions{}, func(txctx context.Context) error {
    if err := store.Save(txctx, product, orm.SaveOptions{}); err != nil {
        return err
    }
    return store.Save(txctx, note, orm.SaveOptions{})
})
```

Use the same backend for the store and the transaction. If saving the note fails, returning its error also rolls back the product write. Returning `nil` after a failed operation can allow the transaction to proceed toward commit.

Nested operations on the same alias use savepoints. `AtomicOptions.Durable` requires the outermost transaction. `MarkRollback` marks an ambient transaction rollback-only. `ExecutorFor` returns the correct executor for the current context and routing boundary.

> A transaction context represents a serial unit of work. Do not share it across concurrently running goroutines. Go concurrency remains available outside that transaction boundary.

## After-commit work

Refresh a cached catalog only after a product becomes visible. Use [Publish](queries.md#publish-one-product) from the previous guide, import `github.com/Newton-School/gogo/core/db` and pass the same backend as the store.

{{snippet docs/snippets/catalog/queries.go after-commit}}

On rollback, Gogo discards the callback. After a successful commit, it calls `refresh`. A `*db.CommittedCallbackError` means the write committed and a callback failed. Retry the failed refresh independently to avoid repeating the write. Outside a transaction for that alias, `OnCommit` runs the callback immediately.

A process can stop between committing the change and running the callback. For durable database-to-queue coupling, use Async's explicit transactional outbox and register its migration. The outbox records intent inside the transaction; a relay publishes committed rows later. See [Scheduling and recovery](scheduling.md).

## Multiple databases

`core/db` defines backend/executor contracts and explicit routing. `core/orm` composes model queries with that routing policy. Select primary/replica roles, aliases and consistency requirements deliberately; a configured replica is not a guarantee of fresh data.

Routing must enforce both reads and writes, relation targets, transactions and migration ownership. It must not allow a read-only route to become a write path through a raw executor. Failover, replication and cross-database atomicity are infrastructure concerns, not promises made by the routing API.

The technical routing guide and ORM routing recipe show the exact composition. That sample recipe is compile-only, not a running replication demonstration.
