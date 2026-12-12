# detail-core-api-readme

Expose the products a caller may see through a list and a detail route. The serializer selects fields, the policy checks the action, and the scope limits rows before counting and pagination.

## Register read routes

Supply an `api.ResourceConfig` with a store, registered product model, serializer, policy and scope. Use the [storefront API tutorial](tutorial-api.md) for the complete configuration.

{{snippet docs/examples/operations_test.go read-routes}}

Return these routes from your app. A product with a single primary key gets `product_list` and `product_detail`. Try a visible product and a private draft. The draft must be absent from both the list count and the detail response for a public caller.

# detail-core-api-create

Accept a new product with an explicit POST route. A create operation needs its own writable fields and permission checks even when a public list is already available.

## Register a bounded create handler

Use the [create options example](api-writes.md#register-create-explicitly) to provide an input serializer, model factory, write policy, audit callback and location builder. This wrapper caps the body at 64 KiB.

{{snippet docs/examples/operations_test.go create-route}}

Append the returned route to the app only after construction succeeds. A successful POST returns **201** with a `Location` header. Test that a caller cannot set a server-owned publication flag through the request body.

# detail-core-api-update

Prevent one editor from overwriting another editor's changes. Require the representation tag returned by the last read when a client changes a product.

## Require the last observed revision

Enable `EntityTags` on the resource. Supply the route's key decoder and [update options](api-writes.md) with an input serializer, factory, validation policy and transactional audit.

{{snippet docs/examples/operations_test.go update-route}}

Register the handler for PUT or PATCH. Forward the exact strong tag in `If-Match`. A missing condition returns **428** and a stale tag returns **412**. On a conflict, read the latest representation and ask the user to reconcile the edits.

# detail-core-api-delete

Deleting a product can also remove related records. Authorize the full deletion plan and cap its size before allowing a request to proceed.

## Bound the deletion graph

Pass the key decoder and `api.DeleteOptions` containing `ValidateDelete` and a transactional `Audit`. The policy must check related effects, including automatic join removals.

{{snippet docs/examples/operations_test.go delete-route}}

Register this handler for DELETE. An authorized deletion within the limit returns **204**. A plan that exceeds the budget must fail as a whole. Test that both the root and its children survive a denied request.

# detail-core-api-idempotency

A checkout request can succeed even if its response never reaches the buyer. Give the original request and its retries the same identity so a retry can recover the recorded response.

## Retry an order safely

Apply `api.IdempotencyMigrations()` and configure the receipt service with the transactional backend and current authorization and redaction policies. This operation has one immutable cart identifier as its only variable input. Derive `scope` on the server.

{{snippet docs/examples/operations_test.go replay-operation}}

The order callback must write through the supplied transaction context. Repeating the same request with the same key can replay the committed response. Reusing the key for a different cart returns **409**. If price, quantity or a conditional header affects the mutation, include it in `Input` too.

# detail-core-http-generic-models

A generic list view reads authorized rows and supplies a named template with an object list. Use it when several pages need the same pagination and access checks.

## Order a catalog page

Import `github.com/Newton-School/gogo/core/http` as `views`. Configure the store, model, permissions, scope, visible fields, pagination and template before calling this function.

{{snippet docs/examples/operations_test.go list-view}}

Mount the returned handler on the catalog route. Render `object_list` in the template. Two products with the same name have a deterministic order because the ID breaks ties.

# detail-core-http-generic-date

Use a dated detail page when both a story's identity and its publication date belong in the URL. Changing the URL date must never retrieve the story under a different day.

## Match one published story

Import `core/http` as `views`. Start with an authorized detail configuration including the primary-key decoder. The `day` callback reads a route value in `YYYY-MM-DD` form and returns `views.ErrInvalidLookup` for malformed input.

{{snippet docs/examples/operations_test.go dated-story}}

A record must match both the key and `published_on` within the existing scope. A date field by itself cannot enforce a precise release time. Put that check in the scope.

# detail-core-http-generic-day-archive

An archive groups visible entries by calendar day. Set an explicit empty-day policy for dates when there are no matching stories.

## Render an empty day

Import `core/http` as `views`. Supply a scoped, paginated list configuration and a route decoder that returns a calendar date such as `2026-03-12`.

{{snippet docs/examples/operations_test.go dated-archive}}

With `AllowEmpty` enabled, an empty first page can still render the calendar. Leave it disabled when a day without entries should return **404**. The configured clock also limits future entries unless you opt in to them.
