"""Validate content and derive static indexes before Zola runs."""
import datetime as dt
import json
from pathlib import Path
import re
import sys
import tomllib
from xml.etree import ElementTree as ET

root = Path("content")
static = Path("static")
config = tomllib.loads(Path("config.toml").read_text())
departments = tomllib.loads(Path("data/departments.toml").read_text())
statuses = tomllib.loads(Path("data/statuses.toml").read_text())


def records(section):
    result = {}
    for path in sorted((root / section).glob("*/index.md")):
        record = tomllib.loads(path.read_text().split("+++", 2)[1])
        assert record["title"] and record["description"], path
        result[path.parent.name] = record
    return result


def unique(values):
    assert len(values) == len(set(values)), f"Duplicate identifiers in {values}"


def record_path(section, slug, record):
    path = record.get("path", f"{section}/{slug}")
    return f"/{path.strip('/')}/"


def catalog():
    studies = records("research")
    papers = records("publications")
    ids, figures, items = [], [], []
    featured = 0
    for slug, record in sorted(studies.items(), key=lambda pair: pair[1]["weight"]):
        x = record["extra"]
        number = x["accession"]
        assert re.fullmatch(r"[0-9]{3,}", number), slug
        ids.append(number)
        assert x["status"] in statuses and x["department"] in departments, slug
        assert all(x[k].strip() for k in ("summary", "question", "finding")), slug
        assert type(x["featured"]) is bool, slug
        if x.get("application_available"):
            assert (x["application_url"].startswith("https://") or x["application_url"] == f"/{slug}/") and x["application_label"], slug
        if x.get("figure_asset"):
            assert x["figure_number"] and x["figure_title"] and x["figure_alt"], slug
            figures.append(x["figure_number"])
            asset = static / x["figure_asset"]
            assert asset.is_file(), asset
            if asset.suffix == ".webp":
                assert asset.with_name(asset.stem + "-small.webp").is_file(), asset
        for key in ("annotations", "detail"):
            if x.get(key):
                assert (static / x[key]).is_file(), slug
        for other in x.get("related", []):
            assert other != slug and other in studies, slug
            assert record.get("draft") or not studies[other].get("draft"), slug
        if record.get("draft"):
            continue
        featured += x["featured"]
        figure = {key: value for key, value in x.items() if key.startswith("figure_") or key in ("width", "height", "annotations", "detail", "caption", "credit")}
        items.append(dict(slug=slug, figure=figure, id="EXP-" + number, title=record["title"],
                          department=departments[x["department"]]["name"],
                          question=x["question"], finding=x["finding"],
                          status=x["status"], url=record_path("research", slug, record)))
    unique(ids)
    unique(figures)
    assert featured <= 1, "Multiple featured experiments"
    unique([r["extra"]["publication_id"] for r in papers.values()])
    published = {}
    for slug, record in papers.items():
        x = record["extra"]
        assert re.fullmatch(r"MR-[A-Z]+-\d{3,}", x["publication_id"]), slug
        assert x["publication_type"] and x["author"] and x["revision"] >= 1, slug
        if x.get("experiment"):
            study = studies[x["experiment"]]
            assert record.get("draft") or not study.get("draft"), slug
        if not record.get("draft"):
            assert type(record["date"]) is dt.date, slug
            published[slug] = record
    return dict(institution=config["title"], motto=config["extra"]["motto"],
                experiments=items), published


def feed(papers):
    base = config["base_url"]
    feed = ET.Element("feed", xmlns="http://www.w3.org/2005/Atom")
    ET.SubElement(feed, "title").text = config["title"] + " publications"
    ET.SubElement(feed, "id").text = base + "/publications/"
    ET.SubElement(feed, "link", href=base + "/atom.xml", rel="self")
    ET.SubElement(feed, "link", href=base + "/publications/")
    latest = max((r["date"] for r in papers.values()), default=dt.date(2026, 12, 25))
    ET.SubElement(feed, "updated").text = f"{latest}T00:00:00Z"
    ET.SubElement(ET.SubElement(feed, "author"), "name").text = config["title"]
    for slug, r in sorted(papers.items(), key=lambda pair: pair[1]["date"], reverse=True):
        x = r["extra"]
        entry = ET.SubElement(feed, "entry")
        url = base + f"/publications/{slug}/"
        ET.SubElement(entry, "id").text = url
        ET.SubElement(entry, "link", href=url)
        ET.SubElement(entry, "title").text = r["title"]
        ET.SubElement(entry, "updated").text = f'{r["date"]}T00:00:00Z'
        ET.SubElement(entry, "summary").text = r["description"]
        ET.SubElement(ET.SubElement(entry, "author"), "name").text = x["author"]
        for value in (x["publication_id"], x["publication_type"], x.get("experiment")):
            if value:
                ET.SubElement(entry, "category", term=value)
    ET.ElementTree(feed).write(static / "atom.xml", encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    data, papers = catalog()
    if "--write" in sys.argv:
        (static / "research.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
        feed(papers)
    print(len(data["experiments"]), "experiments,", len(papers), "publications")
