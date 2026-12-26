# Échantillon de snapshots

Extrait des snapshots publics du catalogue (Release `catalogue` de `cartograph-data`), lu par `inv dbt --sample` et donc par `inv ci`, sans `data/snapshots/` ni appel aux APIs, et de prix fictifs : les vrais prix sont privés et ce dépôt est public. Chaque prix des `prices-*` vaut `0` ou `n + 0.37` avec `n ≥ 4000` (`tests/test_fixtures_prices.py`).

| Contenu | Cas couvert |
| ------- | ----------- |
| `en` `tk-xy-su` (30 cartes le 9, 29 le 16) | `tk-xy-su-26` disparue le 16, revenue dans `new-cards` le 17 (courante) ; trois catégories |
| `fr` `hgss3` (91 cartes) | `local_id` non numérique (`THREE`) ; catégories en français |
| `ja` `SV2P` (99 cartes) | 28 raretés vides |
| Sets `en` `tk-xy-su`, `fr` `hgss3`, `ja` `SV2P`, `ja` `M6` (le 17) | source `tcgdex.sets`, date de sortie et série |
| `ja` `M6-077`, `M6-078` | fiche corrigée par TCGdex le 12 (rareté provisoire `Mega Hyper Rare` → `Illustration rare`) : le modèle doit garder la version du 16 |
| `cards-2026-11-18`, au schéma de COL-05 (`fingerprint`, `removed_on`) | lecture par nom avec les fichiers plus anciens ; `fr` `hgss3-1` marquée `removed_on` le 18 (non courante, vue pour la dernière fois le 16, comptée dans `removed`) ; `tk-xy-su-26` de retour (comptée dans `added`) |
| `prices-2026-11-17` (20 produits), `-18`, `-19`, `-22`, `-23`, `-24`, `-25` et `-29` (191), au schéma `snapshot.PRICE_SCHEMA` | source `tcgdex.prices` ; produits du catalogue du 16 (`rn` : rang par `id_product`), les 20 premiers présents aussi le 17, valeurs différentes d'un jour à l'autre ; semaines du 16 et du 23 de quatre jours, dimanche compris : valeurs publiques et variation sur 7 jours calculées |
| Produit `rn = 1` | `cm_trend` et `cm_trend_holo` à `0` ; `tcgplayer_json` à trois finitions : `normal` (avec `directLowPrice` entier à `0`), `reverse-holofoil`, `holofoil` entièrement nulle |
| Produit `rn = 2` | toutes les `cm_*_holo` nulles sauf `cm_trend_holo` à `0` : pas de prix reverse |
| Produits `rn` multiples de 3 | aucune mesure `_holo` |
| Produits `rn` pairs | `tcgplayer_json` absent |

## Recette du catalogue

À rejouer depuis la racine du dépôt, après `uv run inv rebuild`, si le schéma des snapshots change :

```sql
copy (
    select * from 'data/snapshots/cards-2026-11-09.parquet'
    where (language, set_id) in (('en', 'tk-xy-su'), ('fr', 'hgss3'), ('ja', 'SV2P'))
       or card_id in ('M6-077', 'M6-078') and language = 'ja'
) to 'dbt/sample/snapshots/cards-2026-11-09.parquet' (format parquet, compression zstd);
copy (
    select * from 'data/snapshots/cards-2026-11-16.parquet'
    where (language, set_id) in (('en', 'tk-xy-su'), ('fr', 'hgss3'), ('ja', 'SV2P'))
       or card_id in ('M6-077', 'M6-078') and language = 'ja'
) to 'dbt/sample/snapshots/cards-2026-11-16.parquet' (format parquet, compression zstd);
copy (
    select * from 'data/snapshots/new-cards-2026-11-17.parquet'
    where (language, set_id) in (('en', 'tk-xy-su'), ('fr', 'hgss3'), ('ja', 'SV2P'))
       or card_id in ('M6-077', 'M6-078') and language = 'ja'
) to 'dbt/sample/snapshots/new-cards-2026-11-17.parquet' (format parquet, compression zstd);
copy (
    select * from 'data/snapshots/sets-2026-11-17.parquet'
    where (language, set_id) in (('en', 'tk-xy-su'), ('fr', 'hgss3'), ('ja', 'SV2P'), ('ja', 'M6'))
) to 'dbt/sample/snapshots/sets-2026-11-17.parquet' (format parquet, compression zstd);
```

Par exemple, la requête enregistrée dans `extract.sql` : `uv run python -c "import duckdb, sys; duckdb.sql(open(sys.argv[1]).read())" extract.sql`.

`cards-2026-11-18.parquet` n'est pas extrait des données : il réunit l'extrait du 16 et le `new-cards` du 17 (le second l'emporte), calcule `fingerprint` avec `card_fingerprint` sur `raw_json` et pose `removed_on = 2026-11-18` sur `fr` `hgss3-1`, à la main. Le réécrire au schéma `snapshot.CARD_SCHEMA` si ce schéma change.

## Recette des prix

Prix fictifs générés sans lire `data/` : relancer après tout changement de `snapshot.PRICE_SCHEMA` ou du catalogue du 16, depuis la racine du dépôt. Requête dans `prices.sql` :

```sql
create or replace macro fake(n) as round(n + 0.37, 2)::double;
create or replace temp table products as
select
    min(language) as language,
    min(card_id) as card_id,
    id_product,
    row_number() over (order by id_product) as rn
from 'dbt/sample/snapshots/cards-2026-11-16.parquet'
where id_product is not null
group by id_product;
create or replace temp table prices as
select
    p.language,
    p.card_id,
    p.id_product,
    d.day::timestamptz + interval 1 hour + p.rn * interval 1 second as fetched_at,
    d.day::timestamptz - interval 2 hour as cm_updated,
    'EUR' as cm_unit,
    4000 + p.rn * 100 + d.shift as n,
    p.rn,
    d.day
from products as p
cross join (
    values
        ('2026-11-17'::date, 0),
        ('2026-11-18'::date, 50),
        ('2026-11-19'::date, 10),
        ('2026-11-22'::date, 20),
        ('2026-11-23'::date, 30),
        ('2026-11-24'::date, 40),
        ('2026-11-25'::date, 60),
        ('2026-11-29'::date, 70)
) as d (day, shift)
where d.day != '2026-11-17' or p.rn <= 20;
create or replace temp table rows as
select
    language,
    card_id,
    id_product,
    fetched_at,
    cm_updated,
    cm_unit,
    fake(n) as cm_avg,
    fake(n + 1) as cm_low,
    if(rn = 1, 0, fake(n + 2)) as cm_trend,
    fake(n + 3) as cm_avg1,
    fake(n + 4) as cm_avg7,
    fake(n + 5) as cm_avg30,
    if(rn % 3 = 0 or rn = 2, null, fake(n + 6)) as cm_avg_holo,
    if(rn % 3 = 0 or rn = 2, null, fake(n + 7)) as cm_low_holo,
    case when rn in (1, 2) then 0 when rn % 3 = 0 then null else fake(n + 8) end
        as cm_trend_holo,
    if(rn % 3 = 0 or rn = 2, null, fake(n + 9)) as cm_avg1_holo,
    if(rn % 3 = 0 or rn = 2, null, fake(n + 10)) as cm_avg7_holo,
    if(rn % 3 = 0 or rn = 2, null, fake(n + 11)) as cm_avg30_holo,
    case
        when rn = 1 then json_object(
            'holofoil', json_object(
                'directLowPrice', null, 'highPrice', null, 'lowPrice', null,
                'marketPrice', null, 'midPrice', null, 'productId', 100000 + rn
            ),
            'normal', json_object(
                'directLowPrice', 0, 'highPrice', fake(n + 12),
                'lowPrice', fake(n + 13), 'marketPrice', fake(n + 14),
                'midPrice', fake(n + 15), 'productId', 100000 + rn
            ),
            'reverse-holofoil', json_object(
                'directLowPrice', null, 'highPrice', fake(n + 16),
                'lowPrice', fake(n + 17), 'marketPrice', fake(n + 18),
                'midPrice', fake(n + 19), 'productId', 100000 + rn
            ),
            'unit', 'USD',
            'updated', strftime(day - 1, '%Y-%m-%d') || 'T22:16:26.345Z'
        )::varchar
        when rn % 2 = 1 then json_object(
            'normal', json_object(
                'directLowPrice', fake(n + 12), 'highPrice', fake(n + 13),
                'lowPrice', fake(n + 14), 'marketPrice', fake(n + 15),
                'midPrice', fake(n + 16), 'productId', 100000 + rn
            ),
            'unit', 'USD',
            'updated', strftime(day - 1, '%Y-%m-%d') || 'T22:16:26.345Z'
        )::varchar
    end as tcgplayer_json,
    day
from prices;
```

Écriture au schéma exact (DuckDB écrirait des colonnes non nullables), dans `write.py`, lancé par `uv run python write.py prices.sql` ; le résultat est identique d'une exécution à l'autre :

```python
import sys

import duckdb
import pyarrow.parquet as pq

from cartograph.bin.collect.snapshot import PRICE_SCHEMA

con = duckdb.connect()
con.sql("set timezone = 'UTC'")
for query in open(sys.argv[1], encoding="utf-8").read().split(";"):
    if query.strip():
        con.sql(query)
days = con.sql("select distinct day::varchar from rows order by all").fetchall()
for (day,) in days:
    table = con.sql(
        f"select * exclude (day) from rows where day = '{day}' order by card_id, language"
    ).to_arrow_table()
    pq.write_table(
        table.cast(PRICE_SCHEMA),
        f"dbt/sample/snapshots/prices-{day}.parquet",
        compression="zstd",
    )
```

## Recette du journal de collection

`dbt/sample/collection/collection_events.parquet` est un journal inventé (variable dbt `collection_path`), sur des cartes `fr` `hgss3` qui ont une valeur dans l'échantillon. Ses prix payés sont fictifs (`n + 0.37`, `n ≥ 4000`). Il couvre les trois finitions, deux exemplaires d'une même carte, un achat antérieur à la première valeur, une correction, un retrait et un prix payé vide. Script, dans `journal.py`, lancé par `uv run python journal.py` depuis la racine du dépôt :

```python
from datetime import UTC, date, datetime
from decimal import Decimal

import pyarrow as pa
import pyarrow.parquet as pq

SCHEMA = pa.schema(
    [
        ("event_id", pa.string()),
        ("user_id", pa.string()),
        ("item_id", pa.string()),
        ("event_type", pa.string()),
        ("recorded_at", pa.timestamp("us", tz="UTC")),
        ("event_date", pa.date32()),
        ("card_id", pa.string()),
        ("language_code", pa.string()),
        ("finish", pa.string()),
        ("condition", pa.string()),
        ("price_paid", pa.decimal128(12, 2)),
        ("origin", pa.string()),
    ]
)
# item, type, jour de saisie, jour de l'événement, carte, finition, état, prix, origine
EVENTS = [
    ("i1", "add", 16, 16, "hgss3-42", "normal", "NM", "9000.37", "scan"),
    ("i2", "add", 17, 17, "hgss3-42", "normal", "LP", None, "scan"),
    ("i3", "add", 17, 10, "hgss3-81", "holo", None, "10000.37", "manuel"),
    ("i4", "add", 18, 18, "hgss3-11", "reverse", "EX", "7000.37", "scan"),
    ("i5", "add", 18, 18, "hgss3-26", "normal", "GD", "8000.37", "manuel"),
    ("i4", "correct", 19, 18, "hgss3-11", "reverse", "EX", "6000.37", "manuel"),
    ("i5", "remove", 24, 24, None, None, None, None, "manuel"),
    ("i6", "add", 25, 25, "hgss3-87", "holo", "NM", "13000.37", "scan"),
]

rows = [
    {
        "event_id": f"e{number}",
        "user_id": "testeur-1",
        "item_id": item,
        "event_type": kind,
        "recorded_at": datetime(2026, 11, recorded, 12, number, tzinfo=UTC),
        "event_date": date(2026, 11, day),
        "card_id": card,
        "language_code": None if card is None else "fr",
        "finish": finish,
        "condition": condition,
        "price_paid": None if price is None else Decimal(price),
        "origin": origin,
    }
    for number, (
        item,
        kind,
        recorded,
        day,
        card,
        finish,
        condition,
        price,
        origin,
    ) in enumerate(EVENTS, start=1)
]
pq.write_table(
    pa.Table.from_pylist(rows, schema=SCHEMA),
    "dbt/sample/collection/collection_events.parquet",
    compression="zstd",
)
```
