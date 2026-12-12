# Bound work per operation

**Use for list paths, relation loading, serialization, streams, caches, queues and hot loops.**

## Before editing

Name the input that grows, the maximum result size and the database, memory or network work per item. Find the current limit, batching primitive or benchmark.

## Conventions

- Push scoped filtering, ordering and pagination into the query where supported. Select the fields and relations needed. Avoid per-row database or provider calls. Keep scopes on every joined or prefetched model.
- Use bounded batches and honor backend parameter limits. Close an iterator when stopping early. Keep file and response streaming bounded even when callers omit lengths.
- Bound queues, fan-out, caches and retry loops. Define how the next batch resumes so a fixed limit cannot silently lose work. Respect context deadlines.
- Move repeated parsing, reflection or immutable computation out of hot loops when measurements justify it. Preserve per-request authorization and mutable state isolation.

## Example

For a list that needs one related author per book, inspect `SelectRelated` or `PrefetchRelated` in `core/orm/` before adding a lookup in the serializer. Check that rows with a missing or restricted author remain correct.

## Verify

Compare empty, normal and boundary-size inputs. Measure query count or use a focused benchmark with `-benchmem` under the same conditions before and after an optimization. Report measured results with their workload.
