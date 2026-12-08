-- Dernier jour seulement : un id corrigé par TCGdex garde son historique, sans carte.
select distinct prices.cardmarket_product_id
from {{ ref('fct_price_snapshot') }} as prices
left join {{ ref('int_cardmarket_products') }} as products
    on prices.cardmarket_product_id = products.cardmarket_product_id
where
    prices.price_date = (
        select max(latest.price_date) from {{ ref('fct_price_snapshot') }} as latest
    )
    and products.cardmarket_product_id is null
