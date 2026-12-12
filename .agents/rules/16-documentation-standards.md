# Document the usable contract

**Use when behavior, configuration, an exported declaration or an example changes.**

## Before editing

Find the owning source via `docs/README.md`. Check existing guides, tested snippets, navigation entries, compatibility notes and example coverage. Keep the root README focused on setup, installation and contributing.

## Conventions

- Explain the smallest useful call, prerequisites, expected result and meaningful failure modes. Describe each new option's default, validation and effects. Show what the framework generates and what the application must register.
- Keep Docs, Admin and Async as the three top-level tabs. Use direct feature names and pages at navigation leaves. Preserve old anchors and redirects. Keep internal source links and contributor instructions out of public guides.
- Edit source guides, metadata and executable examples. Regenerate derived content. Keep generated sites, caches, dependency directories and private examples out of commits.
- Update `examples/showcase/COVERAGE.md` when the demonstrated behavior changes. Distinguish declared, compiled, exercised and unsupported behavior.

## Example

For a new setting, update the schema, `docs/settings-descriptions.json` and the relevant tested usage snippet. A sentence edited only in `docs/build/` disappears on the next generation. Follow the snippet markers in `docs/examples/`.

## Verify

Run `make docs-check`. Check navigation, search and the rendered snippet for a presentation change. Exercise relevant client commands when a tutorial changes.
