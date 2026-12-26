{# 名前で引くテーブルは、名前が重複しない #}

{% for table in ['kinds', 'entities', 'identifiers', 'relations', 'indicators', 'data_elements'] %}
select '{{ table }}' as table_name, name from {{ ref(table) }} group by all having count(*) > 1 or name is null
{{ 'union all' if not loop.last }}
{% endfor %}
