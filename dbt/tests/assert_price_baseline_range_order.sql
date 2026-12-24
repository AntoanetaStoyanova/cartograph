-- La fourchette du groupe encadre sa valeur estimée.
select
    week_start,
    market,
    set_id,
    rarity_code,
    finish,
    value_low,
    estimated_value,
    value_high
from {{ ref('mart_price_baseline') }}
where not (value_low <= estimated_value and estimated_value <= value_high)
