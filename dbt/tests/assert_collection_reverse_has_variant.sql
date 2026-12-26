-- Exemplaires saisis en reverse d'une carte que le catalogue dit sans variante reverse.
{{ config(severity='warn') }}

select
    collection.item_id,
    collection.card_id,
    collection.language_code
from {{ ref('fct_collection') }} as collection
inner join {{ ref('dim_card') }} as cards
    on
        collection.card_id = cards.card_id
        and collection.language_code = cards.language_code
where collection.finish = 'reverse' and not cards.has_reverse_variant
