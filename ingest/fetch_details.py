"""Download the full assessment for every at-risk species in the list.

At risk here means CR, EN, VU (the three "threatened" categories) or NT.
Each assessment is saved as its own JSON file. Files that already exist
are skipped, so you can stop the script and run it again later.
"""

import json
from pathlib import Path

from iucn import get

RAW = Path("data/raw")
WANTED = {"CR", "EN", "VU", "NT"}


def main():
    listing = json.loads((RAW / "india_list.json").read_text())
    wanted = {
        row["assessment_id"]
        for row in listing
        if row["red_list_category_code"] in WANTED
    }
    folder = RAW / "assessments"
    folder.mkdir(exist_ok=True)
    have = {int(p.stem) for p in folder.glob("*.json")}
    todo = sorted(wanted - have)
    print(f"{len(wanted)} wanted, {len(have)} already saved, {len(todo)} to fetch")

    for n, assessment_id in enumerate(todo, start=1):
        data = get(f"assessment/{assessment_id}").json()
        (folder / f"{assessment_id}.json").write_text(json.dumps(data))
        if n % 50 == 0:
            print(f"  {n} of {len(todo)} done")
    print("Finished")


if __name__ == "__main__":
    main()
