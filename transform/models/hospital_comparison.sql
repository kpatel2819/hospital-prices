{{ config(materalized='table') }}
select 
    code,
    procedure_name,
    category,
    insurer,
    plan_type,
    hospital,
    round(percentile_cont(0.5) within group (order by price)::numeric, 2) as typical_price,
    count(*) as num_prices
from {{ ref("procedure_prices") }}
group by code, procedure_name, category, insurer, plan_type, hospital
 
-- for biggest gaps between insurances