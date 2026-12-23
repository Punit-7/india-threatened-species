-- One row: which Red List version is loaded, and when. The app shows it in the citation.
select red_list_version, loaded_at
from {{ source('raw', 'load_log') }}
order by loaded_at desc
limit 1