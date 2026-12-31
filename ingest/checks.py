"""Turn raw JSON into tables and split each table into good rows and rejects."""

import json
from datetime import date
from pathlib import Path

import pandas as pd

CATEGORIES = {"EX", "EW", "CR", "EN", "VU", "NT", "LC", "DD"}


def tidy_list(rows):
    """One row per assessment in the India list."""
    df = pd.DataFrame(rows)
    return pd.DataFrame(
        {
            "assessment_id": df["assessment_id"],
            "sis_taxon_id": df["sis_taxon_id"],
            "scientific_name": df["taxon_scientific_name"],
            "category": df["red_list_category_code"],
            "year_published": pd.to_numeric(df["year_published"], errors="coerce"),
            "latest": df["latest"],
            "possibly_extinct": df["possibly_extinct"],
            "url": df["url"],
        }
    )


def reject(bad, source, key, reason):
    """Shape bad rows for the raw.rejects table."""
    return pd.DataFrame(
        {
            "source": source,
            "row_key": bad[key].astype(str),
            "reason": reason,
            "raw_row": bad.apply(lambda r: r.to_json(), axis=1),
        }
    )


def check_list(df):
    """Return (good, rejects). Each rule removes rows and records why."""
    rejects = []
    rules = [  # each rule is a reason and a function that flags bad rows
        (
            "missing id or name",
            lambda d: (
                d[["assessment_id", "sis_taxon_id", "scientific_name"]]
                .isna()
                .any(axis=1)
            ),
        ),
        ("unknown category", lambda d: ~d["category"].isin(CATEGORIES)),
        (
            "year out of range",
            lambda d: ~d["year_published"].between(1990, date.today().year + 1),
        ),
        ("not the latest assessment", lambda d: d["latest"] != True),
    ]
    for reason, rule in rules:
        is_bad = rule(df)  # run the rule on the rows that are still left
        rejects.append(reject(df[is_bad], "india_list", "assessment_id", reason))
        df = df[~is_bad]
    dupes = df.duplicated("assessment_id", keep="first")
    rejects.append(
        reject(df[dupes], "india_list", "assessment_id", "duplicate assessment_id")
    )
    df = df[~dupes]
    return df.reset_index(drop=True), pd.concat(rejects, ignore_index=True)


def tidy_details(folder):
    """One row per saved assessment file. The full JSON stays in `payload`."""
    rows = []
    for path in sorted(Path(folder).glob("*.json")):
        data = json.loads(path.read_text())
        rows.append(
            {
                "file_id": int(path.stem),
                "assessment_id": data.get("assessment_id"),
                "sis_taxon_id": data.get("sis_taxon_id"),
                "category": (data.get("red_list_category") or {}).get("code"),
                "n_threats": len(data.get("threats") or []),
                "has_threat_text": bool(
                    (data.get("documentation") or {}).get("threats")
                ),
                "payload": data,  # the whole answer, as a Python dict
            }
        )
    return pd.DataFrame(rows)


def check_details(df, good_list):
    rejects = []
    rules = [
        (
            "file name does not match assessment_id",
            lambda d: d["file_id"] != d["assessment_id"],
        ),
        ("no category", lambda d: d["category"].isna()),
        (
            "not in the checked India list",
            lambda d: ~d["assessment_id"].isin(good_list["assessment_id"]),
        ),
    ]
    for reason, rule in rules:
        is_bad = rule(df)
        rejects.append(
            reject(
                df[is_bad].drop(columns="payload"),
                "assessments",
                "assessment_id",
                reason,
            )
        )
        df = df[~is_bad]
    return df.reset_index(drop=True), pd.concat(rejects, ignore_index=True)
