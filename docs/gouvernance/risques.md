---
type: reference
statut: fait
redige_le: 2026-12-26
---

# Matrice des risques

*Rédigé le 26 décembre 2026. Cotations validées le 26 décembre 2026.*

Ce document cote les risques de Cartograph et dit ce qui est fait contre chacun. Les données concernées sont décrites dans le [plan de gouvernance des données](pgd.md). Les codes de lots (`GOV-02`, `SUR-02`…) sont expliqués dans [lots.md](lots.md).

## Échelle

Criticité = probabilité × impact. La probabilité porte sur la période qui va jusqu'à la soutenance (septembre 2027).

| Note | Probabilité | Impact |
| --- | --- | --- |
| 1 | Improbable | Gêne réparée en moins d'une journée, rien de perdu |
| 2 | Possible | Quelques jours de travail, ou une fonction secondaire dégradée |
| 3 | Probable | Des semaines de travail, des données perdues sans retour ou une fonction du cœur dégradée |
| 4 | Presque certain | Soutenance compromise ou projet à arrêter |

À partir de 8, une action est obligatoire. En dessous, le risque est surveillé ou accepté.

## Matrice

| Probabilité \ Impact | 1 | 2 | 3 | 4 |
| --- | --- | --- | --- | --- |
| **4** | | | | |
| **3** | | R13 | R4 | R3 |
| **2** | | R12 | R6, R7, R8, R14, R15 | R1, R2, R5 |
| **1** | | R10, R16 | | R9, R11 |

## Risques

| Id | Risque | Cause | Conséquence | P | I | C |
| --- | --- | --- | --- | --- | --- | --- |
| R3 | Temps insuffisant pour finir le cœur | Travail le weekend, une seule personne, fin d'alternance et recherche d'emploi en septembre 2027 | Lots P1 non livrés à la soutenance | 3 | 4 | 12 |
| R4 | Scan imprécis | Peu de photos de référence (58 cartes françaises, 13 japonaises), variantes visuellement proches | Démonstration peu convaincante | 3 | 3 | 9 |
| R1 | Opposition à la publication de valeurs dérivées des prix Cardmarket | Droit des bases de données et conditions de Cardmarket ; aucun accord demandé | Retrait des valeurs publiées, voire blocage d'un dépôt | 2 | 4 | 8 |
| R2 | TCGdex ferme, change son API ou retire les prix | Source unique du catalogue et des prix, service gratuit sans engagement | Collecte arrêtée ; aucun historique de remplacement | 2 | 4 | 8 |
| R5 | Perte du poste de développement | Panne, vol, fausse manipulation | Specs et plans (ignorés par Git), inventaire et photos perdus | 2 | 4 | 8 |
| R6 | Collecte interrompue sans être vue à temps | Panne de GitHub ou de cron-job.org, erreur du workflow | Jours de prix manquants, irrécupérables | 2 | 3 | 6 |
| R7 | Jeton expiré | Jetons GitHub à durée limitée, expirations d'octobre à décembre 2027 | Workflow arrêté, signalé seulement par son échec | 2 | 3 | 6 |
| R8 | Release `catalogue` pleine | Limite de 1 000 fichiers ; environ 2,5 par jour, 92 le 26 décembre 2026 : 800 vers octobre 2027, 1 000 vers décembre 2027 | Catalogue non publié | 2 | 3 | 6 |
| R14 | Forme d'application inadaptée au scan sur Android | Modèle embarqué (ONNX) et caméra pas encore essayés | Application à refaire ou scan réduit | 2 | 3 | 6 |
| R15 | Attentes de l'école différentes de l'hypothèse | Date de soutenance et technologies imposées non confirmées | Périmètre à revoir tard | 2 | 3 | 6 |
| R13 | Prix manquants ou faux | Carte absente d'un marché, réponse incomplète de la source | Valeurs et tendances biaisées | 3 | 2 | 6 |
| R9 | Compte GitHub perdu ou suspendu | Piratage, suspension, perte d'accès | Dépôts, Releases et automates indisponibles | 1 | 4 | 4 |
| R11 | Prix collecté ou jeton publié | Erreur dans l'export, un test ou un commit dans un dépôt public | Donnée ou accès exposé, historique Git à nettoyer | 1 | 4 | 4 |
| R12 | Dépendance vulnérable | Paquets Python et actions GitHub non surveillés | Fuite d'un jeton ou exécution de code dans un workflow | 2 | 2 | 4 |
| R10 | Perte de la copie Backblaze B2 | Compte fermé, offre gratuite modifiée | Plus de copie hors GitHub des prix | 1 | 2 | 2 |
| R16 | Service d'IA indisponible ou modifié (Hugging Face, Kaggle) | Conditions ou quotas changés | Index ou fine-tuning retardé | 1 | 2 | 2 |

## Plan de traitement

Stratégies : **réduire** la probabilité ou l'impact, **accepter**, **transférer** à un tiers, **éviter** en renonçant à l'activité.

| Id | Stratégie | En place | À faire | Lot, échéance | Signe de déclenchement |
| --- | --- | --- | --- | --- | --- |
| R3 | Réduire | Priorités P1 à P3, portes de contrôle, rythme mesuré par `inv suivi` ([calendrier](calendrier.md)) | Recompter les lots P1 ouverts ; couper P3 puis P2 | Porte 1, 31 janvier 2027 | Deux mois de suite au rythme bas |
| R4 | Réduire | Évaluation chiffrée prévue sur des jeux figés | Ajouter des photos ; limiter le scan à la porte 2 ; présenter les limites | SCN-02, SCN-03, 31 mars 2027 | top-5 insuffisant sur le jeu de réglage |
| R1 | Accepter et réduire | Paliers, liste blanche de colonnes, aucun prix TCGplayer ni dérivé (R-PRX-20, R-PRX-21) | Retirer les valeurs sur demande : supprimer la Release `values` après copie et retirer sa publication de `Qualité` ; relire les conditions | Porte 1, puis à chaque porte | Message de Cardmarket, signalement à GitHub, conditions modifiées |
| R2 | Réduire | JSON brut et Parquet conservés, pause entre requêtes, nouvelles tentatives | Continuer sur l'historique acquis, figé à la date de la panne | GOV-02 | `Collecte` en échec plusieurs jours de suite |
| R5 | Réduire | Code et documents de gouvernance sur GitHub | Copier hors du poste les specs, les plans, l'inventaire et les photos | GOV-02 ; première copie avant la porte 1 | — |
| R6 | Réduire | E-mail d'échec de GitHub, alertes healthchecks.io, déclenchement manuel ; [constat au jour 60](surveillance.md) le 26 décembre 2026 | Traiter toute alerte le jour même | — | Alerte healthchecks.io |
| R7 | Réduire | Liste et dates dans [`CONTRIBUTING.md`](../../CONTRIBUTING.md), rappel dans l'agenda | Renouveler les jetons et la clé B2 avant octobre 2027 | 1er octobre 2027 | Rappel du 1er septembre 2027 |
| R8 | Réduire | Purge automatique des anciens `cards-*` (R-COL-26) | Passer à une Release par mois | Avant octobre 2027 | 800 fichiers, qu'aucun contrôle ne surveille |
| R14 | Réduire | Benchmark prévu avant l'application | Trancher la forme d'application sur un Android réel | APP-T1, avril 2027 | Temps de scan ou top-1 insuffisant sur mobile |
| R15 | Réduire | Correspondance des lots avec la grille | Confirmer la date et les contraintes avec l'école | Porte 1 | Nouveau document de l'école |
| R13 | Réduire | Complétude et couverture d'au moins 98 % testées, indicateur `is_low_confidence` | Rendre visibles les avertissements dbt | Lot à créer | `Qualité` en échec |
| R9 | Réduire | Copie B2 mensuelle des Parquet, clones locaux | Vérifier la double authentification du compte ; écrire et tester la restauration | GOV-02 | Accès refusé |
| R11 | Réduire | Dépôt de prix privé, tests sans prix (R-COL-24, R-PRX-20), protection des secrets à l'envoi sur les deux dépôts publics (vérifiée le 26 décembre 2026) | Garder ces contrôles à chaque nouvel export | À chaque lot qui publie | Alerte de GitHub |
| R12 | Réduire | Actions épinglées, permissions minimales, `uv.lock`, alertes Dependabot | Mettre `orjson` à jour dès qu'un correctif sort ; activer CodeQL | CI-03, à chaque porte | Alerte Dependabot |
| R10 | Accepter | GitHub et le poste gardent les mêmes Parquet | Vérifier que `Copie B2` se lance seul | 5 janvier 2027 | `Copie B2` en échec |
| R16 | Accepter | Embeddings calculés sur CPU | Garder une copie locale de l'index | EMB-02 | Quota refusé |

## Risques acceptés

| Id | Décision | Date |
| --- | --- | --- |
| R1 | Les valeurs estimées et les variations par carte sont publiées, par paliers, sans demander d'accord à Cardmarket. | 9 décembre 2026 |

## Hors matrice

Le mode webcam et Docker sont des bonus (P3 et P2), supprimés en premier si le temps manque : leur échec ne menace pas le projet.

## Révisions

Ce document est revu à chaque porte, avec la veille, et après tout incident.

| Date | Changement |
| --- | --- |
| 26 décembre 2026 | Première version |
| 26 décembre 2026 | SUR-02 : constat au jour 60 fait, jetons inventoriés et rappel créé (R6, R7) ; cotations inchangées |
