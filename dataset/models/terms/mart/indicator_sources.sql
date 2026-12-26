{# 指標の取り出し方 #}

with by_country as (
    select i.name as indicator, 1 as part, s.position, 0 as other, s.source as item, null as other_item
    from {{ ref('stg_indicators') }} as i, unnest(i.sources) with ordinality as s(source, position)
),

by_entity as (
    select i.name as indicator, 2 as part, e.position, 0 as other, e.entity as item, null as other_item
    from {{ ref('stg_indicators') }} as i, unnest(i.entities) with ordinality as e(entity, position)
),

others as (
    select e.indicator, e.part, e.position, o.position as other, e.item, o.source as other_item
    from by_entity as e, unnest((e.item -> '$.others')::json[]) with ordinality as o(source, position)
),

every as (
    select *, coalesce(other_item, item) as source
    from (from by_country union all from by_entity union all from others)
)

select
    indicator,
    (row_number() over (partition by indicator order by part, position, other))::integer as position,
    case when item ->> '$.area' is null then (item -> '$.areas')::varchar[] else [item ->> '$.area'] end as country_codes,
    item ->> '$.entity' as entity,
    other = 0 as is_reference,
    coalesce((item ->> '$.comparable')::boolean, true) as is_comparable,
    source ->> '$.kind' as difference_kind,
    source ->> '$.difference.ja' as difference,
    source ->> '$.difference.en' as difference_en,
    source ->> '$.source.title.ja' as source_title,
    source ->> '$.source.title.en' as source_title_en,
    source ->> '$.source.url' as source_url,
    source ->> '$.note.ja' as note,
    source ->> '$.note.en' as note_en,
    source ->> '$.reason.ja' as reason,
    source ->> '$.reason.en' as reason_en,
    source ->> '$.sql' as sql
from every
order by indicator, position
