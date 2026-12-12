# Your first project

Build a storefront that serves JSON at `GET /catalog/`. You’ll create a project, register a catalog app, store its product schema in PostgreSQL and verify the HTTP response. In the [API tutorial](tutorial-api.md) you’ll return published products from the database.

## Before you start

Use Go 1.26.12 or later and a terminal with Go’s executable directory on `PATH`. You’ll need an empty PostgreSQL database for step 2. [Installation](installation.md) includes a Docker Compose file if you need one.

Start in your own projects directory outside the Gogo repository. This keeps your application independent of the framework’s development `go.work` file.

## 1. Install and create

```sh
go install github.com/Newton-School/gogo/cmd/gogo@v1.0.0-alpha.4
gogo startproject storefront --module example.com/storefront
cd storefront
go mod tidy
go run manage.go startapp catalog
```

If you ran these commands on the introduction page, continue with step 2. The pinned version keeps the generator and project on the [same release](compatibility.md).

`startproject` creates the project. `startapp` adds `apps/catalog/` and registers the app in `config/apps.go`. From now on, use `manage.go` to run commands with your project’s settings and apps.

```text title="Files you’ll use"
storefront/
├── apps/catalog/
│   ├── models.go
│   └── urls.go
├── config/apps.go
├── go.mod
└── manage.go
```

## 2. Configure PostgreSQL

Use your own empty database or [start PostgreSQL with Docker](installation.md#start-postgresql-with-docker). The generator creates a private `.env` and a shareable `.env.example`. Edit the existing database setting in `.env`.

```dotenv
# Database: replace the placeholders with your local database credentials.
GOGO_DATABASE_URL=postgres://YOUR_USER:YOUR_PASSWORD@127.0.0.1:5432/storefront?sslmode=disable
```

Replace the placeholders with your local credentials. Keep private values out of `.env.example`. The generated project selects only the database, so `GOGO_DATABASE_URL` is its only required setting. Use `sslmode=disable` only for local development. See [production connections](connectors.md) for deployment.

## 3. Declare a model

Replace `apps/catalog/models.go` with the following code. The struct holds a product in memory. Its `Schema` method tells Gogo how to store each field.

{{code docs/snippets/catalog/models.go}}

Use decimal strings for exact prices. `WithStructField` maps the public schema name to the actual Go struct field while keeping the database column name unchanged. `models.Base` holds the model's persistence state.

## 4. Generate and migrate

```sh
go run manage.go generate
go run manage.go makemigrations catalog
go run manage.go check
go run manage.go migrate --plan
```

`generate` writes typed field references and registrations. `makemigrations` creates migration source and updates the migration registry. Read the generated migration and confirm the plan includes your catalog changes. Apply them with the next command.

```sh
go run manage.go migrate
```

After applying a migration, keep its history intact. For future changes, edit the model and generate another migration.

## 5. Add a URL

Replace `apps/catalog/urls.go` with this file. The app already calls `Routes()` when it registers URLs.

{{code docs/snippets/catalog/urls.go}}

`urls.Path` connects a GET request to the handler. The handler returns a fixed JSON object, so you can test routing before you insert products.

## 6. Run and verify

```sh
go run manage.go runserver
```

Leave the server running. Open [the catalog route](http://127.0.0.1:8000/catalog/) or use a second terminal.

```sh
curl -i http://127.0.0.1:8000/catalog/
```

Expect HTTP `200 OK` with this JSON body.

```json title="GET /catalog/"
{"app":"catalog"}
```

For a 404, check the trailing slash, the route in `Routes()` and the app registration in `config/apps.go`.

To reload changes automatically on Linux or macOS, stop the first server with Ctrl+C and restart it with `--reload`.

```sh
go run manage.go runserver --reload
```

After changing a model, verify the generated source, migrations and tests in a second terminal.

```sh
go run manage.go generate --check
go run manage.go makemigrations catalog --check
go test ./...
```

## Continue this project

[Run and compile the application](running.md), then [connect your product to the API](tutorial-api.md). You’ll insert sample records and check that private drafts stay hidden. Finish by [packaging the application with Docker](docker.md).

## Feature guides

- [Query and save Product records](queries.md).
- [Expose a scoped API](api.md).
- [Register Product in Admin](admin.md).
- [Run a background task](async.md).
- [Understand alpha limitations](compatibility.md).
