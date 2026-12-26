select entity, relation, related_entity
from {{ ref('entity_relations') }}
group by all
having count(*) > 1
