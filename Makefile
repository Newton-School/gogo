SHELL := /bin/bash

.DEFAULT_GOAL := help

.PHONY: help test test-js test-modules test-integration audit-dependencies vet build
help:
	@printf '%s\n' \
		'Gogo contributor commands' \
		'' \
		'Usage: make <command> [VARIABLE=value]' \
		'Run make without a command to show this help.'
	@printf '\n%s\n' 'Build and quality:'
	@printf '  %-22s %s\n' \
		'build' 'Compile all workspace modules' \
		'vet' 'Run Go static analysis across workspace modules' \
		'audit-dependencies' 'Scan Go dependencies for vulnerabilities (requires network)'
	@printf '\n%s\n' 'Tests:'
	@printf '  %-22s %s\n' \
		'check-harness' 'Check contributor instructions, Go formatting and distribution boundaries' \
		'check-compatibility' 'Compare public APIs and run the previous release application (optional BASELINE_TAG)' \
		'test' 'Run Admin JavaScript tests and Go tests with the race detector' \
		'test-js' 'Run Admin JavaScript tests only' \
		'test-modules' 'Check isolated module packaging and generated-client compatibility' \
		'test-integration' 'Run integration tests with required PostgreSQL and Redis services'
	@printf '\n%s\n' 'Documentation:'
	@printf '  %-22s %s\n' \
		'docs-dev' 'Install dependencies and start docs at http://127.0.0.1:3000' \
		'docs' 'Build the configured site, or preview DOCS_VERSION=vX.Y.Z or working' \
		'docs-site' 'Validate and build all selected editions for GitHub Pages' \
		'docs-snapshot' 'Save a selected release snapshot to OUT=/absolute/directory' \
		'docs-serve' 'Preview built docs at http://127.0.0.1:3000 (run make docs first)' \
		'docs-check' 'Install dependencies; test docs and Go examples; build and check links' \
		'docs-install' 'Install pinned documentation dependencies'
	@printf '\n%s\n' 'Help:'
	@printf '  %-22s %s\n' 'help' 'Show this command reference'
	@printf '%s\n' \
		'' \
		'Examples:' \
		'  make docs-dev' \
		'  make test'

# Documentation tooling is isolated from the Go framework and client apps.
.PHONY: docs-install docs-dev docs docs-serve docs-check docs-site docs-snapshot
docs-install:
	npm --prefix docs ci --no-fund

docs-dev: docs-install
	DOCS_VERSION=working npm --prefix docs start

docs: docs-install
	npm --prefix docs run build

docs-serve:
	npm --prefix docs run serve

docs-check: docs-install
	go test ./docs/...
	go test ./examples/showcase/config ./examples/showcase/recipes/...
	DOCS_VERSION=working npm --prefix docs run check

docs-site: export DOCS_TARGET = github-pages
docs-site: docs-check
	@if ! jq -e --slurpfile plan docs/publication.json '.version == $$plan[0].latest' docs/build/version.json >/dev/null; then \
		DOCS_VERSION= npm --prefix docs run build && node --test docs/tests/publication.test.cjs; \
	fi
	npm --prefix docs audit

docs-snapshot:
	@test -n "$$OUT" || { echo "Set OUT to an existing output directory"; exit 1; }
	python3 docs/generate.py
	python3 docs/publication.py snapshot --out "$$OUT"

# Contributor workspace checks; public modules are independently tested below.
MODULE_PACKAGES := ./... ./admin/... ./async/... ./connectors/postgres/... ./connectors/redis/... ./async/redis/... ./examples/services/... ./tests/integration/...

test: test-js
	go test -race $(MODULE_PACKAGES)

# Contributor-only JavaScript contracts; no browser, npm install or module dependency.
test-js:
	node --test admin/tests/*.test.cjs

vet:
	go vet $(MODULE_PACKAGES)

build:
	go build $(MODULE_PACKAGES)

# Isolated module packaging and generated-client compatibility.
test-modules:
	go run ./scripts/test-modules

# Keep contributor dependencies outside the framework workspace.
.PHONY: check-harness check-compatibility
check-harness:
	GOWORK=off go -C .agents test -count=1 -skip '^TestCompatibility$$' .

check-compatibility:
	GOWORK=off go -C .agents test -count=1 -run '^TestCompatibility$$' -v .

# Explicit network-backed security audit; pin the scanner, not its live database.
# The scanner remains a contributor tool, outside all public module requirements.
audit-dependencies:
	go run golang.org/x/vuln/cmd/govulncheck@v1.7.0 -show verbose $(MODULE_PACKAGES)

# Real services in owned disposable fixtures; unsupported tooling fails this gate.
test-integration:
	GOGO_TEST_REQUIRE_SERVICES=1 go test -race -count=1 ./tests/integration/...
