{# 種類 #}

select * exclude (position)
from {{ ref('stg_kinds') }}
order by position
