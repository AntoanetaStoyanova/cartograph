-- Exemplaires dont la carte n'existe pas au catalogue dans cette langue.
-- Avertissement : le run réel construit aussi l'exemple, qui ne doit pas bloquer
-- l'export public.
{{ config(severity='warn') }}

select
    collection.item_id,
    collection.card_id,
    collection.language_code
from {{ ref('fct_collection') }} as collection
left join {{ ref('dim_card') }} as cards
    on
        collection.card_id = cards.card_id
        and collection.language_code = cards.language_code
where cards.card_id is null
