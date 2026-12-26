select indicator, position
from {{ ref('indicator_sources') }}
group by all
having count(*) > 1
