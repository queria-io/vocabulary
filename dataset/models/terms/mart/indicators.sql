{# 指標 #}

select * exclude (position, sources, entities)
from {{ ref('stg_indicators') }}
order by name
