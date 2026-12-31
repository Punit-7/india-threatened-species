"""Make MADE-UP test data in the same shape as the IUCN Red List API v4.

None of this is real IUCN data. The species names are invented.
CI and the tests use it, so the real data never goes into GitHub.
Run: python tests/make_fixtures.py
"""

import json
import random
from pathlib import Path

random.seed(42)
OUT = Path(__file__).parent / "fixtures"

GROUPS = [  # (class_name, order, family, how many species)
    ("MAMMALIA", "CARNIVORA", "FELIDAE", 40),
    ("AVES", "PASSERIFORMES", "MUSCICAPIDAE", 70),
    ("REPTILIA", "SQUAMATA", "AGAMIDAE", 45),
    ("AMPHIBIA", "ANURA", "RANIDAE", 60),
    ("ACTINOPTERYGII", "CYPRINIFORMES", "CYPRINIDAE", 65),
    ("MAGNOLIOPSIDA", "FABALES", "FABACEAE", 55),
    ("INSECTA", "ODONATA", "LIBELLULIDAE", 35),
]
CATEGORIES = (
    ["LC"] * 50 + ["NT"] * 10 + ["VU"] * 14 + ["EN"] * 12 + ["CR"] * 6 + ["DD"] * 8
)
CATEGORY_NAMES = {
    "LC": "Least Concern",
    "NT": "Near Threatened",
    "VU": "Vulnerable",
    "EN": "Endangered",
    "CR": "Critically Endangered",
    "DD": "Data Deficient",
}
TRENDS = [("0", "Increasing"), ("1", "Decreasing"), ("2", "Stable"), ("3", "Unknown")]

# Sub-threat codes, names, and ways an assessor might describe them in prose.
THREATS = {
    "1_1": (
        "Housing & urban areas",
        [
            "Expanding towns and cities are replacing its habitat.",
            "Urban sprawl around the city has removed much of the range.",
        ],
    ),
    "2_1_3": (
        "Agro-industry farming",
        [
            "Forest is being cleared for tea and coffee plantations.",
            "Large areas were converted to rubber estates.",
        ],
    ),
    "2_3_2": (
        "Small-holder grazing",
        [
            "Livestock grazing degrades the grassland it needs.",
            "Cattle and goats trample the breeding sites.",
        ],
    ),
    "3_2": (
        "Mining & quarrying",
        [
            "Sand mining and stone quarries destroy the river banks.",
            "Open-cast coal extraction has removed several sites.",
        ],
    ),
    "4_1": (
        "Roads & railroads",
        [
            "Many animals are killed by vehicles on highways.",
            "A new railway line cuts through the forest.",
        ],
    ),
    "5_1_1": (
        "Intentional use (hunting)",
        [
            "It is hunted for meat and traditional medicine.",
            "Poaching for skins continues.",
        ],
    ),
    "5_3_5": (
        "Logging (large scale)",
        [
            "Commercial timber extraction thins the forest.",
            "Selective felling of large trees removes nest sites.",
        ],
    ),
    "5_4_1": (
        "Fishing (intentional)",
        [
            "It is caught in large numbers by local fisheries.",
            "Dynamite fishing is reported from the lower reaches.",
        ],
    ),
    "6_1": (
        "Recreational activities",
        [
            "Tourists disturb nesting birds on the beaches.",
            "Trekking groups trample the alpine meadows.",
        ],
    ),
    "7_2_1": (
        "Dams (abstraction)",
        [
            "Dams and water extraction have dried the lower river.",
            "A hydroelectric project changed the flow downstream.",
        ],
    ),
    "7_1_1": (
        "Fire frequency increase",
        [
            "Frequent fires set to clear undergrowth burn its habitat.",
            "Burning has become more frequent in the dry season.",
        ],
    ),
    "8_1_2": (
        "Invasive species",
        [
            "The introduced tilapia competes for food.",
            "Lantana camara has spread through the understorey.",
        ],
    ),
    "9_3_3": (
        "Agricultural effluents",
        [
            "Pesticide run-off from farms poisons the streams.",
            "Fertiliser run-off causes algal blooms.",
        ],
    ),
    "9_1_1": (
        "Sewage",
        [
            "Untreated sewage from towns enters the river.",
            "Domestic waste water pollutes the wetland.",
        ],
    ),
    "11_1": (
        "Habitat shifting & alteration",
        [
            "Warming is pushing suitable habitat uphill.",
            "Rising temperatures shrink the cloud forest.",
        ],
    ),
    "11_4": (
        "Storms & flooding",
        [
            "Cyclones and storm surges destroy the coastal nests.",
            "Severe floods wash away eggs.",
        ],
    ),
}
DISTRACTORS = [
    "There is no evidence that hunting is a threat to this species.",
    "Pollution is not thought to affect it.",
    "The species tolerates some grazing.",
]
TIMINGS = ["Ongoing"] * 8 + ["Past, Unlikely to Return", "Future"]
SCOPES = ["Whole (>90%)", "Majority (50-90%)", "Minority (<50%)", "Unknown"]
SEVERITIES = [
    "Rapid Declines",
    "Slow, Significant Declines",
    "Causing/Could cause fluctuations",
    "Negligible declines",
    "Unknown",
]


def make_assessment(i, cls, order, family, category):
    sis_id = 900000 + i
    assessment_id = 5000000 + i * 7
    genus = f"Fictus{cls[:3].lower()}"
    epithet = f"indicus{i:03d}"
    threats, sentences = [], []
    threatened = category in {"CR", "EN", "VU", "NT"}
    n = random.choice([1, 2, 2, 3, 3, 4]) if threatened else random.choice([0, 1])
    for code in random.sample(sorted(THREATS), n):
        name, phrases = THREATS[code]
        threats.append(
            {
                "code": code,
                "description": {"en": name},
                "timing": random.choice(TIMINGS),
                "scope": random.choice(SCOPES),
                "severity": random.choice(SEVERITIES),
                "score": random.choice(
                    ["Low Impact: 4", "Medium Impact: 6", "High Impact: 8"]
                ),
                "text": None,
                "ias": None,
                "virus": None,
                "internationalTrade": None,
            }
        )
        if random.random() > 0.1:  # 10% of coded threats are not described in the text
            sentences.append(random.choice(phrases))
    if random.random() < 0.08:  # 8% of texts mention a threat that is not coded
        sentences.append(random.choice(THREATS[random.choice(sorted(THREATS))][1]))
    if random.random() < 0.25:
        sentences.append(random.choice(DISTRACTORS))
    random.shuffle(sentences)
    text = "<p>" + " ".join(sentences) + "</p>" if sentences else None
    trend = random.choice(TRENDS)
    endemic = random.random() < 0.3
    return {
        "assessment_id": assessment_id,
        "sis_taxon_id": sis_id,
        "assessment_date": f"{random.randint(2008, 2025)}-0{random.randint(1, 9)}-15T00:00:00.000+00:00",
        "year_published": str(random.randint(2009, 2026)),
        "latest": True,
        "possibly_extinct": category == "CR" and random.random() < 0.2,
        "possibly_extinct_in_the_wild": False,
        "criteria": None if category in {"LC", "DD", "NT"} else "B1ab(iii)",
        "url": f"https://www.iucnredlist.org/species/{sis_id}/{assessment_id}",
        "citation": "MADE-UP TEST DATA, not an IUCN assessment.",
        "red_list_category": {
            "code": category,
            "description": {"en": CATEGORY_NAMES[category]},
        },
        "population_trend": {"code": trend[0], "description": {"en": trend[1]}},
        "taxon": {
            "sis_id": sis_id,
            "scientific_name": f"{genus} {epithet}",
            "kingdom_name": "PLANTAE" if cls == "MAGNOLIOPSIDA" else "ANIMALIA",
            "class_name": cls,
            "order_name": order,
            "family_name": family,
            "genus_name": genus,
            "species_name": epithet,
            "common_names": [
                {
                    "name": f"Test {cls.title()} {i}",
                    "main": True,
                    "language": {"code": "eng", "description": {"en": "English"}},
                }
            ],
        },
        "threats": threats,
        "documentation": {
            "rationale": "<p>Made-up rationale.</p>",
            "threats": text,
            "habitats": "<p>Made-up habitat text.</p>",
            "measures": None,
        },
        "locations": [
            {
                "code": "IN",
                "description": {"en": "India"},
                "is_endemic": endemic,
                "origin": "Native",
                "presence": "Extant",
            }
        ],
        "systems": [{"code": "0", "description": {"en": "Terrestrial"}}],
    }


def main():
    (OUT / "assessments").mkdir(parents=True, exist_ok=True)
    listing, i = [], 0
    for cls, order, family, count in GROUPS:
        for _ in range(count):
            i += 1
            category = random.choice(CATEGORIES)
            a = make_assessment(i, cls, order, family, category)
            listing.append(
                {
                    k: a[k]
                    for k in [
                        "assessment_date",
                        "year_published",
                        "latest",
                        "possibly_extinct",
                        "possibly_extinct_in_the_wild",
                        "sis_taxon_id",
                        "criteria",
                        "url",
                        "assessment_id",
                    ]
                }
                | {
                    "taxon_scientific_name": a["taxon"]["scientific_name"],
                    "red_list_category_code": category,
                    "code": "IN",
                    "code_type": "country",
                    "scopes": [{"description": {"en": "Global"}, "code": "1"}],
                }
            )
            if category in {"CR", "EN", "VU", "NT"}:
                path = OUT / "assessments" / f"{a['assessment_id']}.json"
                path.write_text(json.dumps(a, indent=1))
    # Two bad rows, so the checks have something to catch.
    listing.append(dict(listing[0]))  # an exact duplicate
    listing.append(
        dict(listing[1], assessment_id=1, sis_taxon_id=1, red_list_category_code="XX")
    )  # an unknown category
    (OUT / "india_list.json").write_text(json.dumps(listing, indent=1))
    (OUT / "red_list_version.json").write_text(
        json.dumps({"red_list_version": "TEST-1"})
    )
    print(
        f"list rows: {len(listing)}, detail files: {len(list((OUT / 'assessments').glob('*.json')))}"
    )


if __name__ == "__main__":
    main()
