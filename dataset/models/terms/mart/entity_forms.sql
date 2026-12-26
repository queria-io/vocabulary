{# コードの形 #}

with unpacked as (
    select position as parent_position, name, unnest(forms) as form, generate_subscripts(forms, 1)::integer as position
    from {{ ref('stg_entities') }}
)

select
    name as entity,
    position,
    form ->> '$.title.ja' as title,
    form ->> '$.title.en' as title_en,
    (form ->> '$.digits')::integer as digits,
    (form ->> '$.letters')::integer as letters,
    form ->> '$.pattern' as pattern,
    (form ->> '$.starts_with')::integer as starts_with_digits
from unpacked
order by parent_position, position
