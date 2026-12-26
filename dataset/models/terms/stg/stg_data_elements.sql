{# data_elements.csv の項目を列に分ける #}

select
    position,
    nullif(item ->> '$.name', '') as name,
    nullif(item ->> '$.title', '') as title,
    nullif(item ->> '$.schema_org', '') as schema_org,
    nullif(item ->> '$.gif_class', '') as gif_class,
    nullif(item ->> '$.gif_term', '') as gif_term,
    nullif(item ->> '$.imi_term', '') as imi_term,
    nullif(item ->> '$.entity', '') as entity,
    nullif(item ->> '$.type', '') as data_type,
    nullif(item ->> '$.format', '') as value_format,
    string_split(nullif(item ->> '$.aliases', ''), ';') as aliases,
    nullif(item ->> '$.note', '') as note
from {{ ref('raw_data_elements') }}
