-- For each species group and threat: how many THREATENED species (CR, EN, VU)
-- face that threat now ("Ongoing"), and what share of the group that is.
with threatened as (
    select species_key, group_name
    from {{ ref('dim_species') }}
    where is_threatened
),
groups as (  -- every group, plus one "All groups" row
    select group_name, count(*) as n_threatened from threatened group by group_name
    union all
    select 'All groups', count(*) from threatened
),
hits as (
    select th.group_name, f.threat_code, f.threat, count(*) as n_species
    from {{ ref('fct_species_threat') }} as f
    join threatened as th on th.species_key = f.species_key
    where f.is_ongoing
    group by grouping sets ((th.group_name, f.threat_code, f.threat), (f.threat_code, f.threat))
)
select
    md5(coalesce(h.group_name, 'All groups') || '-' || h.threat_code::text) as summary_key,
    coalesce(h.group_name, 'All groups')                                    as group_name,
    h.threat_code,
    h.threat,
    h.n_species,
    g.n_threatened,
    round(100.0 * h.n_species / g.n_threatened, 1)                          as pct_of_group
from hits as h
join groups as g on g.group_name = coalesce(h.group_name, 'All groups')