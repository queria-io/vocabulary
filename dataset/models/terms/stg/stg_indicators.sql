{# indicators/ の YAML の項目を列に分ける #}

select
    position,
    item ->> '$.name' as name,
    item ->> '$.title.ja' as title,
    item ->> '$.title.en' as title_en,
    (item -> '$.aliases')::varchar[] as aliases,
    item ->> '$.description.ja' as description,
    item ->> '$.description.en' as description_en,
    item ->> '$.unit.ja' as unit,
    item ->> '$.unit.en' as unit_en,
    item ->> '$.same_as.worldbank' as world_bank_code,
    item ->> '$.same_as.data_commons' as data_commons,
    (item -> '$.sources')::json[] as sources,
    (item -> '$.entities')::json[] as entities
from {{ ref('raw_indicators') }}
