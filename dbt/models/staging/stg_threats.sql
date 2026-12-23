-- One row per assessment per coded threat (for example 2_1_3 = agro-industry farming).
with threats as (
    select
        a.assessment_id,
        replace(t ->> 'code', '.', '_')   as threat_code,   -- accept 2.1.3 or 2_1_3
        t -> 'description' ->> 'en'       as threat_name,
        t ->> 'timing'                    as timing,
        t ->> 'scope'                     as scope,
        t ->> 'severity'                  as severity,
        t ->> 'score'                     as score_text
    from {{ source('raw', 'assessments') }} as a
    cross join lateral jsonb_array_elements(a.payload -> 'threats') as t
)
select
    assessment_id,
    threat_code,
    split_part(threat_code, '_', 1)::int                         as top_code,
    threat_name,
    timing,
    scope,
    severity,
    nullif(regexp_replace(score_text, '[^0-9]', '', 'g'), '')::int as impact_score
from threats