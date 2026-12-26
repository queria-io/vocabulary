{# 関係の取り出し方 #}

with unpacked as (
    select position as parent_position, name, unnest(sources) as source, generate_subscripts(sources, 1)::integer as position
    from {{ ref('stg_relations') }}
)

select
    name as relation,
    position,
    source ->> '$.subject' as subject,
    (source -> '$.objects')::varchar[] as objects,
    source ->> '$.dataset' as dataset,
    source ->> '$.license' as license,
    source ->> '$.source.title.ja' as source_title,
    source ->> '$.source.title.en' as source_title_en,
    source ->> '$.source.url' as source_url,
    source ->> '$.note.ja' as note,
    source ->> '$.note.en' as note_en,
    source ->> '$.sql' as sql
from unpacked
order by parent_position, position
