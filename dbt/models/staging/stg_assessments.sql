-- One row per full assessment. Pull plain columns out of the jsonb payload.
select
    assessment_id,
    sis_taxon_id,
    payload -> 'taxon' ->> 'scientific_name'          as scientific_name,
    (
        select cn ->> 'name'
        from jsonb_array_elements(payload -> 'taxon' -> 'common_names') as cn
        where (cn ->> 'main')::boolean
        limit 1
    )                                                  as common_name,
    payload -> 'taxon' ->> 'kingdom_name'             as kingdom_name,
    payload -> 'taxon' ->> 'class_name'               as class_name,
    payload -> 'taxon' ->> 'order_name'               as order_name,
    payload -> 'taxon' ->> 'family_name'              as family_name,
    payload -> 'red_list_category' ->> 'code'         as category,
    payload ->> 'criteria'                            as criteria,
    payload -> 'population_trend' -> 'description' ->> 'en' as population_trend,
    (payload ->> 'year_published')::int               as year_published,
    (payload ->> 'possibly_extinct')::boolean         as possibly_extinct,
    exists (
        select 1
        from jsonb_array_elements(payload -> 'locations') as loc
        where loc ->> 'code' = 'IN' and (loc ->> 'is_endemic')::boolean
    )                                                  as is_endemic_india,
    payload -> 'documentation' ->> 'threats'          as threat_text_html,
    payload ->> 'url'                                 as url
from {{ source('raw', 'assessments') }}