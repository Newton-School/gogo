# Configure only the resources a caller selects

**Use when adding settings, defaults, runtime resources, examples or container configuration.**

## Before editing

Trace a setting from its typed declaration to the consuming command, service or adapter. Check which callers can start without that resource and which values are sensitive.

## Conventions

- Declare framework settings in `core/conf` or the owning extension schema. Use the existing loader and typed accessors. Keep application-specific values in the application. The framework root has no runtime `.env` files.
- Validate required values before opening selected resources. Keep help, generation and unrelated services usable without credentials. Keep runtime secrets out of binaries, build arguments and generated defaults.
- Generate matching grouped `.env` and `.env.example` files for applications. Track only safe templates. Use empty placeholders for required secrets. Keep ignore entries grouped by purpose.
- Keep schema, validation, generated templates, affected examples and configuration descriptions synchronized. Preserve URL-based Redis database selection.

## Example

`GOGO_REDIS_URL` in `core/conf/defaults.go` uses `RequiredFor: []string{"redis"}`. A global environment check in an imported package would make even a database-only command depend on Redis.

## Verify

Test missing, malformed, explicitly configured and unselected cases. Confirm errors redact values and invalid input opens no resources. See `core/conf/conf_test.go` and `core/management/management_test.go`.
