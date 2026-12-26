{{ config(severity='warn') }}

with hospital_prices as (
    select code, hospital,
           percentile_cont(0.5) within group (order by typical_price) as price
    from {{ ref('hospital_comparison') }}
    where plan_type = 'medicare'
    group by code, hospital
),
usual as (
    select code,
           percentile_cont(0.5) within group (order by price) as usual_price
    from hospital_prices
    group by code
)
select h.code, h.procedure_name, h.hospital, h.insurer,
       h.typical_price, round(u.usual_price::numeric, 2) as usual_price
from {{ ref('hospital_comparison') }} as h
join usual as u on h.code = u.code
where h.plan_type = 'medicare'
  and h.typical_price > 2 * u.usual_price