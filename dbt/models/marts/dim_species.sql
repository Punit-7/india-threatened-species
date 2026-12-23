-- One row per at-risk species (CR, EN, VU, NT) found in India.
with threat_counts as (
    select assessment_id, count(*) as n_threat_codes
    from {{ ref('stg_threats') }}
    group by assessment_id
)
select
    md5(a.sis_taxon_id::text)                       as species_key,  -- stable surrogate key
    a.sis_taxon_id,
    a.assessment_id,
    a.scientific_name,
    a.common_name,
    a.kingdom_name,
    a.class_name,
    coalesce(g.group_name, 'Other')                 as group_name,
    a.order_name,
    a.family_name,
    a.category,
    c.category_name,
    c.risk_rank,
    c.is_threatened,
    a.criteria,
    coalesce(a.population_trend, 'Unknown')         as population_trend,
    a.year_published,
    a.possibly_extinct,
    a.is_endemic_india,
    coalesce(t.n_threat_codes, 0)                   as n_threat_codes,
    a.threat_text_html is not null                  as has_threat_text,
    a.url
from {{ ref('stg_assessments') }} as a
left join {{ ref('red_list_categories') }} as c on c.category = a.category
left join {{ ref('class_groups') }} as g on g.class_name = a.class_name
left join threat_counts as t on t.assessment_id = a.assessment_id