with

events as (

    select * from {{ ref('stg_collection') }}

),

states as (

    select * from events
    where event_type != 'remove'
    qualify row_number() over (partition by item_id order by recorded_at desc) = 1

),

removals as (

    select
        item_id,
        event_date as removed_on
    from events
    where event_type = 'remove'

),

items as (

    select
        states.item_id,
        states.user_id,
        states.card_id,
        states.language_code,
        states.finish,
        case when states.finish = 'reverse' then 'reverse_holo' else 'base' end
            as value_finish,
        states.card_condition,
        states.price_paid,
        states.event_date as acquired_on,
        removals.removed_on,
        removals.removed_on is null as is_owned
    from states
    left join removals
        on states.item_id = removals.item_id

),

-- une seule semaine pour toute la collection : une carte sans valeur cette semaine-là
-- reste vide plutôt que de reprendre une valeur plus ancienne
latest_values as (

    select * from {{ ref('mart_public_card_values') }}
    qualify week_start = max(week_start) over ()

),

final as (

    select
        items.item_id,
        items.user_id,
        items.card_id,
        items.language_code,
        items.finish,
        items.value_finish,
        items.card_condition,
        items.price_paid,
        items.acquired_on,
        items.removed_on,
        items.is_owned,
        latest_values.week_start as value_week_start,
        latest_values.value_band,
        latest_values.is_low_confidence,
        case
            when items.price_paid > 0
                then round(
                    (latest_values.value_band - items.price_paid)
                    / items.price_paid * 100,
                    1
                )::decimal(12, 1)
        end as margin_pct
    from items
    left join latest_values
        on
            items.is_owned
            and items.card_id = latest_values.card_id
            and items.language_code = latest_values.language_code
            and items.value_finish = latest_values.finish

)

select * from final
