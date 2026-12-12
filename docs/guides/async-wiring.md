# Set up a Redis worker

Send a number to a worker, double it and read the result. A producer submits the job to a Redis queue. A worker consumes it and records the outcome in a result store. Both processes use the same [typed task registry](async.md).

> To try the complete example first, [start the showcase](showcase.md) and jump to [running the processes](async-wiring.md#run-two-processes). The `demoasync` command belongs to the showcase.

## Install the three optional modules

```sh
go get github.com/Newton-School/gogo/async@v1.0.0-alpha.4
go get github.com/Newton-School/gogo/connectors/redis@v1.0.0-alpha.4
go get github.com/Newton-School/gogo/async/redis@v1.0.0-alpha.4
```

Set `GOGO_REDIS_URL` in the client, including a dedicated database such as `/1`. Select the `redis` resource for the commands that use it. Read [the Redis upgrade notes](connectors.md#redis-databases) before updating an alpha.1 client. Development Redis must be loopback; use [the showcase's Docker topology](showcase.md) or run Redis locally. Production roles require authenticated TLS and the documented persistence policy.

## Open role-specific connections

Open one Redis connection with `connector.TaskRole` for the broker and another with `connector.ResultRole` for results and workflows. Inside the resource factory, `role` selects the purpose of each connection.

{{snippet examples/showcase/config/connections.go redis-role}}

<details>
<summary>See resource startup and shutdown · config/connections.go</summary>

{{code examples/showcase/config/connections.go}}

</details>

Store the connections as `c.Tasks` and `c.Results`. Close both when the process stops. Keep durable task state separate from an evicting cache. The showcase also opens session and cache connections for its web features.

## Register runtime factories and a producer command

After `catalog.NewTasks()` returns the registered tasks, construct the Redis adapters and pass them to the client. The broker and client agree on the queue name `showcase`. The worker must listen on that queue too.

{{snippet examples/showcase/config/async.go task-broker}}

<details>
<summary>See the client, worker, scheduler and demo command · config/async.go</summary>

{{code examples/showcase/config/async.go}}

</details>

Append `connections.AsyncCommands()` to `Project.Commands` in `config/settings.go`. The worker factory returns these components.

| Component | Why it is there |
| --- | --- |
| Worker | Consume `showcase`, execute registered tasks, commit outcomes |
| Intent relay | Publish committed retries and workflow successors |
| Delayed dispatcher | Make ETA/countdown tasks runnable when due |
| Client | Producer admission and result access |

The checkout showcase also registers a Beat factory and observation ports for the [dashboard](async-dashboard.md). Run `go run manage.go beat` separately for periodic work; Compose starts it automatically. Install the demonstration schedule explicitly with `demoasync schedule`. A result connection alone is not a running scheduler.

## Run two processes

For a native showcase, start the worker in the first terminal.

```sh
go run manage.go worker --queues showcase --concurrency 2
```

Leave the worker running. In a second terminal, submit each type of job.

```sh
go run manage.go demoasync task
go run manage.go demoasync delayed
go run manage.go demoasync group
go run manage.go demoasync chain
go run manage.go demoasync chord
```

If you use Docker, Compose already runs the worker. Submit a task from the web container.

```sh
docker compose run --rm --no-deps web demoasync task
```

The simple task accepts `21` and returns `42`. The task ID confirms admission. If you see an ID but no result, check that the worker is running on `showcase` and uses the same registry and Redis database as the producer.

## Publish from your own handler or service

Once `tasks` and `client` are the initialized values above:

```go
result, err := tasks.Double.Delay(ctx, client, 21)
if err != nil {
    return err
}
taskID := result.Receipt.ID
```

Return the task ID to the caller through your API and query retained results through an authorized path. Do not wait synchronously inside a worker for work on the same pool. For an HTTP request, decide explicitly whether waiting fits the request deadline or the API should return 202.

Retries can repeat side effects. An order/payment/email task needs application-level idempotency; task result fencing alone does not prevent a provider call from happening twice.

Next: [workflow and schedule recipes](async-recipes.md), [recovery](scheduling.md), and [production process separation](deployment.md).
