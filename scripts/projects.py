"""Stage reviewed static projects alongside an existing archive build."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
import tomllib
from urllib.error import URLError
from urllib.request import build_opener, HTTPRedirectHandler

MAX_BYTES = 64 * 1024 * 1024
MANIFEST_LIMIT = 256 * 1024


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise ValueError(f"unexpected redirect from {req.full_url}")


def registry(path):
    projects = tomllib.loads(path.read_text())
    for slug, spec in projects.items():
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", slug):
            raise ValueError(f"invalid mount {slug!r}")
        if not isinstance(spec, dict) or set(spec) - {"mode"} != {"enabled", "source", "sha256"}:
            raise ValueError(f"{slug} needs enabled, source and sha256")
        if "mode" in spec and spec["mode"] not in {"article", "redirect"}:
            raise ValueError(f"invalid project mode for {slug}")
        if type(spec["enabled"]) is not bool or not re.fullmatch(
            r"https://[a-zA-Z0-9.-]+/(?:[a-zA-Z0-9_-]+/)*", spec["source"]
        ) or not re.fullmatch("[0-9a-f]{64}", spec["sha256"]):
            raise ValueError(f"invalid settings for {slug}")
    return projects


def fetch(url, limit):
    with build_opener(NoRedirect).open(url, timeout=20) as response:
        return response.read(limit + 1)


def materialize(dest, spec, read):
    def checked(name, digest, limit):
        data = read(name, limit)
        if len(data) > limit or sha256(data).hexdigest() != digest:
            raise ValueError(f"size or checksum mismatch for {name}")
        return data

    manifest = json.loads(checked("project.json", spec["sha256"], MANIFEST_LIMIT))
    files = manifest.get("files")
    if (manifest.get("version") != 1 or not isinstance(files, dict)
            or "index.html" not in files or len(files) > 1000):
        raise ValueError("expected version 1 with index.html and at most 1000 files")
    remaining = MAX_BYTES
    for name, digest in files.items():
        if (not all(re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_.-]*", part)
                    for part in name.split("/")) or name.lower() in {"cname", "project.json"}):
            raise ValueError(f"invalid project path {name!r}")
        if spec.get("mode") == "redirect" and name.split("/")[-1] == "index.html":
            url = spec["source"] + name.removesuffix("index.html")
            path = dest / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(
                f'<!doctype html><html lang="en"><meta charset="utf-8">'
                f'<title>Project moved</title><link rel="canonical" href="{url}">'
                f'<meta http-equiv="refresh" content="0; url={url}">'
                f'<p>Project moved to <a href="{url}">{url}</a>.</p></html>'
            )
            continue
        if spec.get("mode") == "redirect" and "/evidence/" not in name and name != "LICENSE.txt":
            continue
        data = checked(name, digest, remaining)
        remaining -= len(data)
        path = dest / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)


def stage(site, projects, local=None):
    if not (site / "index.html").is_file() or site.is_symlink():
        raise ValueError("expected an existing archive build")
    if local and local[0] not in projects:
        raise ValueError("unknown local project")
    with TemporaryDirectory(dir=site.parent) as tmp:
        ready = []
        for slug, spec in projects.items():
            if local:
                if slug != local[0]:
                    continue
                root = Path(local[1]).resolve(strict=True)

                def read(name, limit):
                    path = (root / name).resolve(strict=True)
                    if not path.is_relative_to(root) or not path.is_file():
                        raise ValueError("invalid local file")
                    with path.open("rb") as f:
                        return f.read(limit + 1)
            elif spec["enabled"]:
                def read(name, limit):
                    return fetch(spec["source"] + name, limit)
            else:
                print(f"Disabled project /{slug}/")
                continue
            mount = site / slug
            article = spec.get("mode") == "article"
            if mount.is_symlink() or (mount.exists() and not article):
                raise ValueError(f"archive already contains /{slug}/")
            dest = Path(tmp) / slug
            if spec.get("mode") == "redirect":
                legacy = Path("data") / f"{slug}-legacy.json"
                fetch_file = read

                def read(name, limit):
                    if name == "project.json":
                        return legacy.read_bytes()
                    return fetch_file(name, limit)

            materialize(dest, spec, read)
            if article:
                page = mount / "index.html"
                evidence = mount / "evidence"
                if not page.is_file() or page.is_symlink() or evidence.exists() or evidence.is_symlink():
                    raise ValueError(f"missing article or existing evidence for {slug}")
                marker = f'<div id="project-{slug}">'
                html = page.read_text()
                before, opening, rest = html.partition(marker)
                _, closing, after = rest.partition("</div>")
                if not opening or not closing or marker in after or not (dest / "evidence").is_dir():
                    raise ValueError(f"invalid article slot or evidence for {slug}")
                fragment = (dest / "article.html").read_text()
                if not fragment.strip():
                    raise ValueError(f"empty article for {slug}")
                rendered = Path(tmp) / f"{slug}.html"
                rendered.write_text(before + opening + fragment + closing + after)
                ready.extend([(dest / "evidence", evidence), (rendered, page)])
            else:
                ready.append((dest, mount))
        for dest, mount in ready:
            dest.rename(mount)
            print(f"Staged /{mount.relative_to(site)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("site", type=Path)
    parser.add_argument("--local", nargs=2, metavar=("PROJECT", "DIRECTORY"))
    args = parser.parse_args()
    stage(args.site, registry(Path("data/projects.toml")), args.local)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, URLError) as error:
        raise SystemExit(f"Project import failed. {error}") from error
