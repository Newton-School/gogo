# Run the showcase

Explore a working application with PostgreSQL, a product API, staff accounts, forms and background jobs. Docker Compose starts the web process, a Redis worker and a scheduler. Use the links below to test each feature in the running application.

## Start locally

Use the `v1.0.0-alpha.4` checkout to match these examples. In workspace mode the application builds against the framework in that checkout. Its `go.mod` pins the same release for all six modules.

From the repository root, run the following commands.

```sh
cd examples/showcase
docker compose up --build -d --wait
```

The first build needs network access and the complete repository checkout. Compose supplies a filtered repository-root build context, not host secrets or `.env` files. Startup generates private random credentials, starts the databases, runs a separate check/migrate/seed job, then starts web and worker processes. No host `.env` editing is required for this Docker path.

| URL | What to try |
| --- | --- |
| [Home](http://localhost:8000/) | Navigate the sample |
| [Fields](http://localhost:8000/fields/) | Inspect model/form/widget support and limitations |
| [Forms](http://localhost:8000/forms/) | Submit valid and invalid form values; no persistence |
| [Products API](http://localhost:8000/api/v1/products/) | Published-only, read-only catalog |
| [OpenAPI](http://localhost:8000/api/schema/) | Inspect the declared API |
| [Admin](http://localhost:8000/admin/) | Sign in after creating the administrator |

## Create the administrator

```sh
docker compose run --rm --no-deps web createadmin
docker compose run --rm --no-deps web credentials
```

The second command explicitly displays bootstrap credentials. Do not share its output. Re-running `createadmin` refuses to overwrite an existing account.

## Submit background work

```sh
docker compose run --rm --no-deps web demoasync task
docker compose run --rm --no-deps web demoasync group
docker compose run --rm --no-deps web demoasync chain
docker compose run --rm --no-deps web demoasync chord
```

The independently running worker consumes these tasks. A submission timeout is not a revocation of accepted work.

## Stop or rebuild

`docker compose down` stops the sample while preserving its named volumes. Re-run `docker compose up --build -d --wait` to rebuild and start it. Removing volumes destroys sample data and credentials; do not remove only the credential volume while retaining the database.

If these volumes were created by the prefixed-key alpha, read [the Redis cutover notes](connectors.md#upgrade-from-prefixed-keys) first. The update does not migrate or delete their existing Redis keys.

> This is a local development profile, not a production scaling template. The alpha's development Redis checks require loopback, so the services share a container network namespace. Only the local HTTP port is published.

## Coverage {#find-the-implementation}

Use [field references](model-fields.md), [form examples](forms.md), [serializer examples](api.md) and [Async recipes](async-recipes.md) to explore each feature. The example distinguishes real persistence, executable recipes, compile-only examples and descriptor-only fields. Those are different evidence levels, not interchangeable claims of support. Follow [installation](installation.md) and [running](running.md) for the native project workflow.
