"""Is there a new Red List version? Prints changed=true or changed=false.

The Red List is updated about twice a year. The monthly refresh runs this
first, and skips the long download when nothing changed.
"""

import os

from dotenv import load_dotenv
from iucn import get
from sqlalchemy import create_engine, text

load_dotenv()
engine = create_engine("postgresql+psycopg://")

latest = get("information/red_list_version").json()["red_list_version"]
with engine.connect() as conn:
    loaded = conn.execute(
        text(
            "select red_list_version from raw.load_log order by loaded_at desc limit 1"
        )
    ).scalar()
changed = latest != loaded
print(f"API version {latest}, database version {loaded}, changed={changed}")

if "GITHUB_OUTPUT" in os.environ:  # pass the answer to the next workflow step
    with open(os.environ["GITHUB_OUTPUT"], "a") as f:
        f.write(f"changed={str(changed).lower()}\n")
