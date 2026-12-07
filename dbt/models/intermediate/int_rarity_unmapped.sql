with

collected as (

    select
        coalesce(cards.rarity, 'None') as rarity,
        cards.card_id,
        cards.set_id,
        cards.language_code
    from {{ ref('stg_tcgdex__cards') }} as cards
    where {{ not_pocket_set('cards.set_id') }}

),

unmapped as (

    select
        collected.rarity,
        'rarete_absente_du_seed' as motif,
        count(distinct collected.card_id) as nb_cartes,
        list_sort(list(distinct collected.set_id)) as set_ids,
        list_sort(list(distinct collected.language_code)) as langues
    from collected
    inner join {{ ref('int_rarity_mapping') }} as rarity_mapping
        on collected.rarity = rarity_mapping.rarity
    where rarity_mapping.rarity_code is null
    group by collected.rarity

)

select * from unmapped
