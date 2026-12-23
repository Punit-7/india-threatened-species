-- One row per species assessed in India (every category).
select
    assessment_id,
    sis_taxon_id,
    scientific_name,
    category,
    year_published,
    possibly_extinct
from {{ source('raw', 'india_list') }}