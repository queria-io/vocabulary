{# entities/ の YAML の項目を列に分ける #}

select
    position,
    item ->> '$.name' as name,
    (item -> '$.former_names')::varchar[] as former_names,
    item ->> '$.kind' as kind,
    (item ->> '$.level')::integer as level,
    item ->> '$.title.ja' as title,
    item ->> '$.title.en' as title_en,
    item ->> '$.description.ja' as description,
    item ->> '$.description.en' as description_en,
    (item -> '$.aliases')::varchar[] as aliases,
    item ->> '$.url' as url,
    (item -> '$.forms')::json[] as forms,
    (item -> '$.relations')::json[] as relations
from {{ ref('raw_entities') }}
