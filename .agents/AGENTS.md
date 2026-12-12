# Contributing to Gogo

Follow the owner's current request. Work in source, tests and documentation without a separate specification process. Treat existing applications and their data as production dependencies.

## Before editing

- Read rules 00 and 18. Inspect the branch, working tree, real callers and nearby tests. Read every applicable row below before changing its area. Paths are relative to the repository root.
- Keep changes on the current branch. Preserve other people's work. Stage only owned changes in small, verified commits when commits are in scope. Branch changes, worktrees, pushes, PRs, history edits and destructive operations require explicit authorization.
- Keep Core independent, Admin and Async optional, backend contracts public and implementation details private. PostgreSQL and Redis are the initial providers. Preserve public behavior and data unless the owner explicitly requests a change.
- Enforce permissions on the server. Validate untrusted inputs and required configuration. Keep sensitive data and local paths out of code, binaries, logs and generated output. Group environment and ignore files by purpose.
- For requested browser checks use the already-open Chrome browser. Use Playwright or the in-app browser only on explicit request.

## Rules by task

| When working on | Read |
| --- | --- |
| Every change | `.agents/rules/00-engineering-principles.md` and `.agents/rules/18-git-and-change-control.md` |
| Package ownership and imports | `.agents/rules/01-repository-architecture.md` and `.agents/rules/07-dependency-management.md` |
| Go code and generated Go | `.agents/rules/02-go-coding-standards.md` and `.agents/rules/03-naming-and-organization.md` |
| Helpers, options and extension points | `.agents/rules/04-reusability-and-abstractions.md` and `.agents/rules/05-public-api-design.md` |
| Caller-visible behavior and shared paths | `.agents/rules/06-backward-compatibility.md` and `.agents/rules/14-framework-consistency.md` |
| Errors, cancellation and resource ownership | `.agents/rules/08-error-handling.md` and `.agents/rules/09-concurrency-and-lifecycle.md` |
| Trust boundaries, secrets and settings | `.agents/rules/10-security-and-privacy.md` and `.agents/rules/13-configuration-management.md` |
| Storage, schemas, queries and load | `.agents/rules/11-data-integrity-and-migrations.md` and `.agents/rules/12-performance-and-scalability.md` |
| Guides, examples and generated references | `.agents/rules/16-documentation-standards.md` |
| Modules, scaffolding, builds and this harness | `.agents/rules/17-distribution-and-packaging.md` |
| Verification and final review | `.agents/rules/15-testing-standards.md` and `.agents/rules/19-self-review.md` |

## Before finishing

Use `make help` to find checks. Follow rules 15 and 19. Regenerate affected documentation from its source. Review the whole diff and report actual results, unverified behavior and any remaining risks. Distinguish proposals from implemented changes.

When you find a recurring mistake, an undocumented convention or a regression that escaped verification, update the owning rule or example when appropriate. Prefer an automated regression check for behavior a test can enforce.

## Releases

When asked to prepare, publish, resume or verify a Gogo release, follow `.agents/skills/release/SKILL.md` within the requested scope. A readiness review is read-only. A request to commit or push does not authorize tagging or publishing.
