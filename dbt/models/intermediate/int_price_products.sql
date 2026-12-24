with

sets as (

    select
        set_id,
        min(serie_id) as serie_id
    from {{ ref('dim_set') }}
    group by set_id

),

cards as (

    select
        dim_card.cardmarket_product_id,
        dim_card.language_code,
        dim_card.set_id,
        sets.serie_id,
        dim_card.rarity_code,
        dim_card.rarity_level,
        dim_card.has_reverse_variant
    from {{ ref('dim_card') }} as dim_card
    left join sets
        on dim_card.set_id = sets.set_id
    where
        dim_card.is_current
        and not dim_card.is_ambiguous_product
        and dim_card.cardmarket_product_id is not null

),

final as (

    select
        cardmarket_product_id,
        case
            when bool_and(language_code = 'ja') then 'ja' else 'europe'
        end as market,
        case when count(distinct set_id) = 1 then min(set_id) end as set_id,
        case when count(distinct serie_id) = 1 then min(serie_id) end as serie_id,
        case when count(distinct rarity_code) = 1 then min(rarity_code) end
            as rarity_code,
        case when count(distinct rarity_level) = 1 then min(rarity_level) end
            as rarity_level,
        bool_or(has_reverse_variant) as has_reverse_variant
    from cards
    group by cardmarket_product_id

)

select * from final
