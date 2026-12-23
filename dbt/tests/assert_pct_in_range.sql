-- A share of a group can never be below 0 or above 100.
select * from {{ ref('fct_threat_summary') }} where pct_of_group < 0 or pct_of_group > 100