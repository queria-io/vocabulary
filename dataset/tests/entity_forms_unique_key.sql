select entity, position
from {{ ref('entity_forms') }}
group by all
having count(*) > 1
