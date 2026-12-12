"""Select the public edition and immutable, tagged editions of the Gogo docs."""

import argparse
import gzip
import hashlib
import io
import json
import os
from pathlib import Path
import re
import subprocess
import tarfile
import tempfile

DOCS = Path(__file__).resolve().parent
GENERATED = DOCS / ".generated"
TAG = re.compile(r"v(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)(?:-[a-zA-Z0-9]+(?:[.-][a-zA-Z0-9]+)*)?")
PAGE = re.compile(r"content/[a-z0-9-]+\.md")
METADATA = {"routes.json", "sidebars.json", "coverage.json"}
MAX_BYTES = 64 * 1024 * 1024


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path, data):
    path.write_text(json.dumps(data) + "\n", encoding="utf-8")


def tag(value):
    if not isinstance(value, str) or not TAG.fullmatch(value):
        raise ValueError(f"Invalid Gogo release tag: {value!r}")
    return value


def validate(plan):
    if set(plan) != {"latest", "published", "store"}:
        raise ValueError("Expected latest, published and store in publication.json")
    tag(plan["latest"])
    for key in ("published", "store"):
        items = plan[key]
        if not isinstance(items, list) or len({tag(item) for item in items}) != len(items):
            raise ValueError(f"{key} must be a list of unique release tags")
    if not set(plan["published"]).issubset(plan["store"]):
        raise ValueError("Each permanent URL needs a stored release snapshot")
    return plan


def asset_name(version):
    return f"gogo-docs-{tag(version)}.tar.gz"


def source_files():
    paths = [GENERATED / name for name in METADATA]
    paths.extend((GENERATED / "content").glob("*.md"))
    return {p.relative_to(GENERATED).as_posix(): p.read_bytes() for p in sorted(paths)}


def archive(files, destination):
    # Stable archive headers make repeat builds of the same source comparable.
    with destination.open("xb") as output, gzip.GzipFile(filename="", fileobj=output, mode="wb", mtime=0) as stream:
        with tarfile.open(fileobj=stream, mode="w|") as bundle:
            for name, data in files.items():
                entry = tarfile.TarInfo(name)
                entry.size = len(data)
                bundle.addfile(entry, io.BytesIO(data))


def unpack(path, checksum, version, revision):
    if path.stat().st_size > MAX_BYTES or hashlib.sha256(path.read_bytes()).hexdigest() != checksum:
        raise ValueError(f"Invalid snapshot size or checksum for {version}")
    files = {}
    remaining = MAX_BYTES
    with tarfile.open(path, "r|gz") as bundle:
        for entry in bundle:
            name = entry.name
            if (not entry.isfile() or name in files or entry.size < 0 or entry.size > remaining
                    or (name not in METADATA and not PAGE.fullmatch(name))):
                raise ValueError(f"Invalid documentation snapshot member: {name}")
            remaining -= entry.size
            files[name] = bundle.extractfile(entry).read()
    if not METADATA.issubset(files):
        raise ValueError("Missing snapshot metadata")
    meta = json.loads(files["coverage.json"])
    if (meta["version"] != version or meta["sourceRevision"] != revision
            or meta["pages"] != len(files) - len(METADATA) or "content/index.md" not in files):
        raise ValueError(f"Snapshot does not match the release {version} at {revision}")
    return files


def git_revision(ref):
    result = subprocess.run(["git", "rev-parse", "--verify", "--quiet", ref + "^{commit}"],
                            cwd=DOCS, text=True, stdout=subprocess.PIPE)
    return result.stdout.strip() if result.returncode == 0 else None


def stored_files(version, revision):
    if not revision:
        raise ValueError(f"Missing tag {version}. Fetch release tags with git fetch origin --tags.")
    name = asset_name(version)
    with tempfile.TemporaryDirectory() as temp:
        offline = os.environ.get("DOCS_ARCHIVES")
        folder = Path(offline).resolve() / version if offline else Path(temp)
        if not offline:
            for filename in (name, "checksums.txt"):
                url = f"https://github.com/Newton-School/gogo/releases/download/{version}/{filename}"
                subprocess.run(["curl", "--fail", "--silent", "--show-error", "--location", "--retry", "3",
                                "--proto", "=https", "--max-filesize", str(MAX_BYTES), "--max-time", "90",
                                "--output", str(folder / filename), url], check=True)
        lines = (folder / "checksums.txt").read_text().splitlines()
        hashes = [line.split()[0] for line in lines if line.split()[1:] == [name]]
        if len(hashes) != 1:
            raise ValueError(f"Missing or ambiguous checksum for {name}")
        return unpack(folder / name, hashes[0], version, revision)


def prepare(plan, preview=None):
    current = read_json(GENERATED / "coverage.json")
    # A candidate can be tested before its tag exists. After release, pinned
    # URLs always load the saved snapshot, including on docs-only deployments.
    working = current["version"]
    primary = working if preview == "working" else tag(preview or plan["latest"])
    published = [] if preview and preview != "working" else plan["published"]
    snapshots = {}

    def selected(version):
        if version not in snapshots:
            revision = git_revision("refs/tags/" + version)
            if version == working and not revision:
                snapshots[version] = source_files()
            else:
                snapshots[version] = stored_files(version, revision)
        return snapshots[version]

    base = source_files() if primary == working and preview in (None, "working") else selected(primary)
    editions = {"current": base}
    editions.update({version: selected(version) for version in published})
    routes = {}
    metadata = {}
    for key, files in editions.items():
        active = key == "current"
        content = GENERATED / "primary" if active else DOCS / "versioned_docs" / f"version-{key}"
        sidebar = GENERATED / "primary-sidebar.json" if active else DOCS / "versioned_sidebars" / f"version-{key}-sidebars.json"
        content.mkdir(parents=True, exist_ok=True)
        sidebar.parent.mkdir(parents=True, exist_ok=True)
        for page in content.glob("*.md"):
            if "content/" + page.name not in files:
                page.unlink()
        for name, data in files.items():
            if PAGE.fullmatch(name):
                (content / Path(name).name).write_bytes(data)
        sidebar.write_bytes(files["sidebars.json"])
        routes[key] = json.loads(files["routes.json"])
        coverage = json.loads(files["coverage.json"])
        metadata[key] = {field: coverage[field] for field in ("version", "sourceRevision")}
    write_json(GENERATED / "editions.json", metadata)
    write_json(GENERATED / "edition-routes.json", routes)
    if published:
        write_json(DOCS / "versions.json", published)
    else:
        (DOCS / "versions.json").unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["prepare", "snapshot"])
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    plan = validate(read_json(DOCS / "publication.json"))
    if args.action == "prepare":
        prepare(plan, os.environ.get("DOCS_VERSION") or None)
        return
    if not args.out or not args.out.is_dir():
        parser.error("snapshot requires --out pointing to an existing directory")
    meta = read_json(GENERATED / "coverage.json")
    version = meta["version"]
    if meta["sourceRevision"] != git_revision("HEAD"):
        raise ValueError("Regenerate documentation for the current commit")
    if version in plan["store"]:
        path = args.out / asset_name(version)
        archive(source_files(), path)
        print(f"Created {path.name}")
    else:
        print(f"No snapshot selected for {version}")


if __name__ == "__main__":
    main()
