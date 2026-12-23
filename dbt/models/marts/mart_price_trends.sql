{% set min_products = var('min_trend_products') %}

with

weekly as (

    select
        weekly.week_start,
        weekly.finish,
        weekly.median_trend_price as price,
        weekly.cardmarket_product_id,
        products.market,
        products.set_id,
        products.serie_id,
        products.rarity_code
    from {{ ref('int_price_weekly') }} as weekly
    inner join {{ ref('int_price_products') }} as products
        on weekly.cardmarket_product_id = products.cardmarket_product_id

),

memberships as (

    select
        week_start,
        market,
        finish,
        'set' as scope,
        set_id as scope_id,
        rarity_code,
        cardmarket_product_id,
        price
    from weekly
    where set_id is not null and rarity_code is not null

    union all

    select
        week_start,
        market,
        finish,
        'serie' as scope,
        serie_id as scope_id,
        rarity_code,
        cardmarket_product_id,
        price
    from weekly
    where serie_id is not null and rarity_code is not null

    union all

    select
        week_start,
        market,
        finish,
        'code' as scope,
        'all' as scope_id,
        rarity_code,
        cardmarket_product_id,
        price
    from weekly
    where rarity_code is not null

    union all

    select
        week_start,
        market,
        finish,
        'global' as scope,
        'all' as scope_id,
        'all' as rarity_code,
        cardmarket_product_id,
        price
    from weekly

),

keyed as (

    select
        *,
        market || '|' || finish || '|' || scope || '|' || scope_id || '|'
        || rarity_code as group_id
    from memberships

),

group_weeks as (

    select
        group_id,
        week_start,
        count(*) as product_count
    from keyed
    group by group_id, week_start

),

base_weeks as (

    select
        group_id,
        min(week_start) as base_week
    from group_weeks
    where product_count >= {{ min_products }}
    group by group_id

),

base_prices as (

    select
        keyed.group_id,
        keyed.cardmarket_product_id,
        keyed.price as base_price
    from keyed
    inner join base_weeks
        on
            keyed.group_id = base_weeks.group_id
            and keyed.week_start = base_weeks.base_week

),

ratios as (

    select
        keyed.group_id,
        keyed.week_start,
        keyed.market,
        keyed.finish,
        keyed.scope,
        keyed.scope_id,
        keyed.rarity_code,
        keyed.price::double / base_prices.base_price::double as ratio
    from keyed
    inner join base_prices
        on
            keyed.group_id = base_prices.group_id
            and keyed.cardmarket_product_id = base_prices.cardmarket_product_id
    inner join base_weeks
        on keyed.group_id = base_weeks.group_id
    where
        keyed.week_start >= base_weeks.base_week
        and keyed.price <= 3 * base_prices.base_price
        and keyed.price * 3 >= base_prices.base_price

),

indices as (

    select
        group_id,
        week_start,
        market,
        finish,
        scope,
        scope_id,
        rarity_code,
        count(*) as tracked_products,
        100 * exp(avg(ln(ratio))) as price_index
    from ratios
    group by group_id, week_start, market, finish, scope, scope_id, rarity_code
    having count(*) >= {{ min_products }}

),

pairs as (

    select
        current_week.group_id,
        current_week.week_start,
        case
            when current_week.price * 1000 >= previous_week.price * 1025 then 'up'
            when current_week.price * 1000 <= previous_week.price * 975 then 'down'
            else 'stable'
        end as direction
    from keyed as current_week
    inner join keyed as previous_week
        on
            current_week.group_id = previous_week.group_id
            and current_week.cardmarket_product_id = previous_week.cardmarket_product_id
            and previous_week.week_start = current_week.week_start - 7

),

shares as (

    select
        group_id,
        week_start,
        count(*) as pair_count,
        count(*) filter (where direction = 'up') as up_count,
        count(*) filter (where direction = 'stable') as stable_count,
        count(*) filter (where direction = 'down') as down_count
    from pairs
    group by group_id, week_start
    having count(*) >= {{ min_products }}

),

final as (

    select
        indices.week_start,
        indices.market,
        indices.scope,
        indices.scope_id,
        indices.rarity_code,
        indices.finish,
        indices.tracked_products,
        round(indices.price_index, 2)::decimal(10, 2) as price_index,
        round(
            (indices.price_index / previous_week.price_index - 1) * 100, 1
        )::decimal(6, 1) as weekly_change_pct,
        (shares.up_count::double / shares.pair_count)::decimal(5, 4) as share_up,
        (shares.stable_count::double / shares.pair_count)::decimal(5, 4)
            as share_stable,
        (shares.down_count::double / shares.pair_count)::decimal(5, 4)
            as share_down
    from indices
    left join indices as previous_week
        on
            indices.group_id = previous_week.group_id
            and previous_week.week_start = indices.week_start - 7
    left join shares
        on
            indices.group_id = shares.group_id
            and indices.week_start = shares.week_start

)

select * from final
