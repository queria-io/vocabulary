{# 番号の種類 #}

select *
from {{ ref('stg_identifiers') }}
order by position
