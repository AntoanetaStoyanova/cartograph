with

cards as (

    select
        cardmarket_product_id,
        language_code,
        set_id,
        rarity_code,
        rarity_level,
        has_reverse_variant
    from {{ ref('dim_card') }}
    where
        is_current
        and not is_ambiguous_product
        and cardmarket_product_id is not null

),

sets as (

    select
        set_id,
        min(serie_id) as serie_id
    from {{ ref('dim_set') }}
    group by set_id

),

products as (

    select
        cardmarket_product_id,
        case
            when bool_and(language_code = 'ja') then 'ja' else 'europe'
        end as market,
        min(set_id) as set_id,
        min(rarity_code) as rarity_code,
        min(rarity_level) as rarity_level,
        bool_or(has_reverse_variant) as has_reverse_variant
    from cards
    group by cardmarket_product_id

),

final as (

    select
        products.cardmarket_product_id,
        products.market,
        products.set_id,
        sets.serie_id,
        products.rarity_code,
        products.rarity_level,
        products.has_reverse_variant
    from products
    left join sets
        on products.set_id = sets.set_id

)

select * from final
