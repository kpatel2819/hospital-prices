select
    *
from {{ ref('price_comparison') }}
where price <= 0

-- seeks for bad rows and passes if none found