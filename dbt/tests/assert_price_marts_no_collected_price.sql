-- depends_on: {{ ref('mart_price_trends') }}
-- Aucune colonne de prix collecté dans les marts de référence et de tendances.
select
    table_name,
    column_name
from information_schema.columns
where
    table_schema = '{{ ref("mart_price_baseline").schema }}'
    and table_name in ('{{ ref("mart_price_baseline").identifier }}', 'mart_price_trends')
    and (
        column_name in ('trend_price', 'low_price')
        or column_name like 'avg%\_price' escape '\'
    )
