import pandas as pd

import checks

GOOD = {"assessment_id": 10, "sis_taxon_id": 1, "taxon_scientific_name": "Panthera tigris",
        "red_list_category_code": "EN", "year_published": "2022", "latest": True,
        "possibly_extinct": False, "url": "u"}


def make(**changes):
    return dict(GOOD, **changes)


def test_good_row_is_kept():
    good, rejects = checks.check_list(checks.tidy_list([GOOD]))
    assert len(good) == 1 and len(rejects) == 0


def test_unknown_category_is_rejected():
    good, rejects = checks.check_list(checks.tidy_list([make(red_list_category_code="XX")]))
    assert len(good) == 0
    assert rejects["reason"].tolist() == ["unknown category"]


def test_missing_name_is_rejected():
    good, rejects = checks.check_list(checks.tidy_list([make(taxon_scientific_name=None)]))
    assert len(good) == 0
    assert rejects["reason"].tolist() == ["missing id or name"]


def test_duplicate_keeps_first_only():
    good, rejects = checks.check_list(checks.tidy_list([GOOD, GOOD]))
    assert len(good) == 1
    assert rejects["reason"].tolist() == ["duplicate assessment_id"]


def test_old_assessment_is_rejected():
    good, rejects = checks.check_list(checks.tidy_list([make(latest=False)]))
    assert rejects["reason"].tolist() == ["not the latest assessment"]


def test_every_reject_says_where_it_came_from():
    _, rejects = checks.check_list(checks.tidy_list([GOOD, GOOD, make(assessment_id=11,
                                                                      year_published="1850")]))
    assert set(rejects["source"]) == {"india_list"}
    assert pd.notna(rejects["raw_row"]).all()