{# 列の標準の名前 #}

select * exclude (position)
from {{ ref('stg_data_elements') }}
order by position
