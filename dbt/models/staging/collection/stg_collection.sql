with

source as (

    select * from {{ source('collection', 'events') }}

),

renamed as (

    select
        event_id,
        user_id,
        item_id,
        event_type,
        recorded_at,
        event_date,
        card_id,
        language_code,
        finish,
        condition as card_condition,
        price_paid::decimal(12, 2) as price_paid,
        origin as entry_origin
    from source

)

select * from renamed
