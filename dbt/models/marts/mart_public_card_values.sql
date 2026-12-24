with

groups as (

    select
        current_week.week_start,
        current_week.market,
        current_week.set_id,
        current_week.rarity_code,
        current_week.finish,
        {{ price_band('current_week.estimated_value') }} as value_band,
        {{ price_band('current_week.value_low') }} as value_low_band,
        {{ price_band('current_week.value_high') }} as value_high_band,
        (
            round(
                (current_week.estimated_value / previous_week.estimated_value - 1)
                * 40
            ) * 2.5
        )::decimal(6, 1) as change_band,
        current_week.is_low_confidence
    from {{ ref('mart_price_baseline') }} as current_week
    left join {{ ref('mart_price_baseline') }} as previous_week
        on
            current_week.week_start - interval 7 day = previous_week.week_start
            and current_week.market = previous_week.market
            and current_week.set_id = previous_week.set_id
            and current_week.rarity_code = previous_week.rarity_code
            and current_week.finish = previous_week.finish
            and current_week.fallback_level = previous_week.fallback_level

),

cards as (

    select
        card_id,
        language_code,
        set_id,
        rarity_code,
        has_reverse_variant,
        case when language_code = 'ja' then 'ja' else 'europe' end as market
    from {{ ref('dim_card') }}
    where is_current and set_id is not null and rarity_code is not null

),

card_finishes as (

    select
        *,
        'base' as finish
    from cards

    union all

    select
        *,
        'reverse_holo' as finish
    from cards
    where has_reverse_variant

),

final as (

    select
        card_finishes.card_id,
        card_finishes.language_code,
        card_finishes.finish,
        groups.week_start,
        groups.value_band,
        groups.value_low_band,
        groups.value_high_band,
        groups.change_band,
        groups.is_low_confidence
    from card_finishes
    inner join groups
        on
            card_finishes.market = groups.market
            and card_finishes.set_id = groups.set_id
            and card_finishes.rarity_code = groups.rarity_code
            and card_finishes.finish = groups.finish

)

select * from final
