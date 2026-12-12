# detail-core-files-local

Use local storage for private file bytes on a supported host. Keep the storage root separate from your static directory so the web server cannot expose uploads directly.

## Open a private root

Create a dedicated directory owned by the service with mode `0700`. Pass its path from trusted configuration at startup.

{{snippet docs/examples/operations_test.go local-files}}

This sets an 8 MiB limit per object. Handle the open error before accepting traffic and close the returned provider on shutdown. For files that belong to a database record, continue with [owner bindings](detail-core-files-service.md).

# detail-core-files-service

Use a file service when a private object belongs to a model. For example, allow a customer to download an invoice only while they still have access to the order.

## Attach storage to an owner

Register the file schema and migrations alongside the order model. Prepare an `OwnerBinding` for the order's file field with a scoped query, required policy fields and an authorization callback.

{{snippet docs/examples/operations_test.go bind-files}}

Keep the storage alias stable across deployments. A successful construction validates the configuration. Uploading an object and exposing an [authorized download](detail-core-files-download.md) are separate operations.

# detail-core-files-download

Serve a private file through a handler that checks the current request and the file's owner. Keep the storage path and internal object key private.

## Return an invoice as an attachment

Provide a configured file service, a decoder for the metadata UUID and a callback that checks the request's access rights. Use the standard `net/http` package for the handler types.

{{snippet docs/examples/operations_test.go download}}

Mount the handler behind your authentication middleware. A permitted GET downloads `invoice.pdf`. HEAD should return headers without a body. Verify that revoking access to the order also blocks access through a previously saved URL.

# detail-core-forms-datetime

When people submit a meeting time from different time zones, include an offset to identify the intended instant. Use the request context when interpreting local times.

## Parse an offset

This example binds submitted values with `net/url` and formats the cleaned `time.Time` in UTC.

{{snippet docs/examples/operations_test.go bind-datetime}}

The result is `2026-03-12T09:00:00Z`. In a request handler, pass `r.Context()` and redisplay field errors on invalid input. Read cleaned values only after validation succeeds.

# detail-core-signals-readme

Send a signal when other parts of the same process need to react to a change. Receivers run synchronously, so a slow receiver also slows the sender.

## Notify a search index

Declare the event and connect the receiver once during application setup. This example prints the product ID instead of contacting a remote index.

{{snippet docs/examples/signals_test.go signal-connect}}

Send the typed event when the product is ready to be indexed.

{{snippet docs/examples/signals_test.go signal-send}}

The receiver prints `published product: 42` and the sender reports one call. For work that must survive a process restart, persist a durable job and use [Async](async-wiring.md).

# detail-core-static-readme

Collect CSS and JavaScript under fingerprinted names so browsers can safely cache files across deployments. Only explicitly registered public sources participate.

## Verify and publish an asset

Configure the collector and register the [static commands](static.md). For a catalog stylesheet at the logical path `catalog/site.css`, run these commands in the client project.

```sh
go run manage.go findstatic catalog/site.css
go run manage.go collectstatic --dry-run
go run manage.go collectstatic
```

First confirm which source wins, then inspect the dry run. The final command publishes the fingerprinted assets and manifest. Use the manifest to resolve URLs instead of hardcoding a content hash.
