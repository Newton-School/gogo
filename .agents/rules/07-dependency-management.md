# Keep each module independently usable

**Use before importing a new package, changing a module version or updating a toolchain.**

## Before editing

Check the standard library, dependencies already used by the owner, and the cost of adding the dependency to a consuming app. Inspect maintenance, licensing, supported platforms and the minimum Go version.

## Dependency policy

- Add a dependency in the smallest module that uses it. Explain the capability it supplies and whether it ships to clients. Keep contributor tools and documentation dependencies outside the six public module manifests.
- Use Go and npm tooling for dependency changes. Inspect the resulting manifest and checksum diff. Keep local replacements in the developer workspace or a disposable test. Preserve checksum verification for third parties.
- Align related module pins, scaffold templates, example images, tests, notices and installation guidance when their requirements change. Preserve historical release notes.
- Pin tooling used for repeatable checks. Review the affected dependency paths before applying a broad updater or transitive override.

## Example

A Redis driver belongs with the Redis connector. Importing it into a core interface would install it for PostgreSQL-only users. Compare `go.mod` with `connectors/redis/go.mod` and `async/redis/go.mod`.

## Verify

Inspect `go mod graph` and `go mod why -m` from the owner. Run isolated module tests and the applicable audit. Distinguish reachable findings from advisories in unused module packages. For documentation changes use a clean npm install, `npm --prefix docs audit` and `make docs-check`.
