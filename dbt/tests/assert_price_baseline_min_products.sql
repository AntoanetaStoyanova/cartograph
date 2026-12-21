-- Un groupe sous le seuil publierait le prix d'une carte seule (ou presque).
select
    week_start,
    market,
    set_id,
    rarity_code,
    finish,
    product_count
from {{ ref('mart_price_baseline') }}
where product_count < {{ var('min_baseline_products') }}
