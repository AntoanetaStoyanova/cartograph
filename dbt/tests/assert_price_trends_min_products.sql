-- Un groupe sous le seuil laisserait deviner la variation d'une carte seule.
select
    week_start,
    market,
    scope,
    scope_id,
    rarity_code,
    finish,
    tracked_products
from {{ ref('mart_price_trends') }}
where tracked_products < {{ var('min_trend_products') }}
