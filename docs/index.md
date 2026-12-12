# Gogo documentation

Build a Go backend with typed models, database migrations and HTTP handlers. Add a staff interface with Admin or move long-running work to an Async worker.

<div className="intro-actions">

[Quickstart →](quickstart.md)
[Installation](installation.md)

</div>

## Create a project {#documentation}

With [Go 1.26.12 or later](installation.md), run these commands in a directory outside the framework checkout. You can explore the generated project before connecting a database.

```sh title="Terminal"
go install github.com/Newton-School/gogo/cmd/gogo@v1.0.0-alpha.4
gogo startproject storefront --module example.com/storefront
cd storefront
go mod tidy
go run manage.go startapp catalog
```

You now have a `storefront` project with a registered `catalog` app. Run `go run manage.go help` to see its commands. Continue the [storefront tutorial](quickstart.md#2-configure-postgresql) to connect PostgreSQL and serve your first route.

## Explore the framework {#what-is-included}

<div className="guide-grid">

- [Models and queries](models.md)
  Define a product schema, migrate it and query published products.
- [HTTP and APIs](tutorial-api.md)
  Map URLs to handlers and control which records appear in a response.
- [Admin](admin-wiring.md)
  Register models and give staff scoped access to view and edit records.
- [Async](async-wiring.md)
  Send a task to a queue, start a worker and inspect the result.
- [Accounts and sessions](auth.md)
  Authenticate a user and check permissions on each request.
- [Deployment](deployment.md)
  Configure a server, run migrations and check readiness.

</div>

See [all features](features.md) for a task directory or [Go packages](packages.md) for exact function signatures and options.

## Choose your modules

New projects include Core and the PostgreSQL connector. Keep the other modules optional. Installing a module makes its packages available to import. Your application controls when it opens connections, mounts routes and starts workers.

| Module under `github.com/Newton-School/gogo` | Use it for |
| --- | --- |
| [Root module](structure.md) | Project layout, CLI, models, ORM, routing and application lifecycle |
| [`connectors/postgres`](connectors.md) | PostgreSQL queries and schema changes |
| [`admin`](admin.md) | Staff forms, lists, filters and actions |
| [`async`](async.md) | Typed background tasks and workflows |
| [`connectors/redis`](connectors.md#redis-databases) | Redis connections, caching and sessions |
| [`async/redis`](async-wiring.md) | Redis-backed queues, results and coordination |

Use the same version for every Gogo module in a project. To add Admin to an existing client, run this from the directory containing its `go.mod`.

```sh
go get github.com/Newton-School/gogo/admin@v1.0.0-alpha.4
```

## Examples

The [storefront tutorial](quickstart.md) follows one application from an empty directory to a [database-backed API](tutorial-api.md) and a [Docker image](docker.md). The [showcase](showcase.md) is a complete application with accounts, Admin, Redis and background workers. Use its `example.com/gogo-showcase` imports when running it unchanged. Replace them with your own module path when adapting an example.

> **Version scope.** This guide covers `v1.0.0-alpha.4`. It is a preview, not a stable 1.0 release. Review [compatibility and upgrades](compatibility.md) before changing a working installation, particularly if you use older Redis keys or UUID account IDs.
