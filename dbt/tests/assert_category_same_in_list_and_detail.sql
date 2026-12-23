-- The list and the full assessment must agree on the category.
select a.assessment_id, a.category as detail_category, l.category as list_category
from {{ ref('stg_assessments') }} as a
join {{ ref('stg_india_list') }} as l using (assessment_id)
where a.category <> l.category