{{ config(severity='warn') }}
-- A threatened species with no threat code is a data gap we want to see.
-- Warn, not fail: some real assessments have no coded threats.
select species_key, scientific_name, category
from {{ ref('dim_species') }}
where is_threatened and n_threat_codes = 0
