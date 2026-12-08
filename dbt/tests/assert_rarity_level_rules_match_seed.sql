-- Exceptions : `Magnifique rare` est une traduction (cas A), `Rare` n'a pas de règle exprès
-- pour qu'un nom inconnu en « Rare » n'hérite pas du niveau 3.
with

seed_names as (

    select rarity, rarity_level
    from {{ ref('rarity_levels') }}
    where
        rarity_code not in ('none', 'promo', 'pocket')
        and rarity not in ('Magnifique rare', 'Rare')

),

ruled as (

    {{ rarity_level_rule('seed_names') }}

)

select
    seed_names.rarity,
    seed_names.rarity_level,
    ruled.mot_cle,
    ruled.rarity_level as rule_level
from seed_names
left join ruled
    on seed_names.rarity = ruled.rarity
where ruled.rarity_level is distinct from seed_names.rarity_level
