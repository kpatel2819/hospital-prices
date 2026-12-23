{{ config(materialized='table') }}

select
    p.hospital, p.code, p.description, p.setting,
    p.payer, n.insurer, p.plan, p.price, p.method
from {{ ref('stg_prices') }} as p
left join {{ ref('insurer_names') }} as n
    on p.payer = n.payer
where p.billing_class is distinct from 'professional'
  and p.modifiers is null
  and p.price_type = 'fixed'