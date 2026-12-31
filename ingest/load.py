"""Check the raw JSON files and load the good rows into PostgreSQL."""

import argparse
import json
from pathlib import Path

import checks
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.dialects.postgresql import JSONB

load_dotenv()
engine = create_engine(
    "postgresql+psycopg://"
)  # connection details come from PG* variables


def main(data_dir):
    data_dir = Path(data_dir)
    version = json.loads((data_dir / "red_list_version.json").read_text())[
        "red_list_version"
    ]

    listing = checks.tidy_list(json.loads((data_dir / "india_list.json").read_text()))
    good_list, list_rejects = checks.check_list(listing)
    details = checks.tidy_details(data_dir / "assessments")
    good_details, detail_rejects = checks.check_details(details, good_list)
    rejects = [list_rejects, detail_rejects]

    with engine.begin() as conn:  # one transaction: all or nothing
        conn.execute(text("truncate raw.india_list, raw.assessments, raw.rejects"))
        good_list.to_sql(
            "india_list", conn, schema="raw", if_exists="append", index=False
        )
        good_details.drop(columns="file_id").to_sql(
            "assessments",
            conn,
            schema="raw",
            if_exists="append",
            index=False,
            dtype={"payload": JSONB},  # store the dict as jsonb, not text
        )
        for r in rejects:
            r.to_sql("rejects", conn, schema="raw", if_exists="append", index=False)
        conn.execute(
            text("""insert into raw.load_log
            (red_list_version, list_rows, assessment_rows, rejected_rows)
            values (:v, :l, :a, :r)"""),
            {
                "v": version,
                "l": len(good_list),
                "a": len(good_details),
                "r": sum(len(r) for r in rejects),
            },
        )

    print(f"Red List version {version}")
    print(
        f"india_list: read {len(listing)}, loaded {len(good_list)}, rejected {len(list_rejects)}"
    )
    print(
        f"assessments: read {len(details)}, loaded {len(good_details)}, "
        f"rejected {len(detail_rejects)}"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", default="data/raw")
    main(parser.parse_args().data_dir)
