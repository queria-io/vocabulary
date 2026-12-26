select relation, position
from {{ ref('relation_sources') }}
group by all
having count(*) > 1
