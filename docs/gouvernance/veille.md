---
type: reference
statut: en cours
redige_le: 2026-11-15
---

# Dossier de veille

*Rédigé le 15 novembre 2026. Revu à chaque porte (section « Révisions ») ; un changement vu entre deux portes est noté tout de suite.*

Ce dossier suit les sources de données, les services gratuits, les conditions légales et les outils dont dépend Cartograph. Chaque ligne donne la source consultée, la date de vérification, le constat et la décision du projet qui en découle.

## Méthode

- **Sources** : page officielle d'abord (documentation, conditions, licence, API du service) ; une source secondaire est marquée comme telle. Une page illisible est notée avec sa date et la raison.
- **Datation** : chaque ligne porte sa date de vérification. Une ligne non revue depuis la porte précédente est revérifiée à la porte suivante.
- **Critère** : un constat est gardé s'il change ou confirme une décision du projet (spec maîtresse, test de la porte 0, lot de la roadmap) ; sinon il n'entre pas dans le dossier.
- **Suite** : un constat qui change une décision est reporté dans la spec maîtresse et la roadmap le jour même.

## Sources de données

| Source | Vérifié le | Constat | Décision | Lot |
| --- | --- | --- | --- | --- |
| [FAQ de TCGdex](https://tcgdex.dev/faq) | 15 novembre 2026 | « free to use and requires no API key » ; « no published hard rate limits, but please be considerate » ; mise en cache locale conseillée | Source principale ; pause de 0,1 s entre deux requêtes, aucune relecture inutile | COL-01 |
| [Prix relayés par TCGdex](https://tcgdex.dev/markets-prices) | 15 novembre 2026 | Deux fournisseurs : Cardmarket (EUR, quotidien ; moyenne, bas, tendance, moyennes à 1, 7 et 30 jours, versions holo) et TCGplayer (USD, horaire à quotidien ; par variante) ; fournisseur absent si la carte n'est pas en vente ; aucune condition de redistribution sur la page | Collecte quotidienne suffisante ; prix manquants traités comme absents ; redistribution tranchée par T8 (voir « Veille légale ») | COL-01, T8 |
| [État des langues de TCGdex](https://api.tcgdex.net/status) | 15 novembre 2026 | Fiches de cartes : anglais 23 912 sur 24 140 (99,06 %), français 22 342 sur 23 007 (97,11 %), japonais 13 156 sur 19 261 (68,30 %) | Français suffisant (T2) ; japonais collecté mais exclu du modèle A, scan japonais en repli par code et numéro (T6) | COL-T2, JPN-01 |
| [Documentation de pokemontcg.io](https://docs.pokemontcg.io/) | 15 novembre 2026 | « New account registrations are no longer available » ; clés existantes valables jusqu'au 1er mars 2027 ; migration vers Scrydex conseillée | Inchangé depuis le 27 octobre 2026 : source abandonnée (F2, F5) | — |
| [Tarifs de Scrydex](https://scrydex.com/pricing) | 15 novembre 2026 | Aucune offre gratuite ; à partir de 29 $ par mois (5 000 crédits) | Écarté : contraire à N1 (aucun service payant) | — |
| [API TCGplayer](https://docs.tcgplayer.com/docs/getting-started) | 15 novembre 2026 | « We are no longer granting new API access at this time » | Prix TCGplayer seulement par TCGdex | — |
| [`tcgdex/price-history`](https://github.com/tcgdex/price-history) (API GitHub) | 15 novembre 2026 | Dernier commit le 9 juin 2025 ; aucune licence déclarée ; dépôt non archivé | Inchangé depuis T4 : écarté, aucun historique externe | COL-T4 |
| [`tcgdex/cards-database`](https://github.com/tcgdex/cards-database) (API GitHub) | 15 novembre 2026 | Licence MIT ; dernier push le 14 novembre 2026 | Catalogue maintenu ; republication avec attribution (T8) | STO-01 |

## Quotas des services gratuits

| Service | Vérifié le | Constat | Décision | Lot |
| --- | --- | --- | --- | --- |
| [Runners GitHub](https://docs.github.com/en/actions/reference/runners/github-hosted-runners) | 15 novembre 2026 | Linux standard d'un dépôt public : 4 processeurs, 16 Go, 14 Go de SSD ; « free and unlimited on public repositories » | Collecte et index d'embeddings dans `cartograph-data` (public) | ORC-01, EMB-01 |
| [Limites de GitHub Actions](https://docs.github.com/en/actions/reference/limits) | 15 novembre 2026 | 6 h par job ; 20 jobs simultanés au plus (offre gratuite) | Collecte la plus longue mesurée : 2 h 04 le lundi, près de 3 fois sous la limite ; index d'embeddings découpé sur plusieurs jours s'il dépassait 6 h (repli de T9) | ORC-01, EMB-T9 |
| [Releases GitHub](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases) | 15 novembre 2026 | Moins de 2 Gio par fichier, 1 000 fichiers par Release, ni taille totale ni bande passante limitées | Release mensuelle `data-AAAA-MM` de `cartograph-prices` : 32 fichiers au 15 novembre 2026, soit environ 65 par mois, loin des 1 000 | COL-02, STO-01 |
| [cron-job.org](https://cron-job.org/en/faq/) | 15 novembre 2026 | « entirely free of charge » ; jusqu'à une exécution par minute ; délai de 30 s par requête ; 64 Ko de réponse lus | L'appel `workflow_dispatch` répond 204 dès que l'exécution est demandée, sans attendre la collecte ([API REST de GitHub](https://docs.github.com/en/rest/actions/workflows#create-a-workflow-dispatch-event)) : délai sans effet | ORC-02 |
| [healthchecks.io](https://healthchecks.io/pricing/) | 15 novembre 2026 | Offre Hobbyist gratuite : 20 contrôles, 100 entrées de journal par contrôle | Un contrôle utilisé (« Collecte cartograph ») | SUR-01 |
| [Stockage de Hugging Face Hub](https://huggingface.co/docs/hub/storage-limits) | 15 novembre 2026 | Compte gratuit : stockage public « best-effort », 100 Go en privé ; 500 Go au plus par fichier | Index d'embeddings estimé à environ 38 Mo (18 345 cartes × 512 dimensions × 4 octets, open_clip) ou 28 Mo (384 dimensions, DINOv2) : sans contrainte, public ou privé | EMB-02 |
| [Notebooks Kaggle](https://www.kaggle.com/docs/notebooks) | 15 novembre 2026 | Page rendue en JavaScript, quota GPU illisible en texte ; le chiffre de la spec maîtresse vient d'une source secondaire | Point ouvert maintenu ; à relire connecté avant toute décision de fine-tuning (porte 2) | SCN-D1 |

## Veille légale

Constats tirés des textes ; pas un avis juridique.

| Sujet | Source | Vérifié le | Constat | Décision | Lot |
| --- | --- | --- | --- | --- | --- |
| Prix Cardmarket | [Conditions générales de Cardmarket](https://www.cardmarket.com/en/Policies/GeneralTermsAndConditions/D) du 26 novembre 2026 | 9 décembre 2026 | Lues les 8 et 9 décembre (traduction anglaise informative) : §9, présenter des prix sur un site externe demande un accord écrit ; §10, pas de reproduction publique des contenus ; rien sur le droit des bases de données | Prix jamais republiés ; risque accepté sur les valeurs dérivées ([risques.md](risques.md), R1) ; à relire à la porte 1 | T8, GOV-03 |
| Droit des bases de données | [Directive 96/9/CE](https://eur-lex.europa.eu/legal-content/FR/TXT/?uri=CELEX:31996L0009), articles 7 et 10 | 15 novembre 2026 | Le fabricant peut interdire l'extraction et la réutilisation d'une partie substantielle ; l'extraction répétée et systématique de parties non substantielles l'est aussi si elle lèse ses intérêts ; durée de 15 ans | Prix bruts dans le dépôt privé `cartograph-prices` ; seuls des agrégats et des prédictions sont publiés | T8, STO-01 |
| Prix TCGplayer | [Conditions d'utilisation de TCGplayer](https://www.tcgplayer.com/terms-of-use) du 27 septembre 2023 | 9 décembre 2026 | Lues les 8 et 9 décembre : « pricing information and card databases, are the property of TCGplayer, Inc. » ; collecte automatisée interdite sans permission ; rien sur les dérivés | Prix TCGplayer collectés par TCGdex, jamais republiés ni dérivés ; à relire à la porte 1 | T8 |
| Catalogue TCGdex | [Licence de `tcgdex/cards-database`](https://github.com/tcgdex/cards-database) (API GitHub) | 15 novembre 2026 | MIT ; la FAQ dit seulement « open source » | Catalogue republié sans images, avec attribution (README) | DOC-01 |
| Code d'open_clip | [Licence d'open_clip](https://github.com/mlfoundations/open_clip/blob/main/LICENSE) | 15 novembre 2026 | Texte MIT (© Ilharco et al., 2012-2021), non reconnu automatiquement par GitHub | Utilisable et citable | EMB-02 |
| Poids open_clip ViT-B/32 laion2b_s34b_b79k | [Fiche du modèle](https://huggingface.co/laion/CLIP-ViT-B-32-laion2B-s34B-b79K) | 15 novembre 2026 | Licence MIT ; la fiche déclare hors cadre « any deployed use case of the model - whether commercial or not », déconseille la recherche d'images même en environnement restreint et limite l'usage à l'anglais | Licence compatible ; usage hors cadre recommandé par les auteurs : critère à peser dans le choix d'EMB-02 et à citer s'il est retenu | EMB-02 |
| Code et poids DINOv2 | [Fiche `timm`](https://huggingface.co/timm/vit_small_patch14_dinov2.lvd142m), [dépôt `facebookresearch/dinov2`](https://github.com/facebookresearch/dinov2) | 15 novembre 2026 | Apache 2.0 pour le code et les poids ; aucune restriction d'usage dans la fiche ; `timm` sous Apache 2.0 | Utilisable, publication des vecteurs possible avec la mention de licence | EMB-02 |
| Publication sur Hugging Face | [Conditions de Hugging Face](https://huggingface.co/terms-of-service) | 15 novembre 2026 | L'auteur est seul responsable de ses contenus et garantit en avoir le droit ; un dépôt public donne à tout utilisateur une licence perpétuelle d'usage ; les mentions de licence ne peuvent pas être retirées | Seuls les vecteurs et le code sont publiés, jamais les images ; licence du modèle citée dans la fiche du dépôt d'index | EMB-02 |
| Kaggle | [Conditions de Kaggle](https://www.kaggle.com/terms) | 15 novembre 2026 | Page rendue en JavaScript, illisible sans navigateur | À lire avant un fine-tuning (porte 2) | SCN-D1 |
| RGPD | [Règlement 2016/679](https://eur-lex.europa.eu/legal-content/FR/TXT/?uri=CELEX:32016R0679), article 2, paragraphe 2, point c | 15 novembre 2026 | Le règlement ne s'applique pas au traitement « par une personne physique dans le cadre d'une activité strictement personnelle ou domestique » | Collection personnelle : activité personnelle, sous l'exclusion de l'article 2.2.c ; testeurs : l'application ne remonte rien, le projet ne traite aucune de leurs données ; à revoir si une remontée de données est ajoutée | GOV-01, GOV-03 |
| Marques Pokémon | [Mentions légales de Pokémon](https://www.pokemon.com/us/legal) | 15 novembre 2026 | « © 1995–2026 Nintendo/Creatures Inc./GAME FREAK inc. » ; noms des Pokémon déposés comme marques ; rien sur les images de cartes | Avertissement dans le README ; images de cartes jamais stockées ni publiées | DOC-01 |

## Veille technique

Dernières versions sur PyPI (et activité des dépôts GitHub), relevées le 15 novembre 2026 ; seules les lignes qui touchent un lot à venir. Le projet est en Python 3.13.

| Outil | Version, date | Constat | Décision | Lot |
| --- | --- | --- | --- | --- |
| open_clip (`open-clip-torch`) | 4.2.2, 10 novembre 2026 | MIT ; maintenu | Candidat d'EMB-02 ; version figée dans le module d'embedding | EMB-02 |
| `timm` (DINOv2) | 1.0.31, 3 novembre 2026 | Apache 2.0 ; maintenu | Candidat d'EMB-02 ; `img_size=224` comme en T9 | EMB-02 |
| PyTorch | 2.15.0, 28 octobre 2026 | Python 3.11 au moins | Version CPU (`--torch-backend cpu`), figée avec l'index | EMB-02 |
| DuckDB | 2.0.0, 21 octobre 2026 | Version majeure récente ; `dbt-duckdb` 1.11.1 accepte `duckdb>=1.0.0` sans borne haute ; un ticket ouvert (n° 870) et sa PR en attente (n° 871) sur les dépôts d'extensions de DuckDB 2.0 | Versions figées par `uv.lock` ; essai de DuckDB 2.0 au début de DBT-01, repli sur la dernière 1.x si un test échoue | DBT-01 |
| dbt-core et `dbt-duckdb` | 1.12.7 (12 novembre 2026) et 1.11.1 (26 octobre 2026) | Apache 2.0 ; adaptateur une version mineure derrière | Versions figées ensemble à DBT-01 | DBT-01 |
| NiceGUI | 4.0.0, 4 novembre 2026 | MIT ; version majeure récente, Python 3.11 au moins | Abandonné le 9 décembre 2026 : suppose un serveur et ne produit pas d'APK (spec infra, D23) | APP-T1 |
| Dash Mantine Components | 3.0.0, 30 octobre 2026 | MIT ; version majeure récente | Abandonné le 9 décembre 2026 avec NiceGUI | APP-T1 |
| Flet | Documentation consultée le 9 décembre 2026 | `flet build windows` et `flet build apk` ; paquets Android prébuildés pour numpy et opencv-python ; opencv-python en erreur sur Android (ticket n° 4850, contournement `extract_packages` depuis la 0.86) ; `onnxruntime` non confirmé ; interface en widgets Python, sans HTML ni CSS | Candidat du benchmark APP-T1, hors de la stack voulue (HTML, CSS, JavaScript) | APP-T1 |
| Backblaze B2 | Pages officielles lues le 8 décembre 2026 | 10 Go gratuits, 6,95 $ par To et par mois ensuite, téléchargement gratuit jusqu'à 3 fois le volume stocké ; inscription annoncée sans carte bancaire ; clés d'application avec expiration optionnelle | Retenu pour la copie hors GitHub (D16) ; quotas et défaut d'expiration d'une clé à confirmer à l'inscription | INF-01 |
| Cloudflare R2 | Pages officielles lues le 8 décembre 2026 | 10 Go-mois gratuits, 1 million d'écritures et 10 millions de lectures gratuites par mois, sortie gratuite ; carte bancaire non tranchée | Écarté au profit de B2 | INF-01 |
| EasyOCR | 1.7.2, 24 septembre 2024 | Apache 2.0 ; aucune version publiée depuis deux ans, dépôt encore actif (13 novembre 2026) | Comparé tel quel en OCR-01 ; installation à vérifier en Python 3.13 | OCR-01 |
| PaddleOCR | 3.7.0, 11 juin 2026 | Apache 2.0 ; `paddlepaddle` 3.3.1 publie des paquets pour Python 3.13 | Comparé en OCR-01 | OCR-01 |
| scikit-learn, LightGBM, XGBoost | 1.9.1 (10 septembre 2026), 4.7.0 (18 juillet 2026), 3.4.1 (15 août 2026) | XGBoost demande Python 3.12 au moins (compatible) | Pile du modèle A inchangée | MLA-01 |
| MLflow | 3.18.0, 3 novembre 2026 | Maintenu | Reste en P2, local | MLF-01 |
| Dagster et `dagster-dbt` | 1.13.32 et 0.29.32, relevées le 7 décembre 2026 | Apache 2.0 ; `dagster-dbt` déclare `dbt-core >=1.7,<1.13` en Python 3.13 ; essai réel avec dbt-core 1.12.7 réussi (108 contrôles sur l'échantillon, code de sortie 1 sur un test cassé) | Adopté sans serveur : `dagster asset materialize` éphémère dans GitHub Actions, groupe de dépendances `orchestration` ; Dagster+ (hébergé, payant) non retenu ; versions figées par `uv.lock` | ORC-03 |

## Changements constatés

Revérification du 15 novembre 2026 par rapport à la spec maîtresse (sources du 26 et du 27 octobre 2026) :

- Aucune décision à changer : pokemontcg.io, Scrydex, TCGplayer, `tcgdex/price-history` et les limites de GitHub sont tels que la spec les décrit.
- Chiffres nouveaux : couverture par langue de TCGdex, quotas de cron-job.org, healthchecks.io et Hugging Face, 20 jobs simultanés sur GitHub Actions.
- Le quota GPU de Kaggle reste non vérifié sur la page officielle (page non lisible sans navigateur).
- Conditions de Cardmarket et de TCGplayer : pages refusées sans navigateur le 15 novembre 2026 ; la lecture du 27 octobre 2026 tient jusqu'à la porte 1.
- Fiche du modèle open_clip laion2b : usage déployé déclaré hors cadre par les auteurs, alors que la licence MIT le permet. Fait nouveau pour EMB-02, sans changer de décision avant la comparaison des deux modèles.
- DuckDB 2.0 et NiceGUI 4.0 sont sortis en octobre et novembre 2026 : versions majeures à essayer au début de DBT-01 et d'APP-T1. NiceGUI a été abandonné le 9 décembre 2026 (voir Révisions).

## Révisions

| Date | Porte | Changement |
| --- | --- | --- |
| 15 novembre 2026 | 0 | Dossier créé (GOV-05) : sources de données, quotas et veille légale revérifiés sur les pages officielles ; versions des outils des lots à venir relevées |
| 7 décembre 2026 | 0 | Dagster et `dagster-dbt` relevés (ORC-03) : adoptés sans serveur, compatibilité avec dbt-core 1.12.7 essayée |
| 9 décembre 2026 | 0 | Infra revue (spec infra-cloud-donnees-app.md) : NiceGUI et Dash Mantine abandonnés ; Flet, Backblaze B2 et Cloudflare R2 relevés ; B2 retenu ; conditions de Cardmarket (CGV du 26.11.2026) et de TCGplayer (27.09.2023) relues |
