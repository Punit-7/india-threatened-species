-- How many species in India sit in each Red List category (from the full list).
select
    c.category,
    c.category_name,
    c.risk_rank,
    c.is_threatened,
    count(l.assessment_id)                                     as n_species,
    round(100.0 * count(l.assessment_id) / sum(count(l.assessment_id)) over (), 1) as pct_of_all
from {{ ref('red_list_categories') }} as c
left join {{ ref('stg_india_list') }} as l on l.category = c.category
group by c.category, c.category_name, c.risk_rank, c.is_threatened