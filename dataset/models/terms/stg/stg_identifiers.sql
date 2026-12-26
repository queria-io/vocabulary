{# identifiers.yml の項目を列に分ける #}

select
    position,
    item ->> '$.name' as name,
    (item -> '$.former_names')::varchar[] as former_names,
    item ->> '$.title.ja' as title,
    item ->> '$.title.en' as title_en,
    item ->> '$.publisher.ja' as publisher,
    item ->> '$.publisher.en' as publisher_en,
    item ->> '$.url' as url,
    item ->> '$.pattern' as pattern,
    (item -> '$.entities')::varchar[] as entities,
    (item ->> '$.entity_id')::boolean as is_entity_id,
    item ->> '$.same_as.wikidata' as wikidata_property,
    item ->> '$.same_as.org_id' as org_id,
    item ->> '$.same_as.iso_6523' as iso_6523,
    item ->> '$.reuse' as reuse,
    item ->> '$.names.sql' as names_sql,
    item ->> '$.history.sql' as history_sql,
    item ->> '$.history.dates' as history_date_basis
from {{ ref('raw_identifiers') }}
