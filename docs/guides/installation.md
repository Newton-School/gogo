# Install Gogo

Install the Gogo command with Go, then connect your project to PostgreSQL. To explore a complete application first, [run the showcase with Docker](showcase.md).

## Check your tools

Use **Go 1.26.12 or later**. The first project also needs PostgreSQL 16 or later, installed locally or running in Docker with Compose v2. You can add Redis, Admin and Async later.

```sh
go version
```

## Install the project generator

Run the following commands in a terminal with access to your Go module proxy.

```sh
go install github.com/Newton-School/gogo/cmd/gogo@v1.0.0-alpha.4
gogo version
gogo help
```

`gogo version` should print `1.0.0-alpha.4`. The help screen lists commands such as `startproject` and `startapp`. The generator runs on your development machine. A compiled application can run without it.

> **Choosing a version**  Pin the version shown here. The `@latest` selector can resolve to an older, incompatible release. See [compatibility](compatibility.md) before upgrading an existing project.

<details>
<summary>My shell cannot find the gogo command</summary>

```sh
go env GOBIN GOPATH
```

Add the first directory to `PATH`. If the first line is empty, use the `bin` directory inside the second path. In a Unix shell with the default Go installation directory, run the following for the current session.

```sh
export PATH="$(go env GOPATH)/bin:$PATH"
gogo version
```

On Windows, add the directory to your user `Path` and open a new terminal. If the command reports a different version, check which copy your shell resolves with `command -v gogo` or `Get-Command gogo` in PowerShell.

</details>

## Create a dedicated local PostgreSQL database

First [create the storefront project](quickstart.md#1-install-and-create). Return here when you reach database configuration. If PostgreSQL is already available, create a database named `storefront` with its own owner and [set the connection URL](quickstart.md#2-configure-postgresql).

### Start PostgreSQL with Docker

Save the following file as `compose.yaml` in the new `storefront/` directory.

```yaml title="compose.yaml"
name: gogo-storefront
services:
  db:
    image: postgres:18-alpine
    environment:
      POSTGRES_USER: storefront
      POSTGRES_DB: storefront
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD:?Set POSTGRES_PASSWORD in .env}
    ports:
      - "127.0.0.1:5432:5432"
    volumes:
      - database:/var/lib/postgresql
    healthcheck:
      test: [CMD-SHELL, "pg_isready -U storefront -d storefront"]
      interval: 3s
      timeout: 3s
      retries: 20
volumes:
  database:
```

Add a **Local database container** group to the generated `.env` and `.env.example`. Put `POSTGRES_PASSWORD=` in the example, and a private random hex password in `.env`. A password manager or `openssl rand -hex 32` can generate one. Do not reuse it elsewhere or commit it. Compose uses this variable. Gogo ignores non-`GOGO_` keys.

```sh
docker compose up -d db --wait
```

Wait for the `db` service to become healthy. Then edit the **Database** group in `.env`.

```dotenv title=".env"
GOGO_DATABASE_URL=postgres://storefront:YOUR_GENERATED_HEX_PASSWORD@127.0.0.1:5432/storefront?sslmode=disable
```

Replace `YOUR_GENERATED_HEX_PASSWORD` with the same password you just generated. The dotenv loader does not expand variable references inside the URL. Leave the corresponding value in `.env.example` empty.

The published database port is loopback-only. This plaintext connection is for local development. [Production connectors](connectors.md) require verified transport. If port 5432 is already occupied, change the host side to `127.0.0.1:5433:5432` and use 5433 in the native application URL.

## Confirm the installation

Run these commands from `storefront/` with the database running.

```sh
go run manage.go version
go run manage.go check
go run manage.go migrate --plan
```

The version should match your CLI. `check` validates the selected settings and registered checks. `migrate --plan` displays planned changes without applying them. An empty plan is normal before you create your first model.

Continue with [declaring a product model](quickstart.md#3-declare-a-model). If setup fails, check the [troubleshooting guide](troubleshooting.md).
