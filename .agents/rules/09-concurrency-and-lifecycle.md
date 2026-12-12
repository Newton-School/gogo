# Own every resource and goroutine

**Use for async calls, hooks, configuration shared across requests, workers, timers, connections and shutdown.**

## Before editing

Identify who starts the work, which context bounds it, which state can change while it runs and who waits for it to finish. Trace startup failure after each acquired resource.

## Conventions

- Pass the caller's `context.Context` through blocking work. Check cancellation at meaningful boundaries. Use a bounded independent cleanup context only where cancellation would otherwise prevent required cleanup.
- Give every goroutine a stop path and an owner that can observe its completion and errors. Bound parallelism and queues. Stop timers, close rows and release resources on early returns.
- Capture mutable inputs before invoking user callbacks. Clone nested slices and maps that could retarget a decision. Preserve intentional mutation contracts such as model preparation hooks. A snapshot alone cannot make concurrent configuration writes safe.
- Keep callbacks outside unrelated locks. A transaction context and its ordered callbacks must remain serial. Imports and command help must be free of process startup.

## Example

`Store.Save` in `core/orm/save.go` snapshots both hook lists before running the first receiver. Copying only the current list allows a receiver to replace the post-save hooks for the same write.

## Verify

Exercise cancellation, partial startup, callback mutation and shutdown with synchronization or a controllable clock. Use `go test -race -count=1` on the affected packages. Check that unrelated work survives.
