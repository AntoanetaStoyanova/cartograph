---
type: reference
statut: en cours
redige_le: 2026-12-26
---

# Check-list de conformité

*Rédigé le 26 décembre 2026.*

Ce document dit, point par point, si Cartograph respecte les règles qui s'appliquent à lui, et sur quelle preuve. Ce n'est ni un avis juridique ni un audit de certification : c'est une auto-évaluation. Les données sont décrites dans le [plan de gouvernance des données](pgd.md), les risques cotés dans la [matrice](risques.md), les codes de lots expliqués dans [lots.md](lots.md).

**Statuts** : *Conforme* (respecté, preuve à l'appui), *Partiel* (respecté en partie, ou incertain), *Non conforme* (non respecté), *Sans objet*.

## Droit des bases de données et conditions d'utilisation

| Point | Statut | Preuve ou écart |
| --- | --- | --- |
| Catalogue TCGdex republié selon sa licence | Conforme | MIT, attribution « © TCGdex » dans le [README](../../README.md), aucune image |
| Usage raisonnable de l'API TCGdex | Conforme | Pause entre deux requêtes, nouvelles tentatives espacées, aucune relecture inutile |
| Prix bruts jamais republiés | Conforme | Dépôt privé ; liste blanche de colonnes et tests (R-COL-23, R-COL-24, R-PRX-20) |
| Extraction quotidienne des prix (directive 96/9/CE, article 7) | Partiel | Extraction systématique, par l'intermédiaire de TCGdex ; aucune licence sur les prix |
| Publication de valeurs dérivées des prix Cardmarket (directive et conditions) | Partiel | Aucun prix collecté n'est publié : les prix sont transformés en médianes par groupe de cartes, puis en paliers. Effet juridique incertain, sans accord écrit ; risque accepté (analyse ci-dessous) |
| Conditions de TCGplayer | Partiel | Prix reçus par TCGdex, ni publiés ni dérivés ; TCGplayer se dit propriétaire de ses prix |

### Analyse : valeurs dérivées des prix Cardmarket

**Les textes.** Conditions générales de Cardmarket du 26 novembre 2026, lues les 8 et 9 décembre 2026 dans leur [traduction anglaise](https://www.cardmarket.com/en/Policies/GeneralTermsAndConditions/D), informative : seule la version allemande fait foi.

- §9, sur l'API, qui ne sert qu'à gérer ses propres contenus : « The presentation of the trading cards and their respective prices on external websites require our prior written agreement ».
- §10 (résumé, non cité) : interdiction de diffuser ou de reproduire publiquement les contenus de la plateforme hors de l'usage prévu.

La [directive 96/9/CE](https://eur-lex.europa.eu/legal-content/FR/TXT/?uri=CELEX:31996L0009), article 7, permet en outre au fabricant d'une base d'interdire la réutilisation d'une partie substantielle, et la réutilisation répétée de parties non substantielles qui lèse ses intérêts. Elle s'applique sans contrat.

**Ce qui est publié.** Chaque semaine, par carte, finition et langue : un palier de valeur et de fourchette (paliers de 5 %), la variation sur 7 jours (multiple de 2,5 %) et un indicateur de fiabilité (R-PRX-20, R-PRX-21). La valeur est une médiane calculée sur un groupe de cartes comparables, pas le prix du produit. Plus tard, un prix prédit par paliers est prévu, plus proche du prix réel.

**Ce qui réduit le risque.** Aucun prix collecté n'est publié ; les valeurs sont agrégées et arrondies ; le projet est gratuit, sans publicité ; aucune image.

**Ce qui ne le couvre pas.** Aucun accord écrit n'a été demandé. La publication est hebdomadaire et porte sur tout le catalogue : une valeur « proche d'un prix » reste discutable au regard du §9. L'API de Cardmarket n'est pas utilisée et les conditions ne disent rien d'une collecte par un tiers : leur opposabilité au projet est incertaine. L'arrondi et l'agrégation ne sont pas une exception prévue par la directive.

**Décision.** Risque accepté le 9 décembre 2026, sans demande à Cardmarket ([R1](risques.md)).

**Arrêt de la publication.** Sur demande de Cardmarket, de GitHub, ou si les conditions l'interdisent clairement :

1. garder une copie locale de `card_values.parquet` ;
2. retirer l'étape « Publier les valeurs par carte » de `quality.yml` ;
3. supprimer la Release `values` de `cartograph-data`.

Les copies déjà téléchargées par des tiers ne peuvent pas être retirées.

## Protection des données personnelles (RGPD)

| Point | Statut | Preuve ou écart |
| --- | --- | --- |
| Collection et inventaire personnels | Sans objet | Activité strictement personnelle (règlement 2016/679, article 2, paragraphe 2, point c) |
| Données des testeurs | Sans objet | La collection reste sur l'appareil ; rien n'est envoyé au projet. À revoir si une remontée de données est ajoutée |
| Aucune donnée personnelle publiée | Conforme | Ni inventaire ni photo dans Git ; `data/` et `.env` ignorés |

## Licences

| Point | Statut | Preuve ou écart |
| --- | --- | --- |
| Licence du code | Conforme | MIT sur `cartograph` et `cartograph-data` |
| Licences des dépendances principales | Conforme | MIT, Apache 2.0, BSD ; `orjson` sous MPL 2.0 avec Apache 2.0 ou MIT, utilisé sans modification |
| Licence des données produites | Partiel | Aucune licence déclarée sur `card_values.parquet` ni `status.json` |
| Marques et visuels Pokémon | Conforme | Avertissement dans le README ; images jamais publiées |
| Licences des modèles d'IA | Sans objet | Aucun modèle publié ; à traiter avec EMB-02 |

## Sécurité de l'automatisation

Vérifiée le 26 décembre 2026 sur les workflows et les réglages des trois dépôts.

| Point | Statut | Preuve ou écart |
| --- | --- | --- |
| Actions épinglées par SHA | Conforme | Toutes les actions des cinq fichiers de workflow |
| Permissions minimales | Conforme | `permissions: {}` par défaut, droits déclarés par job ; jeton par défaut en lecture |
| Identifiants non conservés après le checkout | Conforme | `persist-credentials: false` |
| Secrets hors du dépôt | Conforme | Secrets GitHub ; seul `.env.example` est versionné |
| Détection des secrets à l'envoi | Partiel | Active sur les deux dépôts publics, absente du dépôt privé |
| Protection des branches | Partiel | Règles sur `cartograph` (contournables par le rôle administrateur) et `cartograph-data` ; indisponibles sur le dépôt privé avec l'offre gratuite |
| Alertes sur les dépendances | Partiel | Dependabot actif sur les trois dépôts ; actions épinglées non couvertes ; `orjson` sans correctif |
| Secrets inutilisés supprimés | Non conforme | `B2_ENDPOINT` de `cartograph-prices` ne sert à aucun workflow |
| Analyse statique du code (CodeQL) | Non conforme | Prévue par CI-03 ; `zizmor` contrôle les workflows de `cartograph` |
| Double authentification du compte | À vérifier | Non lisible par l'API avec les droits utilisés |

## Correspondance ISO/IEC 27018

[ISO/IEC 27018:2025](https://www.iso.org/standard/27018), 3e édition (août 2025), donne des lignes directrices pour protéger les données personnelles dans un nuage public **par celui qui les traite pour le compte d'autrui**. Cartograph n'est pas dans ce rôle : il n'héberge aucune donnée personnelle de tiers. La correspondance ci-dessous reprend les mesures de sécurité de la norme qui ont un sens pour le projet.

**Limite.** La norme est payante et n'a pas été achetée. Les numéros et les thèmes viennent du sommaire de son [aperçu public](https://assets.vde-verlag.de/iec-normen/preview-pdf/info_isoiec27018%7Bed3.0%7Den.pdf) (VDE, consulté le 26 décembre 2026) ; le texte des mesures n'a pas été lu, l'évaluation porte sur leur intitulé. Les mesures propres à l'annexe A, réservées aux sous-traitants de données personnelles, ne sont pas évaluées.

| Mesure | Thème | Statut | Dans le projet |
| --- | --- | --- | --- |
| 5.9, 5.12 | Inventaire et classification | Conforme | [pgd.md](pgd.md) |
| 5.15, 5.18, 8.2 | Contrôle et droits d'accès | Conforme | Dépôt privé ; un jeton par usage, limité à un dépôt ou au bucket |
| 5.17 | Informations d'authentification | Partiel | Secrets GitHub et dates d'expiration ; double authentification à vérifier |
| 5.23 | Services en nuage | Partiel | Services tiers listés ; pas de plan de sortie (GOV-02) |
| 5.24 à 5.27 | Gestion des incidents | Non conforme | Alertes en place, aucune procédure écrite |
| 5.30 | Continuité | Non conforme | Reconstruction de la base possible ; plan de reprise à écrire (GOV-02) |
| 5.31, 5.32 | Obligations légales, propriété intellectuelle | Partiel | Sections ci-dessus |
| 5.34 | Vie privée et données personnelles | Sans objet | Aucune donnée personnelle de tiers |
| 5.37 | Procédures d'exploitation | Conforme | [`CONTRIBUTING.md`](../../CONTRIBUTING.md) |
| 6 | Personnel | Sans objet | Une seule personne, aucun employé |
| 7 | Sécurité physique | Sans objet pour le nuage | Assurée par les hébergeurs ; poste de développement non évalué |
| 8.4 | Accès au code source | Partiel | Code public en lecture, écriture protégée sur deux dépôts sur trois |
| 8.8 | Vulnérabilités techniques | Partiel | Dependabot ; pas de CodeQL |
| 8.10 | Suppression des informations | Partiel | Durées fixées dans le PGD, suppression des prix à la main |
| 8.13 | Sauvegarde | Partiel | Copie B2 des Parquet ; valeurs, inventaire et journal non copiés |
| 8.15, 8.16 | Journaux et surveillance | Partiel | Journaux Actions 90 jours, alertes d'échec ; avertissements dbt non signalés |
| 8.31, 8.33 | Séparation des environnements, données de test | Conforme | Échantillon et fixtures à prix fictifs |

## Écarts à traiter

| Écart | Suite |
| --- | --- |
| Pas de procédure d'incident ni de reprise | GOV-02 |
| Secret `B2_ENDPOINT` inutilisé | Suppression à la main |
| Double authentification non vérifiée | Vérification dans les réglages du compte |
| Données produites sans licence | Lot à créer |
| Pas de CodeQL ; `orjson` sans correctif | CI-03 ; à chaque porte |
| Conditions de Cardmarket et de TCGplayer | Relecture à chaque porte |

## Révisions

Ce document est revu à chaque porte, avec la veille et la matrice des risques.

| Date | Changement |
| --- | --- |
| 26 décembre 2026 | Première version |
