-- Un produit qui mêle cartes japonaises et d'une autre langue n'a pas de marché sûr.
select
    cardmarket_product_id,
    count(distinct language_code) as language_count
from {{ ref('dim_card') }}
where is_current and cardmarket_product_id is not null
group by cardmarket_product_id
having
    bool_or(language_code = 'ja')
    and bool_or(language_code <> 'ja')
