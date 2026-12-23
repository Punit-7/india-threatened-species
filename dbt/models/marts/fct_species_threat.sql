-- One row per species per top-level threat (1 to 12).
-- A species with three farming sub-threats still counts once for "farming".
select
    md5(s.sis_taxon_id::text || '-' || t.top_code::text) as species_threat_key,
    s.species_key,
    t.top_code                                            as threat_code,
    tc.plain_name                                         as threat,
    count(*)                                              as n_sub_threats,
    bool_or(t.timing = 'Ongoing')                         as is_ongoing,
    max(t.impact_score)                                   as max_impact_score
from {{ ref('stg_threats') }} as t
join {{ ref('dim_species') }} as s on s.assessment_id = t.assessment_id
join {{ ref('threat_categories') }} as tc on tc.threat_code = t.top_code
group by 1, 2, 3, 4