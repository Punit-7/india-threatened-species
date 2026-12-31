# Which Indian species are most at risk, and why?

**Dashboard:** https://india-threatened-species.streamlit.app/
**Notebook:** https://punit-7.github.io/india-threatened-species/india_species_eda.html
**Power BI report:** https://punit-7.github.io/india-threatened-species/powerbi-report.pdf
(PDF of the page; the `.pbix` file stays local, see below)

![Power BI report](docs/powerbi.png)

The IUCN Red List is the global list of species at risk of extinction. Each
species has an assessment written by experts: a risk category, the threats it
faces, and some free text. I wanted to know which threats put the most
Indian species at risk, and whether different kinds of animals and plants face
different ones. So I pulled the assessments from the Red List API, cleaned
them, loaded them into PostgreSQL, modelled them with dbt, and built a
notebook, a dashboard and a Power BI report on top.

## What I found

Numbers are from Red List version 2026-2.

- 1,804 of the 11,635 Indian species on the list are threatened (15.5%):
  326 Critically Endangered, 791 Endangered and 687 Vulnerable. Another
  1,398 (12.0%) are Data Deficient, so the real share could be higher.
- The most common threat happening now is hunting, fishing and logging. It
  affects 957 of the 1,804 threatened species (53.0%). Towns and cities
  (46.5%) and farming and fish farms (45.9%) come next. One species can face
  several threats, so these shares add up to more than 100%.
- Groups differ a lot. Farming threatens 80 of 89 threatened birds (90%) but
  only 19 of 232 threatened bony fishes (8%).
- Flowering plants have the most threatened species by far: 716 of the 1,804.
- Species found only in India are in worse shape. Among the species I fetched
  in full, 1,087 of 1,300 endemic ones are threatened (83.6%), against 717 of
  969 others (74.0%). That comparison is between threatened and Near
  Threatened species only, because I did not fetch Least Concern ones.

## How it works

1. **Fetch.** Python calls the Red List API with a 0.6 second pause between
   calls, retries on busy-server errors, and saves one file per species, so a
   stopped download can carry on where it left off.
2. **Check.** Every row goes through named rules. A row that fails goes to a
   `rejects` table with the reason and the original row, so nothing is
   dropped silently. On the real data, 13 rows were rejected, all with old
   Lower Risk category codes (`LR/lc`, `LR/nt`).
3. **Load.** The checked data goes into PostgreSQL in one transaction. The
   full assessments are stored as `jsonb`, so I did not have to decide the
   table shape before I had looked at the data.
4. **Model.** dbt turns that into clean tables: 3 seeds, 3 staging views and
   6 mart tables, with 22 tests. A full build runs 34 checks: 33 pass and 1
   warns, on purpose. 97 threatened species have no threat coded by IUCN. That
   is a real gap in the source data, not a bug in my SQL, so the test warns
   instead of failing.
5. **Explore.** A notebook written as a short report: each chart has a
   written observation with a number, and the findings come with 95% ranges.
6. **Show.** A Streamlit dashboard reads the mart tables through a read-only
   database login. It cannot see the raw data. It runs on Streamlit Community
   Cloud, with the data on a free Neon PostgreSQL database. The same tables
   feed a Power BI report, built in Power BI Desktop with the same numbers.
   The colour and font theme is in `powerbi/theme.json`. The report file
   embeds the imported data, so it stays on my PC and is kept out of Git.
   The PDF and picture in `docs/` are what gets shared.
7. **Automate.** GitHub Actions runs the tests on every push, and builds the
   whole pipeline on a throwaway PostgreSQL with made-up data. A second
   workflow runs on the 1st of each month and only re-downloads when IUCN has
   published a new Red List version. That monthly job has not run against a
   new version yet.

## Run it yourself

You need Python 3.12, PostgreSQL, and a free IUCN API token.

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and fill in your database login and token. Create
an empty database called `species`, then:

```
dotenv run -- psql -f sql\create_raw.sql
dotenv run -- psql -v pw="a-strong-password" -f sql\create_app_reader.sql
python ingest\fetch_list.py
python ingest\fetch_details.py
python ingest\load.py
dotenv run -- dbt build --project-dir dbt --profiles-dir dbt
```

Run `create_app_reader.sql` before the dbt build, because the build gives that
login read access to the marts. Fetching the details takes about half an hour.

For the dashboard, put the read-only login in `.streamlit/secrets.toml`
(`PGHOST`, `PGUSER`, `PGPASSWORD`, `PGDATABASE`, `PGSSLMODE`), then:

```
streamlit run app\streamlit_app.py
```

Tests: `pytest` (6 tests for the cleaning rules).

## What this does not tell you

- It is a snapshot. Each species has one latest assessment, and those were
  published in different years, some more than ten years ago.
- Only species IUCN has assessed are here. Mammals, birds and amphibians are
  well covered. Insects, fungi and many plants are not.
- I fetched full assessments only for Critically Endangered, Endangered,
  Vulnerable and Near Threatened species (2,269). I can compare threats among
  at-risk species, not between at-risk and safe ones.
- "In India" is broad. It includes species recorded in India, among them some
  marine and migratory ones.
- A threat code says a threat is present. It does not say how much of a
  decline it caused.
- Some groups are tiny. Six have fewer than 10 threatened species, and corals
  show 97 to 100% for six different threats, which looks like one blanket
  assessment pattern. I would not read group differences from those rows.

## Data and licence

Data: IUCN 2026. The IUCN Red List of Threatened Species. Version 2026-2.
https://www.iucnredlist.org. Used under the Red List Terms of Use,
non-commercial. The data is not stored in this repository. Code: MIT (see
LICENSE).
