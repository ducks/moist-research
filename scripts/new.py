import json
import os
import re
import sys
from catalog import departments, records, root

kind = sys.argv[1]
name = os.environ["NAME"].strip()
slug = re.sub("[^a-z0-9]+", "-", name.lower()).strip("-")
if not slug:
    sys.exit("Provide NAME with at least one ASCII letter or digit")
study = kind == "experiment"
section = "research" if study else "publications"
field = "accession" if study else "publication_id"
ids = [record["extra"][field] for record in records(section).values()]
n = max([int(i.split("-")[-1]) for i in ids if study or i.startswith("MR-FN-")], default=0) + 1
body = f"""+++
title = {json.dumps(name, ensure_ascii=False)}
description = "Draft for review."
draft = true
"""
if study:
    body += f"""weight = {n}

[extra]
accession = "{n:03}"
department = "{next(iter(departments))}"
status = "in-progress"
featured = false
question = "How hard can it be?"
finding = "Under investigation."
summary = "Draft for review."
"""
else:
    body += f"""
[extra]
publication_id = "MR-FN-{n:03}"
publication_type = "Field notes"
author = "Moist Research"
revision = 1
"""
path = root / section / slug
path.mkdir()
(path / "index.md").write_text(body + "+++\n\n## Abstract\n")
print(path, "— review metadata before publication")
