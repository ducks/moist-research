"""Check remote and offline import paths without network access."""
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import projects


def fixture(name="assets/style.css"):
    data = {"index.html": b"project", name: b"body{}"}
    files = {k: sha256(v).hexdigest() for k, v in data.items()}
    data["project.json"] = json.dumps({"version": 1, "files": files}).encode()
    spec = {"enabled": True, "source": "https://example.org/demo/",
            "sha256": sha256(data["project.json"]).hexdigest()}
    return data, spec


class ProjectTest(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.site = Path(tmp.name) / "archive"
        self.site.mkdir()
        (self.site / "index.html").write_text("archive")
        projects.registry(Path("data/projects.toml"))

    def test_pull_and_collision(self):
        data, spec = fixture()
        with patch("projects.fetch", lambda url, limit: data[url.removeprefix(spec["source"])]):
            projects.stage(self.site, {"demo": spec})
            self.assertEqual((self.site / "index.html").read_text(), "archive")
            self.assertEqual((self.site / "demo/assets/style.css").read_bytes(), b"body{}")
            with self.assertRaises(ValueError):
                projects.stage(self.site, {"demo": spec})

    def test_disabled_and_local(self):
        data, spec = fixture()
        spec["enabled"] = False
        with patch("projects.fetch", side_effect=AssertionError):
            projects.stage(self.site, {"demo": spec})
            self.assertFalse((self.site / "demo").exists())
            for name, content in data.items():
                path = self.site.parent / name
                path.parent.mkdir(exist_ok=True)
                path.write_bytes(content)
            projects.stage(self.site, {"demo": spec}, ("demo", self.site.parent))
            self.assertTrue((self.site / "demo/index.html").is_file())

    def test_redirects_keep_evidence(self):
        data, spec = fixture("runs/one/evidence/result.json")
        spec["mode"] = "redirect"
        dest = self.site / "demo"
        projects.materialize(dest, spec, lambda name, limit: data[name])
        self.assertIn('content="0; url=https://example.org/demo/"', (dest / "index.html").read_text())
        self.assertEqual((dest / "runs/one/evidence/result.json").read_bytes(), b"body{}")

    def test_article(self):
        data, spec = fixture("evidence/results.csv")
        spec["mode"] = "article"
        data["article.html"] = b'<a href="evidence/results.csv">Results</a>'
        manifest = json.loads(data["project.json"])
        manifest["files"]["article.html"] = sha256(data["article.html"]).hexdigest()
        data["project.json"] = json.dumps(manifest).encode()
        spec["sha256"] = sha256(data["project.json"]).hexdigest()
        folder = self.site / "demo"
        folder.mkdir()
        page = folder / "index.html"
        page.write_text("original")
        with patch("projects.fetch", lambda url, limit: data[url.removeprefix(spec["source"])]):
            with self.assertRaises(ValueError):
                projects.stage(self.site, {"demo": spec})
            self.assertEqual(page.read_text(), "original")
            self.assertFalse((folder / "evidence").exists())
            page.write_text('before<div id="project-demo">fallback</div>after')
            projects.stage(self.site, {"demo": spec})
            self.assertEqual(page.read_text(), 'before<div id="project-demo">' +
                             data["article.html"].decode() + '</div>after')
            self.assertEqual((folder / "evidence/results.csv").read_bytes(), b"body{}")
            with self.assertRaises(ValueError):
                projects.stage(self.site, {"demo": spec})

    def test_invalid_path_or_changed_data(self):
        for name in ["../a", "/a", "a//b", "a%2fb", "CNAME", "ok", "stale"]:
            data, spec = fixture(name)
            if name == "ok":
                data[name] = b"changed"
            if name == "stale":
                spec["sha256"] = "0" * 64
            with self.subTest(name=name), self.assertRaises(ValueError):
                projects.materialize(self.site / "demo", spec, lambda key, limit: data[key])


if __name__ == "__main__":
    unittest.main()
