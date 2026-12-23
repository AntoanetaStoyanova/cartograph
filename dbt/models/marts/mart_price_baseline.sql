{% set min_products = var('min_baseline_products') %}

with

weekly as (

    select
        weekly.week_start,
        weekly.finish,
        weekly.median_trend_price,
        products.market,
        products.set_id,
        products.serie_id,
        products.rarity_code,
        products.rarity_level
    from {{ ref('int_price_weekly') }} as weekly
    inner join {{ ref('int_price_products') }} as products
        on weekly.cardmarket_product_id = products.cardmarket_product_id

),

set_groups as (

    select
        week_start,
        market,
        finish,
        set_id,
        rarity_code,
        median(median_trend_price)::decimal(12, 4) as estimated_value,
        quantile_cont(median_trend_price, 0.25)::decimal(12, 4) as value_low,
        quantile_cont(median_trend_price, 0.75)::decimal(12, 4) as value_high,
        count(*) as product_count
    from weekly
    where set_id is not null and rarity_code is not null
    group by week_start, market, finish, set_id, rarity_code
    having count(*) >= {{ min_products }}

),

serie_groups as (

    select
        week_start,
        market,
        finish,
        serie_id,
        rarity_code,
        median(median_trend_price)::decimal(12, 4) as estimated_value,
        quantile_cont(median_trend_price, 0.25)::decimal(12, 4) as value_low,
        quantile_cont(median_trend_price, 0.75)::decimal(12, 4) as value_high,
        count(*) as product_count
    from weekly
    where serie_id is not null and rarity_code is not null
    group by week_start, market, finish, serie_id, rarity_code
    having count(*) >= {{ min_products }}

),

code_groups as (

    select
        week_start,
        market,
        finish,
        rarity_code,
        median(median_trend_price)::decimal(12, 4) as estimated_value,
        quantile_cont(median_trend_price, 0.25)::decimal(12, 4) as value_low,
        quantile_cont(median_trend_price, 0.75)::decimal(12, 4) as value_high,
        count(*) as product_count
    from weekly
    where rarity_code is not null
    group by week_start, market, finish, rarity_code
    having count(*) >= {{ min_products }}

),

level_groups as (

    select
        week_start,
        market,
        finish,
        rarity_level,
        median(median_trend_price)::decimal(12, 4) as estimated_value,
        quantile_cont(median_trend_price, 0.25)::decimal(12, 4) as value_low,
        quantile_cont(median_trend_price, 0.75)::decimal(12, 4) as value_high,
        count(*) as product_count
    from weekly
    where rarity_level is not null
    group by week_start, market, finish, rarity_level
    having count(*) >= {{ min_products }}

),

sets as (

    select
        set_id,
        min(serie_id) as serie_id
    from {{ ref('dim_set') }}
    group by set_id

),

cards as (

    select
        case when language_code = 'ja' then 'ja' else 'europe' end as market,
        set_id,
        rarity_code,
        rarity_level,
        has_reverse_variant
    from {{ ref('dim_card') }}
    where is_current and rarity_code is not null

),

targets as (

    select
        cards.market,
        cards.set_id,
        cards.rarity_code,
        min(cards.rarity_level) as rarity_level,
        min(sets.serie_id) as serie_id,
        bool_or(cards.has_reverse_variant) as has_reverse_variant
    from cards
    left join sets
        on cards.set_id = sets.set_id
    group by cards.market, cards.set_id, cards.rarity_code

),

target_finishes as (

    select
        market,
        set_id,
        serie_id,
        rarity_code,
        rarity_level,
        'base' as finish
    from targets

    union all

    select
        market,
        set_id,
        serie_id,
        rarity_code,
        rarity_level,
        'reverse_holo' as finish
    from targets
    where has_reverse_variant

),

weeks as (

    select distinct week_start
    from {{ ref('int_price_weekly') }}

),

resolved as (

    select
        weeks.week_start,
        target_finishes.market,
        target_finishes.set_id,
        target_finishes.rarity_code,
        target_finishes.finish,
        coalesce(
            set_groups.estimated_value,
            serie_groups.estimated_value,
            code_groups.estimated_value,
            level_groups.estimated_value
        ) as estimated_value,
        coalesce(
            set_groups.value_low,
            serie_groups.value_low,
            code_groups.value_low,
            level_groups.value_low
        ) as value_low,
        coalesce(
            set_groups.value_high,
            serie_groups.value_high,
            code_groups.value_high,
            level_groups.value_high
        ) as value_high,
        case
            when set_groups.product_count is not null then 'set_code'
            when serie_groups.product_count is not null then 'serie_code'
            when code_groups.product_count is not null then 'code'
            when level_groups.product_count is not null then 'level'
        end as fallback_level,
        coalesce(
            set_groups.product_count,
            serie_groups.product_count,
            code_groups.product_count,
            level_groups.product_count
        ) as product_count
    from target_finishes
    cross join weeks
    left join set_groups
        on
            weeks.week_start = set_groups.week_start
            and target_finishes.market = set_groups.market
            and target_finishes.finish = set_groups.finish
            and target_finishes.set_id = set_groups.set_id
            and target_finishes.rarity_code = set_groups.rarity_code
    left join serie_groups
        on
            weeks.week_start = serie_groups.week_start
            and target_finishes.market = serie_groups.market
            and target_finishes.finish = serie_groups.finish
            and target_finishes.serie_id = serie_groups.serie_id
            and target_finishes.rarity_code = serie_groups.rarity_code
    left join code_groups
        on
            target_finishes.rarity_code not in ('promo', 'none')
            and weeks.week_start = code_groups.week_start
            and target_finishes.market = code_groups.market
            and target_finishes.finish = code_groups.finish
            and target_finishes.rarity_code = code_groups.rarity_code
    left join level_groups
        on
            weeks.week_start = level_groups.week_start
            and target_finishes.market = level_groups.market
            and target_finishes.finish = level_groups.finish
            and target_finishes.rarity_level = level_groups.rarity_level

),

final as (

    select
        week_start,
        market,
        set_id,
        rarity_code,
        finish,
        estimated_value,
        value_low,
        value_high,
        fallback_level,
        product_count,
        (
            fallback_level in ('code', 'level')
            or (market = 'europe' and rarity_code in ('promo', 'none'))
        ) as is_low_confidence
    from resolved
    where fallback_level is not null

)

select * from final
