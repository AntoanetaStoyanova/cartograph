-- Le modèle publié n'a que les colonnes de la liste blanche : aucun prix collecté.
select column_name
from information_schema.columns
where
    table_schema = '{{ ref("mart_public_card_values").schema }}'
    and table_name = '{{ ref("mart_public_card_values").identifier }}'
    and column_name not in (
        'card_id', 'language_code', 'finish', 'week_start', 'value_band',
        'value_low_band', 'value_high_band', 'change_band', 'is_low_confidence'
    )
