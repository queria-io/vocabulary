{# kinds.yml の項目を列に分ける #}

select
    position,
    item ->> '$.name' as name,
    item ->> '$.title.ja' as title,
    item ->> '$.title.en' as title_en,
    item ->> '$.description.ja' as description,
    item ->> '$.description.en' as description_en,
    item ->> '$.schema_org' as schema_org
from {{ ref('raw_kinds') }}
