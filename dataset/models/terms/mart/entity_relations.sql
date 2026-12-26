{# 実体のつながり #}

with unpacked as (
    select position as parent_position, name, unnest(relations) as item, generate_subscripts(relations, 1)::integer as position
    from {{ ref('stg_entities') }}
)

select
    name as entity,
    item ->> '$.property' as relation,
    item ->> '$.entity' as related_entity
from unpacked
order by parent_position, position
