"""Download the list of every species the Red List assesses in India."""

import json
from pathlib import Path

from iucn import get

RAW = Path("data/raw")


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    version = get("information/red_list_version").json()
    (RAW / "red_list_version.json").write_text(json.dumps(version))
    print("Red List version:", version)

    rows, page = [], 1
    while True:
        params = {
            "page": page,
            "latest": "true",
            "scope_code": 1,
        }  # 1 = global assessments
        batch = get("countries/IN", params).json()["assessments"]
        if not batch:  # an empty page means we have everything
            break
        rows.extend(batch)
        print(f"page {page}: {len(batch)} rows, {len(rows)} so far")
        page += 1

    (RAW / "india_list.json").write_text(json.dumps(rows))
    print(f"Saved {len(rows)} rows to {RAW / 'india_list.json'}")


if __name__ == "__main__":
    main()
