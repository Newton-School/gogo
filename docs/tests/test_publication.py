import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import publication


class PublicationTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.generated = self.root / ".generated"
        (self.generated / "content").mkdir(parents=True)
        self.metadata = {"version": "v1.0.0", "sourceRevision": "a" * 40, "pages": 1}
        publication.write_json(self.generated / "coverage.json", self.metadata)
        publication.write_json(self.generated / "routes.json", {"index": {}})
        publication.write_json(self.generated / "sidebars.json", {"docs": ["index"]})
        (self.generated / "content/index.md").write_text("Release guide")
        environment = patch.multiple(publication, DOCS=self.root, GENERATED=self.generated)
        environment.start()
        self.addCleanup(environment.stop)
        self.plan = {"latest": "v1.0.0", "published": ["v1.0.0"], "store": ["v1.0.0"]}

    def test_replace_latest_without_storing_a_patch(self):
        plan = publication.validate({"latest": "v1.0.1", "published": [], "store": ["v1.0.0"]})
        self.metadata["version"] = "v1.0.1"
        publication.write_json(self.generated / "coverage.json", self.metadata)
        with patch.object(publication, "stored_files", side_effect=AssertionError):
            publication.prepare(plan)
        self.assertFalse((self.root / "versions.json").exists())
        self.assertEqual(publication.read_json(self.generated / "editions.json"), {
            "current": {"version": "v1.0.1", "sourceRevision": "a" * 40}})

    def test_invalid_plans_fail_before_reading_archives(self):
        for updates in ({"latest": "../v1.0.0"}, {"store": []}, {"published": ["v1.0.0"] * 2},
                        {"latest": "admin/v1.0.0"}, {"automatic": True}):
            with self.subTest(updates=updates), self.assertRaises(ValueError):
                publication.validate({**self.plan, **updates})

    def test_docs_fix_preserves_released_guides_and_supports_offline_preview(self):
        directory = self.root / "v1.0.0"
        directory.mkdir()
        asset = directory / publication.asset_name("v1.0.0")
        publication.archive(publication.source_files(), asset)
        digest = hashlib.sha256(asset.read_bytes()).hexdigest()
        (directory / "checksums.txt").write_text(f"{digest}  {asset.name}\n")
        (self.generated / "content/index.md").write_text("Corrected guide")
        with patch.dict("os.environ", DOCS_ARCHIVES=str(self.root)), \
                patch.object(publication, "git_revision", return_value=self.metadata["sourceRevision"]):
            publication.prepare(self.plan)
            self.assertEqual((self.generated / "primary/index.md").read_text(), "Corrected guide")
            self.assertEqual((self.root / "versioned_docs/version-v1.0.0/index.md").read_text(), "Release guide")
            publication.prepare(self.plan, "v1.0.0")
            self.assertEqual((self.generated / "primary/index.md").read_text(), "Release guide")
            self.assertFalse((self.root / "versions.json").exists())

    def test_snapshot_requires_matching_hash_tag_and_revision(self):
        path = self.root / "snapshot.tar.gz"
        publication.archive(publication.source_files(), path)
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        for checksum, version, revision in [("0" * 64, "v1.0.0", "a" * 40),
                                             (digest, "v2.0.0", "a" * 40),
                                             (digest, "v1.0.0", "b" * 40)]:
            with self.assertRaises(ValueError):
                publication.unpack(path, checksum, version, revision)

    def test_snapshot_rejects_paths_outside_the_generated_set(self):
        path = self.root / "unsafe.tar.gz"
        publication.archive({**publication.source_files(), "content/../outside.md": b"invalid"}, path)
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        with self.assertRaisesRegex(ValueError, "snapshot member"):
            publication.unpack(path, digest, "v1.0.0", "a" * 40)
