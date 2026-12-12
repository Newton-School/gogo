# Inspect the artifacts a client receives

**Use when changing module boundaries, generators, embedded assets, Docker inputs, the contributor harness or a release.**

## Before editing

List each affected output. Compare the real module ZIP, generated project and executable with the source tree. Check `go:embed` paths, nested modules, symlinks and Docker copy rules.

## Conventions

- Keep tooling dependencies in `.agents/go.mod`, outside the product workspace. Root `AGENTS.md` links to `.agents/AGENTS.md`, `CLAUDE.md` links to `AGENTS.md` and `.claude` links to `.agents`. Use relative links. Keep rules and skills in that single tree.
- Keep contributor instructions and workflows out of public modules, scaffolds, client images and runtime embeds. Use narrow input lists. Directory names beginning with a dot and Git export rules alone do not guarantee Go module exclusion.
- Keep runtime assets and licenses inside their owning module. Preserve public URLs when changing their on-disk layout. Keep workspace overrides out of released manifests.

## Example

Go omits nested `vendor/` trees. Admin stores packaged widget assets under `vendor-assets/` and serves the original URLs via `admin/django_assets.go`. A checkout-only HTTP test missed an installed-client failure.

## Verify

Run `make check-harness` and `make test-modules`. Inspect the generated consumer after app and service creation. For a release also inspect downloaded ZIPs, run the installed CLI and compare required asset contents. Verify any changed image with its real build context.
