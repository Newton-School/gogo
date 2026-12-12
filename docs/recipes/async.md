# detail-async-group-result

Join a group when a caller needs all the outputs before it can continue. For example, a report might require one calculation per region.

## Bound the wait

Pass the group handle returned by the workflow submission. The caller owns the deadline.

{{snippet examples/showcase/recipes/documentation/operations_test.go async-group-wait}}

A successful flat group returns one JSON value per member. Decode each with the corresponding task's output type. A timeout ends this wait. Keep the handle and check it again instead of submitting a second group. To inspect individual failures, use `JoinOutcomes` on a flat group.

# detail-async-publish-retry

A publisher can lose contact with the broker before it receives confirmation. Give the client a small retry budget when your task can safely tolerate repeat delivery.

## Set a publication budget

Apply the policy to `async.ClientConfig` before constructing the client. Keep the default retry classifier unless you know the provider's failure semantics.

{{snippet examples/showcase/recipes/documentation/operations_test.go publish-retries}}

This allows the first attempt and up to two retries within three seconds. Worker errors are handled separately by the task's retry policy. A missing acknowledgement can follow an accepted write, so use a durable business identity for side effects.

# detail-async-result

Use the result handle to retrieve the typed output of a background job. A report task that returns a string can return a reference to the completed report.

## Wait for a result

Pass the handle from `Delay` and the caller's context. A short deadline keeps a slow job from holding the request open indefinitely.

{{snippet examples/showcase/recipes/documentation/operations_test.go async-result-wait}}

Read the string only when the error is nil. If the wait expires, keep the job ID and check its state later. Timing out the wait does not revoke the job. Use `Snapshot` to show status without waiting for completion.

# detail-async-testing-periodic

Test a schedule without sleeping for a real minute. Give the in-memory store a clock you control and use a signature from a registered task.

## Create the first revision

Import `github.com/Newton-School/gogo/async/testing` as `fakes`. This fixture creates a schedule whose first occurrence is one minute after the initial time.

{{snippet examples/showcase/recipes/documentation/operations_test.go periodic-test}}

The expected revision is zero because the schedule is new. For an end-to-end test, keep the store in the fixture, advance the same clock, tick Beat and inspect the resulting intents.

<details>
<summary>Complete example with a worker and a controlled clock</summary>

{{code async/testing/periodic_example_test.go}}

</details>
