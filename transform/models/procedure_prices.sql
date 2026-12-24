select
    s.code,
    s.name as procedure_name,
    s.category,
    p.hospital,
    p.insurer,
    p.plan,
    p.plan_type,
    p.setting,
    p.price
from {{ ref('price_comparison') }} as p
join {{ ref('procedures') }} as s on p.code = s.code
where p.plan_type <> 'government'

-- prepares data for dashboard