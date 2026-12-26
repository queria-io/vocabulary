{# 関係 #}

select * exclude (position, sources)
from {{ ref('stg_relations') }}
order by position
