{# relations.yml の項目を列に分ける #}

select
    position,
    item ->> '$.name' as name,
    item ->> '$.title.ja' as title,
    item ->> '$.title.en' as title_en,
    item ->> '$.inverse' as inverse,
    item ->> '$.description.ja' as description,
    item ->> '$.description.en' as description_en,
    item ->> '$.same_as.schema_org' as schema_org,
    item ->> '$.same_as.dcterms' as dcterms,
    item ->> '$.same_as.org' as w3c_org,
    item ->> '$.same_as.wikidata' as wikidata_property,
    item ->> '$.same_as.wikidata_inverse' as wikidata_inverse_property,
    item ->> '$.reason.ja' as reason,
    item ->> '$.reason.en' as reason_en,
    (item -> '$.sources')::json[] as sources
from {{ ref('raw_relations') }}
