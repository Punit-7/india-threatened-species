-- Every CR, EN, VU or NT species in the list must have a full assessment, and the reverse.
-- Returns the assessment_ids that are in one place but not the other.
select assessment_id from {{ ref('stg_india_list') }} where category in ('CR', 'EN', 'VU', 'NT')
except
select assessment_id from {{ ref('stg_assessments') }}
union all
(select assessment_id from {{ ref('stg_assessments') }}
 except
 select assessment_id from {{ ref('stg_india_list') }})