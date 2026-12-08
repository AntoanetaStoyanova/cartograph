{% macro rarity_level_rule(names) -%}
    select
        names.rarity,
        rules.mot_cle,
        rules.rarity_level
    from {{ names }} as names
    inner join {{ ref('rarity_level_rules') }} as rules
        on regexp_matches(
            lower(names.rarity),
            '(^|[^\pL\pN])' || rules.mot_cle || '($|[^\pL\pN])'
        )
    qualify row_number() over (
        partition by names.rarity order by rules.priorite desc, rules.mot_cle
    ) = 1
{%- endmacro %}
