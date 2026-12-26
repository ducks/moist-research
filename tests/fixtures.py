"""Exercise publication rendering and generator failures away from the working tree."""
import os
from pathlib import Path
import shutil
from subprocess import run
from tempfile import TemporaryDirectory
import sys

with TemporaryDirectory() as tmp:
    work = Path(tmp)
    for directory in ["content", "templates", "static", "scripts", "data"]:
        shutil.copytree(directory, work / directory)
    shutil.copy("config.toml", work)

    def command(*cmd, fails=False):
        result = run(cmd, cwd=work, capture_output=True, text=True,
                     env=dict(os.environ, NAME="Fixture Study"))
        assert bool(result.returncode) == fails, result.stdout + result.stderr

    python = sys.executable
    for kind in ["experiment", "publication"]:
        command(python, "scripts/new.py", kind)
        command(python, "scripts/new.py", kind, fails=True)
    command(python, "scripts/catalog.py")
    for path in (work / "content/research").glob("*/index.md"):
        if "featured = true" in path.read_text():
            path.write_text(path.read_text().replace("featured = true", "featured = false"))
    command("zola", "build")
    home = (work / "public/index.html").read_text()
    assert 'class="feature"' in home and 'class="cards"' not in home
    assert "Fixture Study" not in home
    primary = work / "content/research/enlightenment/index.md"
    primary.write_text(primary.read_text().replace("featured = false", "featured = true"))
    draft = work / "content/research/fixture-study/index.md"
    original = draft.read_text()
    for key, value in [("accession", '"001"'), ("department", '"absent"'),
                       ("status", '"absent"'), ("related", '["absent"]'),
                       ("figure_asset", '"illustrations/zoned.webp"\nfigure_number="01"\nfigure_title="Test"\nfigure_alt="Test"'),
                       ("figure_asset", '"absent.webp"\nfigure_number="99"\nfigure_title="Test"\nfigure_alt="Test"'), ("featured", "true")]:
        lines = [line for line in original.splitlines() if not line.startswith(key + " =")]
        edited = "\n".join(lines).replace("[extra]", f"[extra]\n{key} = {value}")
        draft.write_text(edited.replace("draft = true", "draft = false"))
        command(python, "scripts/catalog.py", fails=True)
    draft.write_text(original)
    paper = work / "content/publications/fixture-study/index.md"
    paper.write_text(paper.read_text().replace("draft = true", "date = 2026-01-01")
                     .replace("[extra]", '[extra]\nexperiment = "zoned"') +
                     '\n{% set experiment = "zoned" %}\n{% include "shortcodes/plate.html" %}\n')
    command(python, "scripts/catalog.py", "--write")
    command("zola", "build")
    for name in ["index.html", "publications/index.html", "research/zoned/index.html",
                 "publications/fixture-study/index.html", "atom.xml"]:
        assert "Fixture Study" in (work / "public" / name).read_text(), name
    assert "zoned.webp" in (work / "public/publications/fixture-study/index.html").read_text()
    print("Draft creation, collision prevention, invalid records and publication fixture passed")
