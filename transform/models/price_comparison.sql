{{ config(materialized='table') }}

-- keeps only fair prices, also sorts plans into types and removes prices that arent comparable
select
    p.hospital, p.code, p.description, p.setting,
    p.payer, n.insurer, p.plan,
      case
        when n.insurer in ('VACCN', 'USP Naphcare') then 'government'
        when lower(p.plan) ~ 'medicare' then 'medicare'
        when lower(p.plan) ~ 'medicaid' then 'medicaid'
        when lower(p.plan) ~ 'exchange|marketplace|ifp|pathway|^oscar$|cigna connect' then 'exchange'
        when lower(p.plan) ~ 'commercial|hmo|ppo|pos|local plus|core|charter|surest' then 'commercial'
        when lower(p.plan) ~ '^cigna(-[a-z])?$|^kaiser_sf|heritage|blue hpn|whole health' then 'commercial'
        when lower(p.plan) ~ '^alliant$|^united healthcare$' then 'commercial'
        else 'other'
    end as plan_type,
    p.price, p.method
from {{ ref('stg_prices') }} as p
join {{ ref('insurer_names') }} as n
    on p.payer = n.payer
where p.billing_class is distinct from 'professional'
  and p.modifiers is null
  and p.price_type = 'fixed'