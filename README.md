# Gogo

Gogo is a Go framework for building web applications and services. Define models,
generate migrations, query PostgreSQL and serve HTTP APIs in one project.
Install **Admin** for staff interfaces or **Async** for background jobs and scheduled work.

**Current preview** · [v1.0.0-alpha.4](https://github.com/Newton-School/gogo/releases/tag/v1.0.0-alpha.4)
· [Release notes](releases/v1.0.0-alpha.4.md)
· [Compatibility and upgrades](docs/guides/compatibility.md)

## Create a project

Use Go 1.26.12 or later. Run these commands outside the framework checkout.
Pin the preview explicitly because `@latest` can resolve to the older, incompatible
release line.

```sh
go install github.com/Newton-School/gogo/cmd/gogo@v1.0.0-alpha.4
gogo startproject storefront --module example.com/storefront
cd storefront
go mod tidy
go run manage.go startapp catalog
go run manage.go help
```

You now have a project with an app registered in `config/apps.go`.
Follow [installation](docs/guides/installation.md) to start a dedicated PostgreSQL
database and set `GOGO_DATABASE_URL` in the generated private `.env` file.
Then run the project checks and start the development server.

```sh
go run manage.go check
go run manage.go runserver
```

Open [the local application](http://127.0.0.1:8000/). Keep credentials out of
version control and use `.env.example` to document the required settings.

## Documentation

Read the [Gogo documentation](https://newton-school.github.io/gogo/) for the
guides, searchable package reference and tested examples. To preview the
documentation for your checkout, run these commands from the repository root.

```sh
make docs
make docs-serve
```

Open the [local preview](http://127.0.0.1:3000/). The documentation build uses
Go, Python 3.10+, npm and Node.js 20.19+ on the 20.x line or 22.12+.
The site runs locally without a database, Redis or application credentials.
See the [documentation guide](docs/README.md) for live editing and verification.

| Section | Start here |
| --- | --- |
| Docs | Follow the storefront tutorial from a first model through a database-backed API and a Docker image. Explore routing, forms, templates, authentication and storage. |
| Admin | Register a model, protect the staff interface, customize forms and lists, and manage accounts. |
| Async | Register a task, start a worker, handle retries, compose workflows and inspect the dashboard. |

## Run the showcase

The [showcase application](examples/showcase/README.md) combines a public catalog,
forms, an authenticated Admin site, Redis sessions, a worker, a scheduler and
a task dashboard. Use the full matching checkout and Docker Compose v2.

```sh
cd examples/showcase
docker compose up --build -d --wait
```

Try the [products API](http://localhost:8000/api/v1/products/) or follow the
[showcase setup](examples/showcase/README.md#run-locally-with-docker) for staff access.
The [coverage map](examples/showcase/COVERAGE.md) distinguishes working examples,
compile-only recipes and remaining limitations.

For independent deployments, use [the services example](examples/services/README.md)
to share domain code across binaries with their own resources and build targets.

## Contributor checks

Run `make help` for the complete command list. The workspace uses the Go toolchain
declared in each module. Admin JavaScript tests use Node.js 20+ built-ins.

| Command | What it checks |
| --- | --- |
| `make test` | Workspace tests with the race detector and Admin JavaScript tests |
| `make test-js` | Admin JavaScript tests in isolation |
| `make test-modules` | All six public modules and a generated client with workspace overrides disabled |
| `make test-integration` | PostgreSQL and Redis behavior using owned disposable fixtures |
| `make vet build` | Static checks and compilation |
| `make docs-check` | Go examples, tutorial clients, documentation coverage, production build, search and links |
| `make audit-dependencies` | Pinned Go vulnerability scanner against the workspace and selected standard library |

Integration tests require supported PostgreSQL and Redis tooling. Check for skipped
services before reporting coverage. Independent module tests use the packaged
framework sources and the configured `GOPROXY` for third-party dependencies.
A file proxy can supply cached artifacts during an outage. The tests still use
a fresh module cache and verify checksums. Identify cached runs in test reports.

The dependency audit queries the live Go vulnerability database. Record the
revision and Go toolchain with the results. Reachable vulnerabilities fail the
check. Verbose output can also mention unused packages in required modules.
