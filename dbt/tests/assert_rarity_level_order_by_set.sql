-- En avertissement : dans un même set, le niveau n+1 doit coûter plus que le niveau n.
{{ config(severity = 'warn') }}

with

last_week as (

    select max(week_start) as week_start
    from {{ ref('int_price_weekly') }}

),

set_levels as (

    select
        products.set_id,
        products.rarity_level,
        median(weekly.median_trend_price) as median_price
    from {{ ref('int_price_weekly') }} as weekly
    inner join {{ ref('int_price_products') }} as products
        on weekly.cardmarket_product_id = products.cardmarket_product_id
    inner join last_week
        on weekly.week_start = last_week.week_start
    where
        products.market = 'europe'
        and weekly.finish = 'base'
        and products.set_id is not null
        and products.rarity_level is not null
    group by products.set_id, products.rarity_level
    having count(*) >= 3

),

pairs as (

    select
        lower_level.rarity_level as lower_level,
        higher_level.rarity_level as higher_level,
        higher_level.median_price > lower_level.median_price as is_ordered
    from set_levels as lower_level
    inner join set_levels as higher_level
        on
            lower_level.set_id = higher_level.set_id
            and higher_level.rarity_level = lower_level.rarity_level + 1

),

shares as (

    select
        lower_level,
        higher_level,
        count(*) as set_count,
        avg(is_ordered::int) as ordered_share
    from pairs
    group by lower_level, higher_level

)

select
    lower_level,
    higher_level,
    set_count,
    round(ordered_share, 2) as ordered_share
from shares
where ordered_share < 0.7
