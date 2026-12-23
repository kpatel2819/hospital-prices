{{ config(materialized='table') }}

select 
    hospital,
    code,
    description,
    setting,
    payer, 
    plan,
    price,
    method
    from {{ref('stg_prices') }}
    where billing_class is distinct from 'professional' and modifiers is null and price_type = 'fixed'