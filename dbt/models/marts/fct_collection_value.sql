with

items as (

    select * from {{ ref('fct_collection') }}

),

card_values as (

    select * from {{ ref('mart_public_card_values') }}

),

weeks as (

    select distinct week_start from card_values

),

users as (

    select distinct user_id from items

),

owned as (

    select
        items.user_id,
        weeks.week_start,
        items.item_id,
        items.price_paid,
        card_values.value_band
    from items
    cross join weeks
    left join card_values
        on
            items.card_id = card_values.card_id
            and items.language_code = card_values.language_code
            and items.value_finish = card_values.finish
            and weeks.week_start = card_values.week_start
    where
        items.acquired_on <= weeks.week_start + 6
        and (items.removed_on is null or items.removed_on > weeks.week_start + 6)

),

totals as (

    select
        user_id,
        week_start,
        count(*) as item_count,
        count(value_band) as valued_item_count,
        sum(value_band) as total_value,
        sum(price_paid) as total_paid,
        sum(price_paid) filter (
            where price_paid > 0 and value_band is not null
        ) as valued_paid_total,
        sum(value_band) filter (where price_paid > 0) as paid_value_total
    from owned
    group by user_id, week_start

),

final as (

    select
        users.user_id,
        weeks.week_start,
        coalesce(totals.item_count, 0) as item_count,
        coalesce(totals.valued_item_count, 0) as valued_item_count,
        totals.total_value::decimal(14, 2) as total_value,
        totals.total_paid::decimal(14, 2) as total_paid,
        totals.valued_paid_total::decimal(14, 2) as valued_paid_total,
        round(
            (totals.paid_value_total - totals.valued_paid_total)
            / totals.valued_paid_total * 100,
            1
        )::decimal(12, 1) as margin_pct
    from users
    cross join weeks
    left join totals
        on
            users.user_id = totals.user_id
            and weeks.week_start = totals.week_start

)

select * from final
