---
name: release
description: Prepare, publish, resume or verify a Gogo release across six Go modules, GitHub CLI assets and GitHub Pages documentation. Use for explicit Gogo release requests, including release readiness checks. Keep reviews read-only and publish only when requested.
---

# Release Gogo

Read the root rules, especially 06, 07 and 15–19. Run from the repository root. Keep artifacts and download caches in a new temporary directory outside the checkout. Never use a client's checkout, configuration or database as a fixture.

## 1. Establish scope and baseline

- Distinguish a readiness report, preparation only and authorized publication. Stop at the requested boundary. For a review, skip mutations and report which publication gates remain. A push alone grants no release authority.
- Check `git status --short --branch`, `git fetch origin --tags`, `git ls-remote --tags origin` and `gh release list`. For publication verify authenticated repository access, a clean current `master` and no unintegrated remote work. Never switch branches or discard unrelated changes.
- Use the requested semantic version. If unspecified, infer the next version only when the release line and scope are unambiguous. Confirm an ambiguous target before writing version files. Never promote an alpha to stable implicitly. Compare tags, including prereleases, on the same implementation line. The older v0 stable line is a different implementation.
- Record the previous root tag as `BASELINE_TAG`. Review its release notes, assets and full diff through the candidate, especially client defaults, exported symbols, generated projects, persisted data and upgrade order. Check each intended tag and the GitHub release for collisions before editing. Follow the recovery rules below for an existing publication.
- When no version is specified, use the highest impact since that baseline. On a stable line, increment patch for compatible fixes, minor for compatible additions and major for a breaking contract. A v2+ major also needs a Go module path migration and a client upgrade plan before publication. On a prerelease line, advance the existing prerelease counter unless a channel change is requested. Explain the choice with evidence from the diff. Never silently skip a failing compatibility check.

### Ask how to publish the documentation

For every new release, including patches and prereleases, read [publication.json](../../../docs/publication.json) and the [publishing guide](../../../docs/README.md#publish-on-github-pages) before editing files. Show the current main version and the proposed tag. Unless the owner already chose for this specific release, ask and **wait for an answer before starting step 2**.

> For `$TAG`, should I replace the main documentation only, or also save a separate version with its own permanent URL?

- **Replace only** updates `latest` to the new tag. It adds no snapshot or version menu entry for this release.
- **Keep a separate version** updates `latest` and adds the new tag to both `published` and `store`. It gets a permanent URL and a release archive.

Both choices preserve existing tagged editions. If the outgoing main version has no snapshot, mention in the same question that it will no longer be available on the site. Honor explicit alternatives such as storing an archive only or skipping documentation publication.

Never infer a choice from the version number, a previous release or silence. Skip this question for read-only reviews, docs-only updates and retries of an already decided release.

## 2. Prepare one version

Use `VERSION` without the leading v and `TAG=v$VERSION`. All six modules share that version. Never include a subdirectory prefix in a Go requirement.

1. Set `internal/version/version.go`. Align public, example and integration module requirements and `go.work` versioned replacements. Keep local replacements out of published manifests. Check CLI output and generated project pins.
2. Search for the previous version with `git grep -F`. Update current README files, guides, installation commands for each module, examples and third-party notices. Review the introduction, troubleshooting and compatibility guidance for channel changes, especially when leaving preview. Preserve historical notes and migration examples. The docs generator reads `internal/version.Module`. If the website version differs, run `npm --prefix docs version "$VERSION" --no-git-tag-version --ignore-scripts` and review both package files.
3. Apply the owner's choice from step 1 to `docs/publication.json`. Every tag in `published` must also be in `store`. Confirm that any selected older editions have verified archives. If the new tag is absent from all three fields, ship the framework without a docs upload or deployment.
4. Add the changelog entry in `releases/$TAG.md` covering verified changes since the baseline, installation and upgrade commands, supported platforms, compatibility, required data or configuration steps and known limits. Use this file verbatim for GitHub. Keep it free of local paths and private decisions.
5. Review the scoped diff and commit verified changes in small checkpoints. Recheck the final clean commit, recording `SHA=$(git rev-parse HEAD)`. Any change to that commit invalidates the previous artifact verification.

## 3. Verify the release candidate

Use the repository toolchain and isolated dependencies. Require success for every applicable gate before publication. Investigate failures and skipped service tests.

```sh
make check-harness
make check-compatibility BASELINE_TAG="$BASELINE_TAG"
make vet build
GOFLAGS=-count=1 make test
go test -race -count=1 ./examples/showcase/...
make test-integration
make test-modules
make docs-site
jq -e --arg tag "$TAG" --arg sha "$SHA" \
  '.version == $tag and .sourceRevision == $sha' docs/.generated/coverage.json
make audit-dependencies
go run ./cmd/gogo version
```

Use disposable PostgreSQL 16+ and Redis 7.2+ fixtures for integration and affected connector suites. Scope provider test settings to those commands. Verify docs and generated examples at the final revision. Check the old application and a fresh install, including independent service generation and Admin's embedded assets. Examine audit findings and migration or rollback requirements. Never weaken a check to force a release.

## 4. Build and inspect the selected assets

Set `OUT` to an empty absolute temporary directory. From clean `$SHA` build these six files with the pinned Go toolchain.

```sh
set -eu
for os in darwin linux windows; do
  for arch in amd64 arm64; do
    file="gogo_${VERSION}_${os}_${arch}"
    if [ "$os" = windows ]; then file="$file.exe"; fi
    CGO_ENABLED=0 GOOS="$os" GOARCH="$arch" go build -trimpath -o "$OUT/$file" ./cmd/gogo
    go version -m "$OUT/$file"
  done
done
```

Verify each target, clean source revision and dependencies. Run the host binary's `version` and `startproject` commands. Check the raw version and pins. Ensure binaries and generated files contain no contributor instructions or local paths.

Build `licenses.txt` following the preceding asset's format. Include the tag, source revision, toolchain, Gogo license, Go license and actual bundled third-party versions, licenses and patent grants. Determine dependencies from the new binaries and module sources. Run `make docs-snapshot OUT="$OUT"`. This creates `gogo-docs-$TAG.tar.gz` only for a tag in `store`. Check the archive's coverage metadata against the exact tag and commit. Confirm the generated guides, sidebars and routes are present.

```bash
assets=("$OUT"/gogo_* "$OUT/licenses.txt")
if jq -e --arg tag "$TAG" '.store | index($tag) != null' docs/publication.json >/dev/null; then
  assets+=("$OUT/gogo-docs-$TAG.tar.gz")
fi
(cd "$OUT" && shasum -a 256 "${assets[@]##*/}" > checksums.txt && shasum -a 256 -c checksums.txt)
assets+=("$OUT/checksums.txt")
```

Verify eight files for a normal release or nine with a selected archive. Never attach unselected files.

## 5. Publish only on explicit release authority

Recheck `origin/master`, clean status and `HEAD` against the validated SHA. For a fresh release use Bash and create annotated tags at that one commit. Push only the named refs, atomically.

```bash
set -eu
refs=()
for prefix in '' admin/ async/ async/redis/ connectors/postgres/ connectors/redis/; do
  tag="$prefix$TAG"
  git tag -a "$tag" "$SHA" -m "Release Gogo $tag"
  refs+=("refs/tags/$tag")
done
```

Before pushing, inspect `go version -m` for each binary. Go may have embedded a development pseudo-version before the tags existed. If so, rebuild all six from the same clean commit with the local tags present. Require the main module to report `$TAG`, `vcs.revision=$SHA` and `vcs.modified=false`. Recheck the host CLI and generated pins. Regenerate the checksum manifest and verify every entry against the final files before pushing.

```bash
git push --atomic origin "$SHA:refs/heads/master" "${refs[@]}"
```

Verify all six remote tags peel to `$SHA`. Use `gh release create "$TAG" --verify-tag --title "Gogo $TAG" --notes-file "releases/$TAG.md" "${assets[@]}"` with `--prerelease --latest=false` for prereleases or `--latest` for a new current stable version. Publish only the root GitHub release.

Only a tag selected as `latest` or in `published` triggers a site deployment. The release event checks the selection automatically. The release event queues a run on `master` for the GitHub Pages environment. That run builds the tagged commit. Do not start a second publication or deploy client applications.

## 6. Verify delivery and recover safely

- Compare `gh release view` with the intended channel, notes and all selected filenames. Download the published files into another empty directory. Compare the local and published manifests, verify all listed hashes and run the downloaded host CLI.
- With `GOWORK=off`, an empty module cache and a temporary `GOBIN`, download each public module via `go mod download -json MODULE@$TAG`. Inspect versions, checksums, ZIP contents and revision when available. Verify required Admin assets and exclusion of contributor files. Install `github.com/Newton-School/gogo/cmd/gogo@$TAG`, run `gogo version` and test a new project, app and service against published dependencies with no local replacements.
- For proxy lag, retry with bounded delays. Report direct availability separately from proxy availability. Never disable checksum verification, move a tag, overwrite a published asset or reuse a version for changed source.
- On resumption compare local and remote tag targets, release state and hashes first. Reuse verified matches. Complete only missing authorized steps at the same SHA. Stop on a conflicting tag or asset and report what needs a new version. Never rerun the fresh tag loop blindly.

### Verify the documentation

For a release outside `latest` and `published`, confirm the release workflow intentionally skipped deployment and stop the site checks. Report any archive uploaded separately. Otherwise find the `workflow_dispatch` run titled `Publish docs for $TAG at $SHA` created by this release. The initial queue run alone does not confirm deployment. Allow time for dispatch and inspect the release event run if the publishing run is missing.

```sh
gh run list --workflow publish-docs.yml --event workflow_dispatch \
  --json databaseId,displayTitle,status,conclusion,createdAt,url
```

Set `RUN_ID` to the matching run's `databaseId`. Require success and verify the deployed content.

```sh
gh run watch "$RUN_ID" --exit-status
SITE=https://newton-school.github.io/gogo
curl -fsSL "$SITE/versions.json?rev=$SHA" | jq -e --slurpfile expected docs/build/versions.json '. == $expected[0]'
if jq -e --arg tag "$TAG" '.latest == $tag' docs/publication.json >/dev/null; then
  curl -fsSL "$SITE/docs/installation/" | grep -F "gogo/cmd/gogo@$TAG" > /dev/null
fi
if jq -e --arg tag "$TAG" '.published | index($tag) != null' docs/publication.json >/dev/null; then
  curl -fsSL "$SITE/docs/$TAG/installation/" | grep -F "gogo/cmd/gogo@$TAG" > /dev/null
fi
```

If publication failed, inspect the logs and the current site first. Retry a transient failure with `gh run rerun "$RUN_ID"` only while this is still the intended version and no newer site would be overwritten. If dispatch failed and no publishing run exists, use `gh workflow run publish-docs.yml --ref master -f release_tag="$TAG" -f release_sha="$SHA"` after verifying the published release and tag. Never recreate a release to retry its docs. For fixes requiring new source, follow the [docs-only publication instructions](../../../docs/README.md#publish-on-github-pages) with authorization.

Report version, SHA, six tag targets, test and audit results, GitHub release, assets, clean install outcome, Pages run and public site URL. Report failed or pending documentation separately even when the release itself succeeded.
