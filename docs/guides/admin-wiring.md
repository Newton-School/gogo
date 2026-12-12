# Set up Admin

Give staff a place to manage products, users and groups. Admin runs inside your web application. It uses your database, authentication policy and session store to decide which records each person can view or change.

## Start with the executable example

Start the [showcase](showcase.md) and create its first administrator. Run these commands from the showcase directory.

```sh
docker compose up --build -d --wait
docker compose run --rm --no-deps web createadmin
docker compose run --rm --no-deps web credentials
```

Keep the bootstrap credentials from the last command private. Open [the Admin login](http://localhost:8000/admin/login/), sign in, and open Products. The showcase gives verified staff superusers access to a single organization. Add tenant and object checks before adapting it to a shared application.

## Install in your client

```sh
go get github.com/Newton-School/gogo/admin@v1.0.0-alpha.4
```

For Redis sessions, also install the matching `connectors/redis` module. Add a private `GOGO_SECRET_KEY` (at least 32 bytes) and `GOGO_REDIS_URL` to your client settings in addition to PostgreSQL. The URL selects a dedicated Redis database, for example `/1`. When upgrading from alpha.1, follow [the Redis upgrade notes](connectors.md#redis-databases). Match keys in `.env.example` without copying secrets. A new environment variable alone does not open its service.

## Understand each file's job

| File in the example | Responsibility | Change for your application |
| --- | --- | --- |
| `config/apps.go` | Register business models, auth/content-type/Admin schemas and migrations | Your installed apps and schemas |
| `config/connections.go` | Open PostgreSQL and selected Redis role connections; close them on exit | Your DSNs, runtime resources and model registry |
| `config/accounts.go` | Build the account-aware Admin store and current staff policy | Tenant/organization/record scope and permitted account changes |
| `apps/catalog/admin.go` | Declare editable models and per-model behavior | Your fields, actions, relations and hooks |
| `config/urls.go` | Construct site, auth views and middleware; mount routes | Your public routes and branding |
| `config/commands.go` | Explicit bootstrap administrator creation | Your provisioning workflow; never reset users on startup |
| `config/settings.go` | Select required resources and register commands | Only resources each role needs |

These files belong to the showcase. Replace its module path with your own, remove the Fieldlab examples and keep only the routes and services your app needs. The [project structure guide](structure.md) explains which files the generator supplies.

## Register schemas before applying migrations

Register the content types, account models and Admin log schema in the app registry and the ORM. Inside the accounts app’s registration function, add the corresponding migrations in dependency order.

{{snippet examples/showcase/config/apps.go admin-migrations}}

<details>
<summary>See the full app and model registries · config/apps.go</summary>

{{code examples/showcase/config/apps.go}}

</details>

Run `go run manage.go migrate --plan` and inspect the plan before `go run manage.go migrate`. The showcase supplies its own `seed` and `createadmin` commands. Decide how to provision accounts and synchronize permissions in your application.

## Construct the account-aware store

Check the persisted account before granting access. This example rejects anonymous, inactive and non-staff accounts. It rechecks the current authorization version so a revoked session cannot keep using an older grant.

{{snippet examples/showcase/config/accounts.go staff-policy}}

<details>
<summary>See the complete account store and policy · config/accounts.go</summary>

{{code examples/showcase/config/accounts.go}}

</details>

Apply the check to `QueryScope` for reads and `ValidateWrite` for mutations. In a multi-tenant app, the read predicate must also limit the queryset to the current tenant. Validate both the proposed record and its relations before allowing a write.

## Mount login, staff pages, and session middleware

Pass the account store and signer to `admin.NewSite`. Use `catalog.RegisterAdmin` to make the product screens available. The signer comes from the private project key and `production` controls the secure cookie setting.

{{snippet examples/showcase/config/urls.go site-config}}

<details>
<summary>See login, logout, password changes and the full HTTP handler · config/urls.go</summary>

{{code examples/showcase/config/urls.go}}

</details>

Mount the site at `/admin/` with separate routes for login, logout and password changes. Apply middleware in request order.

1. Validate the host, set response headers and enforce a request timeout.
2. Load the signed session before resolving the current account.
3. Load flash messages and dispatch the request to the registered route.

The site checks CSRF on mutations. Test those checks alongside the [account permissions](detail-admin-accounts.md) and [model configuration](admin.md).

## Verify the boundaries

1. Signed-out requests cannot view model data.
2. A successful login uses the configured account store, not a hardcoded principal.
3. Invalid CSRF prevents changes.
4. Your policy denies unauthorized models and object IDs even if URLs are guessed.
5. Creating/changing a Product updates PostgreSQL; reloading the page retains the change.
6. Disabling a staff account or changing grants takes effect through current account checks.

Next: [customize lists, forms, and actions](admin-customization.md). For exact hooks and support limits, use [the Admin option map](admin.md#feature-and-option-map).
