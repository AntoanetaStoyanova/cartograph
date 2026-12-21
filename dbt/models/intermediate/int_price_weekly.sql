with

prices as (

    select
        cardmarket_product_id,
        finish,
        price_date,
        trend_price
    from {{ ref('fct_price_snapshot') }}

),

collected_weeks as (

    select
        date_trunc('week', price_date)::date as week_start,
        count(distinct price_date) as collected_days
    from prices
    group by date_trunc('week', price_date)::date

),

last_collection as (

    select max(price_date) as last_date
    from prices

),

published_weeks as (

    select collected_weeks.week_start
    from collected_weeks
    cross join last_collection
    where
        collected_weeks.collected_days >= 4
        and not (
            collected_weeks.week_start
            = date_trunc('week', last_collection.last_date)::date
            and last_collection.last_date < collected_weeks.week_start + 6
        )

),

weekly as (

    select
        published_weeks.week_start,
        prices.cardmarket_product_id,
        prices.finish,
        median(prices.trend_price)::decimal(12, 4) as median_trend_price
    from prices
    inner join published_weeks
        on date_trunc('week', prices.price_date)::date = published_weeks.week_start
    inner join {{ ref('int_price_products') }} as products
        on prices.cardmarket_product_id = products.cardmarket_product_id
    where
        prices.trend_price is not null
        and (
            prices.finish = 'base'
            or (prices.finish = 'reverse_holo' and products.has_reverse_variant)
        )
    group by
        published_weeks.week_start,
        prices.cardmarket_product_id,
        prices.finish

)

select * from weekly
