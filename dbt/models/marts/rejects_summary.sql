-- How many rows the checks rejected, by source and reason.
-- A mart, so the app login can read it without raw access.
select source, reason, count(*) as n_rows
from {{ source('raw', 'rejects') }}
group by source, reason