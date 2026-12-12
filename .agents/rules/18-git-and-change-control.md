# Keep each change reviewable

**Use before starting work, committing, publishing or modifying a shared checkout.**

## Before editing

Check `git status --short --branch`, the current branch, upstream and relevant diff. Fetch the remote default branch before new work and fast-forward when safe on that branch. Preserve existing commits and unrelated changes. Work on the current branch unless explicitly directed otherwise.

## Conventions

- Keep each checkpoint focused and verified. Stage owned paths or hunks explicitly. Review `git diff --cached` for accidental files, local paths, credentials, generated noise and unrelated edits.
- Use an imperative commit title with capitalized main words and no category prefix. Keep changes to shared files scoped to the requested behavior.
- Obtain explicit authorization for pushing, opening a PR, switching branches or worktrees, rewriting history and destructive Git operations. An instruction to push a fix grants no release authority.
- Use the release skill only when explicitly asked to release Gogo. Respect immutable tags and published module versions.

## Example

If another contributor has changes in `go.work`, stage just the intended hunk. A broad `git add -A` could publish their local replacement or an unrelated experiment.

## Verify

Run `git diff --check` and `git diff --cached --check` as applicable. Compare the requested scope with the final status. After a requested push compare the remote ref with the intended commit.
