{{ config(materialized='table') }}
select
    code,
    procedure_name,
    category,
    insurer,
    plan_type,
    hospital,
    round(percentile_cont(0.5) within group (order by price)::numeric, 2) as typical_price,
    min(price) as low_price,
    max(price) as high_price,
    string_agg(distinct method, ', ') as method,
    count(*) as num_prices
from {{ ref('procedure_prices') }}
group by code, procedure_name, category, insurer, plan_type, hospital