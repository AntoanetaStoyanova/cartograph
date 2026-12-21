-- En avertissement : un produit non ambigu relie deux séries ou deux codes de rareté.
{{ config(severity = 'warn') }}

select
    cards.cardmarket_product_id,
    count(distinct sets.serie_id) as serie_count,
    count(distinct cards.rarity_code) as rarity_code_count
from {{ ref('dim_card') }} as cards
left join {{ ref('dim_set') }} as sets
    on cards.set_id = sets.set_id
where
    cards.is_current
    and not cards.is_ambiguous_product
    and cards.cardmarket_product_id is not null
group by cards.cardmarket_product_id
having count(distinct sets.serie_id) > 1 or count(distinct cards.rarity_code) > 1
