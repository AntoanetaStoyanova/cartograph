with

collected as (

    select
        coalesce(cards.rarity, 'None') as rarity,
        cards.card_id,
        cards.set_id,
        cards.language_code
    from {{ ref('stg_tcgdex__cards') }} as cards
    where {{ not_pocket_set('cards.set_id') }}

),

unmapped as (

    select
        collected.rarity,
        'rarete_absente_du_seed' as motif,
        count(distinct collected.card_id) as nb_cartes,
        list_sort(list(distinct collected.set_id)) as set_ids,
        list_sort(list(distinct collected.language_code)) as langues
    from collected
    inner join {{ ref('int_rarity_mapping') }} as rarity_mapping
        on collected.rarity = rarity_mapping.rarity
    where rarity_mapping.rarity_code is null
    group by collected.rarity

),

-- Codes du seed portés par les mêmes cartes dans une autre langue.
translated as (

    select
        unmapped.rarity,
        other_mapping.rarity_code,
        other_mapping.rarity_level,
        count(distinct other.card_id) as nb_cartes
    from unmapped
    inner join collected as unmapped_cards
        on unmapped.rarity = unmapped_cards.rarity
    inner join collected as other
        on
            unmapped_cards.card_id = other.card_id
            and unmapped_cards.language_code != other.language_code
    inner join {{ ref('int_rarity_mapping') }} as other_mapping
        on other.rarity = other_mapping.rarity
    where
        other_mapping.rarity_code is not null
        and other_mapping.rarity_code != 'none'
    group by unmapped.rarity, other_mapping.rarity_code, other_mapping.rarity_level

),

candidates as (

    select
        rarity,
        count(*) as nb_codes,
        list(
            {
                'rarity_code': rarity_code,
                'nb_cartes': nb_cartes,
                'rarity_level': rarity_level
            }
            order by nb_cartes desc, rarity_code asc
        ) as codes_candidats
    from translated
    group by rarity

),

ruled as (

    {{ rarity_level_rule('unmapped') }}

),

suggested as (

    select
        unmapped.rarity,
        unmapped.motif,
        unmapped.nb_cartes,
        unmapped.set_ids,
        unmapped.langues,
        case
            when candidates.nb_codes = 1 then candidates.codes_candidats[1].rarity_code
        end as code_suggere,
        coalesce(
            candidates.codes_candidats,
            []::struct(rarity_code varchar, nb_cartes bigint, rarity_level integer)[]
        ) as codes_candidats,
        case
            when candidates.nb_codes = 1 then candidates.codes_candidats[1].rarity_level
            when candidates.nb_codes is null then ruled.rarity_level
        end as niveau_suggere,
        case
            when candidates.nb_codes = 1 then 'traduction'
            when candidates.nb_codes > 1 then 'ambiguite'
            else coalesce(ruled.mot_cle, 'aucune_regle')
        end as regle_niveau
    from unmapped
    left join candidates
        on unmapped.rarity = candidates.rarity
    left join ruled
        on unmapped.rarity = ruled.rarity

)

select * from suggested
