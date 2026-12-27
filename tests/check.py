"""Audit rendered pages and machine-readable outputs, entirely offline."""
import csv
import hashlib
from statistics import median
import tarfile
from html.parser import HTMLParser
import json
from pathlib import Path
from urllib.parse import urljoin, urlsplit, unquote
import xml.etree.ElementTree as ET

from catalog import catalog, config, records, record_path
from projects import registry

# Enabled project indexes are checksum-verified during Pages assembly after Zola.
mounts = {f"/{slug}/" for slug, spec in registry(Path("data/projects.toml")).items()
          if spec["enabled"]}
public = Path("public")
base = config["base_url"]
data, papers = catalog()
assert json.loads((public / "research.json").read_text()) == data
feed = ET.parse(public / "atom.xml")
assert len(feed.findall("{*}entry")) == len(papers)
ET.parse(public / "sitemap.xml")


class Page(HTMLParser):
    def __init__(self, file):
        super().__init__()
        self.path = "/" + file.relative_to(public).as_posix().removesuffix("index.html")
        self.ids, self.links, self.tags = set(), [], []
        self.title = ""
        self.metadata = {}
        self.feed(file.read_text())
        assert self.tags.count("h1") == 1 and self.title.strip(), self.path
        assert self.metadata["description"].strip(), self.path
        assert self.canonical == base + self.path, self.path
        assert self.metadata["og:url"] == self.canonical, self.path
        self.links.append(self.metadata["og:image"])

    def handle_data(self, text):
        if self.lasttag == "title":
            self.title += text

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.tags.append(tag)
        if tag == "img":
            assert "alt" in a, self.path
            if a.get("class") == "plate":
                assert a["alt"].strip(), self.path
        if "id" in a:
            assert a["id"] not in self.ids, (self.path, a["id"])
            self.ids.add(a["id"])
        if tag == "meta":
            self.metadata[a.get("name", a.get("property"))] = a.get("content")
        if a.get("rel") == "canonical":
            self.canonical = a["href"]
        for key in ("href", "src", "data-src"):
            if key in a:
                self.links.append(a[key])
        for key in ("srcset", "data-srcset"):
            if key in a:
                self.links.extend(part.split()[0] for part in a[key].split(","))


pages = {p.path: p for p in map(Page, sorted(public.rglob("*.html")))}
for p in pages.values():
    for link in p.links:
        ref = urlsplit(urljoin(base + p.path, link))
        if ref.netloc != urlsplit(base).netloc:
            continue
        path = unquote(ref.path)
        if path in mounts and p.path == "/research" + path and link == path:
            continue
        assert path in pages or (public / path.lstrip("/")).is_file(), (p.path, link)
        if ref.fragment and path in pages:
            assert unquote(ref.fragment) in pages[path].ids, (p.path, link)
for section in ("research", "publications"):
    for slug, record in records(section).items():
        path = record_path(section, slug, record)
        assert (path in pages) == (not record.get("draft")), path
        if section == "research" and path in pages and f"/{slug}/" in mounts:
            assert f"/{slug}/" in pages[path].links, path
        if record.get("draft"):
            assert path not in (public / "sitemap.xml").read_text()
        elif record["extra"].get("featured"):
            assert pages["/"].links.count(path) == (1 if record["extra"].get("application_available") else 2)
print(len(pages), "HTML documents checked including links, fragments, metadata and drafts")

# One catalog record, one canonical article, no external project mount.
route = "/anyware/"
assert next(x for x in data["experiments"] if x["slug"] == "anyware")["url"] == route
for parent in ("/", "/research/", "/departments/"):
    assert route in pages[parent].links
assert base + route in (public / "sitemap.xml").read_text()
assert {"experiments", "delivery-recipe", "reproduction", "open-questions", "decision"} <= pages[route].ids
article = (public / "anyware/index.html").read_text()
observed, questions = article.split('id="open-questions"')
assert "Three runs showed DEMO and Placeville" in observed
assert "Document the workflow" in observed
assert "Physical USB" in questions and "Historical Freenet recovery" in questions


def download(name):
    url = "/downloads/anyware/" + name
    assert url in pages[route].links
    return public / url.lstrip("/")


def rows(name):
    with download(name).open(newline="") as stream:
        result = list(csv.DictReader(stream, strict=True))
    for row in result:
        assert None not in row and None not in row.values()
        for value in row.values():
            assert not value.lstrip().startswith(("=", "+", "-", "@", "file:"))
    return result


sources = rows("sources.csv")
ids = {row["id"] for row in sources}
comparison = rows("comparison.csv")
assert len(ids) == len(sources) == 96 and "96 evidence records" in article
assert len({row["project"] for row in comparison}) == len(comparison) == 29
assert "29 comparison rows" in article
assert all(set(row["evidence"].split()) <= ids for row in comparison)
trials = rows("trials.csv")
assert {row["id"] for row in trials} == {row["id"] for row in sources if row["type"] == "observed"}
for name in ("run.py", "zero.sh"):
    assert download(name).stat().st_size > 0

# EXP–012. Check the actual downloads without running code from the archive.
route = "/noware/"
assert next(x for x in data["experiments"] if x["slug"] == "noware")["url"] == route
assert all(route in pages[parent].links for parent in ["/", "/research/", "/departments/"])
assert route not in mounts and "/anyware/" in pages[route].links
folder = public / "downloads/noware"
names = {"manifest.json", "trials.jsonl", "summary.csv", "protocol.md", "report.md", "noware.tar.gz"}
assert all("/downloads/noware/" + name in pages[route].links for name in names | {"SHA256SUMS"})
checksums = {name: digest for digest, name in
             (line.split() for line in (folder / "SHA256SUMS").read_text().splitlines())}
assert set(checksums) == names
for name, digest in checksums.items():
    assert hashlib.sha256((folder / name).read_bytes()).hexdigest() == digest
manifest = json.loads((folder / "manifest.json").read_bytes())
assert manifest["complete"] and manifest["raw_sha256"] == checksums["trials.jsonl"]
with tarfile.open(folder / "noware.tar.gz") as package:
    for member in package:
        assert member.isfile() and member.name.startswith("noware/") and ".." not in Path(member.name).parts
    for name, meta in manifest["config"]["files"].items():
        assert hashlib.sha256(package.extractfile("noware/" + name).read()).hexdigest() == meta["sha256"]
    assert package.extractfile("noware/workload/src/main.rs").read() == b"fn main() {}\n"
    for name in names - {"noware.tar.gz"}:
        subdir = "docs/" if name == "protocol.md" else "results/example/"
        assert package.extractfile("noware/" + subdir + name).read() == (folder / name).read_bytes()
observations = [json.loads(line) for line in (folder / "trials.jsonl").read_text().splitlines()]
assert len(observations) == len({row["id"] for row in observations}) == 178
assert all(row["status"] == "passed" and row["cleanup"] and row["exit"] == 0 and
           row["installed_sha256"] == manifest["payload"]["sha256"] for row in observations)
measured = {(r["lane"], r["block"]): r["ns"] for r in observations if r["block"] > 0}
assert len(measured) == 150
article = (public / "noware/index.html").read_text()
with (folder / "summary.csv").open(newline="") as stream:
    summary = list(csv.DictReader(stream))
assert {int(row["lane"]) for row in summary} == set(range(7))
for row in summary:
    assert all(not value.lstrip().startswith(("=", "+", "-", "@", "file:")) for value in row.values())
    lane = int(row["lane"])
    values = [ns[row["metric"]] for (i, _), ns in measured.items() if i == lane]
    assert len(values) == int(row["n"]) == (30 if lane < 4 else 10)
    assert median(values) == float(row["median_ns"])
    assert f"{median(values)/1e6:.2f} ms" in article
for first, second, clock, count in [(3, 1, "ttn", 30), (3, 2, "ttn", 30), (6, 5, "launch", 10)]:
    diff = [measured[first, b][clock] - measured[second, b][clock] for b in range(1, count + 1)]
    assert f"{median(diff)/1e6:.2f} ms" in article
print("Noware downloads, source hashes, lane medians and paired comparisons checked")
