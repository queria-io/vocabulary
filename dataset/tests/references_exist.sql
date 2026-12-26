{# ほかのテーブルの name を指す値は、そのテーブルにある #}

select 'entities.kind' as reference, kind as value from {{ ref('entities') }} where kind not in (select name from {{ ref('kinds') }})
union all
select 'identifiers.entities', unnest(entities) from {{ ref('identifiers') }}
where not list_has_all((select list(name) from {{ ref('entities') }}), entities)
union all
select 'entity_relations.relation', relation from {{ ref('entity_relations') }} where relation not in (select name from {{ ref('relations') }})
union all
select 'data_elements.entity', entity from {{ ref('data_elements') }} where entity not in (select name from {{ ref('entities') }})
