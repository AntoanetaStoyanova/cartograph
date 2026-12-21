-- Un `reverse_holo` sans carte à variante reverse dans son set et son code n'a pas de sens.
select
    baseline.week_start,
    baseline.market,
    baseline.set_id,
    baseline.rarity_code
from {{ ref('mart_price_baseline') }} as baseline
where
    baseline.finish = 'reverse_holo'
    and not exists (
        select 1
        from {{ ref('dim_card') }} as cards
        where
            cards.is_current
            and cards.has_reverse_variant
            and cards.set_id = baseline.set_id
            and cards.rarity_code = baseline.rarity_code
            and (cards.language_code = 'ja') = (baseline.market = 'ja')
    )
