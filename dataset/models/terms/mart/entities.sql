{# 実体 #}

select * exclude (position, forms, relations)
from {{ ref('stg_entities') }}
order by position
