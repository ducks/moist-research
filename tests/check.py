"""Audit rendered pages and machine-readable outputs, entirely offline."""
import csv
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
