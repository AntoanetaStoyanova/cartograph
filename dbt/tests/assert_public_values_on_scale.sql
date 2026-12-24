-- Valeur et fourchette sont des paliers de 5 %, la variation un multiple de 2,5.
with

scale as (

    select distinct round(power(1.05, k), 2) as band
    from range(-300, 400) as t (k)

)

select
    card_id,
    language_code,
    finish,
    week_start,
    value_band,
    value_low_band,
    value_high_band,
    change_band
from {{ ref('mart_public_card_values') }}
where
    value_band not in (select band from scale)
    or value_low_band not in (select band from scale)
    or value_high_band not in (select band from scale)
    or (change_band * 10) % 25 != 0
