# Querying and saving

Build a public catalog that hides drafts, publishes one product and withdraws a selection of products. The examples use the [Product model](quickstart.md#3-declare-a-model) and the [store from the API tutorial](tutorial-api.md#4-connect-registered-models-to-the-database-and-router).

Place these functions in `apps/catalog/queries.go`. Pass in the store your application creates at startup and the current request or task context.

```go
package catalog

import (
    "context"

    "github.com/Newton-School/gogo/core/orm"
)
```

## Read records

Construct a query once with `orm.For`. The factory creates a fresh model for each result. Filtering before `Count` and `All` keeps unpublished products out of both the total and the page.

{{snippet docs/snippets/catalog/queries.go read-page}}

With 30 published products and 2 drafts, this returns 25 items and a total of 30. The primary key breaks ties between products with the same name. `Count` and `All` issue separate queries, so concurrent writes can change the data between them.

## Query operations

| Category | Public operations |
| --- | --- |
| Predicates | `Q`, `And`, `Or`, `Not`; generated/typed field references |
| Selection | `Filter`, `Exclude`, `Only`, `Defer`, `Distinct`, `DistinctOn` |
| Ordering and bounds | `OrderBy`, `Reverse`, `Limit`, `Offset` |
| Evaluation | `All`, `Get`, `First`, `Last`, `Count`, `Exists`, `Values`, `Iterator` |
| Related data | `SelectRelated`, prefetch declarations and relation managers |
| Expressions | `F`, `Value`, `Func`, arithmetic/conditional/cast expressions |
| Analytics | Aggregation, annotations, grouping/HAVING, window functions |
| Subqueries | Explicit scoped subqueries, correlated references and EXISTS |
| Concurrency | Row-lock options such as `SelectForUpdate`, `SelectForUpdateOf`, `SelectForNoKeyUpdate` |
| Diagnostics | `SQL`, `SQLContext` return compiled SQL and separate bound parameters |

Use the [ORM package reference](api-core-orm.md) for exact method signatures. For large collections, read bounded pages or close the iterator after use and check its `Err()`. Keep bound SQL parameters out of application logs.

## Save records

### Insert a draft

Start with trusted sample values. `ForceInsert` requests a new row. Check the returned error before using the assigned ID.

{{snippet docs/snippets/catalog/queries.go create-draft}}

The new sketchbook has an ID, but `FirstPage` still excludes it. When accepting form or API input, [validate the record](tutorial-api.md#3-write-a-transactional-application-service) before saving. A direct save skips `FullClean`.

### Publish one product

Pass an existing product after verifying that the caller may publish it. Restrict the update to the schema field `published` so you preserve price and name edits made by another process.

{{snippet docs/snippets/catalog/queries.go publish-product}}

`ForceUpdate` prevents a missing row from becoming a new insert. An empty, non-nil `UpdateFields` slice skips the write. On failure, reload the object before relying on its in-memory state.

Use `SaveOptions.Prepare` to normalize or validate values before encoding. Use `Guard` for the final read-only policy check. Both callbacks can run multiple times during a save, so keep them safe to repeat.

## Bulk writes and upserts

Use `Update` for one change across multiple rows. Here `allowedIDs` comes from a server-side authorization check. Intersect the requested IDs with the caller's permissions before calling `Withdraw`.

{{snippet docs/snippets/catalog/queries.go withdraw-products}}

A published sketchbook becomes a draft. Withdrawing the same ID again matches zero rows because the query requires `published = true`. Check the error before using the count. A bulk update bypasses per-record save callbacks and leaves previously loaded Go values unchanged.

For concurrent create-or-update flows, use a database uniqueness constraint and the [bulk write options](api-core-orm.md#bulkoptions). An earlier existence check alone leaves a race between readers.

## Visibility belongs in the query

Include tenant, publication and ownership predicates before counting or paginating. Filtering after the query can leak hidden records through the total or the page boundaries. The [API resource](api.md) requires an explicit `Scope` for this reason.

Use [transactions](transactions.md) when multiple writes must succeed together and [transactional deletion](relations.md) for related-object effects.
