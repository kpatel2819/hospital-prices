select  
    hospital,
    code,
    description,
    setting,
    billing_class,
    modifiers,
    payer, 
    plan,
    price,
    method,     
        case    
            when lower(method) in ('fee schedule', 'case rate') then 'fixed' 
            when lower(method) = 'percent of total billed charges' then 'percentage'
            else 'other'
            end as price_type
    from {{source('raw', 'prices') }}
    where price is not null

-- offers light clean, "staging"