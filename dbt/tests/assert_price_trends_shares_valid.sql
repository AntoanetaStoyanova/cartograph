-- Les trois parts sont des proportions et leur somme vaut 1 (à l'arrondi près).
select
    week_start,
    market,
    scope,
    scope_id,
    rarity_code,
    finish
from {{ ref('mart_price_trends') }}
where
    share_up is not null
    and (
        share_up not between 0 and 1
        or share_stable not between 0 and 1
        or share_down not between 0 and 1
        or abs(share_up + share_stable + share_down - 1) > 0.001
    )
