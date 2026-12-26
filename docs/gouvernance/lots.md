---
type: reference
statut: en cours
redige_le: 2026-12-26
---

# Lots du projet

*Rédigé le 26 décembre 2026.*

Le projet avance par lots. Ce document explique les codes cités dans les autres documents de gouvernance (`GOV-02`, `SUR-02`…). La feuille de route détaillée et les plans restent sur le poste de développement.

**Priorité** : P1, cœur obligatoire ; P2, ensuite ; P3, supprimable en premier.

## Fondations et intégration continue

| Lot | Contenu | Priorité | Statut |
| --- | --- | --- | --- |
| FND-00 | Préparer le poste de travail | P1 | Fait |
| FND-01 | Poser le socle Python : configuration, journaux, typage vérifié à l'exécution | P1 | Fait |
| FND-02 | Créer le projet dbt sur DuckDB | P1 | Fait |
| CI-00 | Contrôler le code avant chaque commit, en local | P1 | Fait |
| CI-01 | Contrôler le code Python dans chaque pull request | P1 | Fait |
| CI-02 | Fixer un standard SQL vérifié automatiquement | P1 | Fait |
| CI-03 | Sécuriser les dépôts : Dependabot, secrets, analyse du code | P2 | À faire |
| CI-04 | Signaler une version non montée et nettoyer les branches | P1 | Fait |
| CI-05 | Accélérer la préparation des pull requests et des versions | P1 | Fait |
| REL-00 | Numéroter les versions et tenir le journal des changements | P1 | Fait |

## Collecte, stockage et surveillance

| Lot | Contenu | Priorité | Statut |
| --- | --- | --- | --- |
| COL-01 | Lire le catalogue et les prix dans TCGdex | P1 | Fait |
| COL-02 | Enregistrer un instantané Parquet par jour | P1 | Fait |
| COL-03 | Collecter les réponses de pokemontcg.io | — | Abandonné |
| COL-04 | Détecter les nouvelles cartes et les nouveaux sets | P1 | Fait |
| COL-05 | Mettre à jour le catalogue chaque jour, sans tout relire | P1 | Fait |
| ORC-01 | Lancer la collecte dans un dépôt de données, sur les machines de GitHub | P1 | Fait |
| ORC-02 | Déclencher la collecte depuis un service externe | P1 | Fait |
| ORC-03 | Exécuter dbt avec Dagster, sans serveur | P1 | Fait |
| STO-01 | Ranger les fichiers dans des Releases mensuelles, avec un manifeste | P1 | Fait |
| STO-02 | Reconstruire la base depuis les Releases | P1 | Fait |
| STO-03 | Archiver les réponses brutes à part | — | Abandonné |
| SUR-01 | Alerter en cas d'échec et résumer chaque collecte | P1 | Fait |
| SUR-02 | Constater au jour 60 que la collecte tourne toujours ; contrôler les jetons | P1 | À faire |
| INF-01 | Publier le statut et copier les données hors de GitHub | P1 | Fait |
| INF-02 | Publier les données dérivées que lira l'application, sans prix collecté | P1 | Fait |

## Transformations et qualité

| Lot | Contenu | Priorité | Statut |
| --- | --- | --- | --- |
| DBT-01 | Lire les fichiers du catalogue dans dbt | P1 | Fait |
| DBT-02 | Lire les fichiers de prix dans dbt | P1 | Fait |
| DBT-03 | Harmoniser les raretés | P1 | Fait |
| DBT-04 | Construire les tables finales du catalogue et des prix | P1 | Fait |
| DBT-05 | Suivre une collection personnelle et sa valeur estimée | P1 | Fait |
| DBT-06 | Calculer les valeurs de référence et les tendances | P1 | Fait |
| QUA-01 | Tester la qualité des données | P1 | Fait |
| QUA-02 | Contrôler les données après chaque collecte | P1 | Fait |

## Scan, modèle et application

| Lot | Contenu | Priorité | Statut |
| --- | --- | --- | --- |
| EMB-01 | Télécharger les images des cartes, sans les publier | P1 | À faire |
| EMB-02 | Choisir le modèle d'empreintes visuelles et construire l'index | P1 | À faire |
| EMB-03 | Ajouter les nouvelles cartes à l'index automatiquement | P2 | À faire |
| EMB-04 | Comparer un second modèle | P3 | À faire |
| EMB-05 | Réduire la taille des empreintes et visualiser leur répartition | P2 | À faire |
| SCN-01 | Reconnaître une carte sur une photo | P1 | À faire |
| SCN-02 | Préparer les photos de référence et les figer | P1 | À faire |
| SCN-03 | Mesurer la précision du scan | P1 | À faire |
| SCN-D1 | Décider s'il faut affiner le modèle | P1 | À faire |
| FT-01 | Affiner le modèle, si la décision est oui | P3 | À faire |
| OCR-01 | Lire le numéro imprimé sur la carte | P2 | À faire |
| OCR-02 | Mesurer cette lecture | P2 | À faire |
| HYB-01 | Combiner reconnaissance visuelle et lecture du numéro | P3 | À faire |
| JPN-01 | Étendre le scan aux cartes japonaises | P3 | À faire |
| WEB-01 | Scanner en continu par la caméra | P3 | À faire |
| MLA-01 | Préparer les variables du modèle de prix (modèle A) | P1 | À faire |
| NLP-01 | Exploiter le texte des cartes | P1 | À faire |
| MLA-02 | Entraîner et comparer le modèle de prix | P1 | À faire |
| MLA-03 | Publier les prédictions | P1 | À faire |
| MLA-04 | Optimiser et compresser les modèles | P2 | À faire |
| MLF-01 | Tracer les essais avec MLflow | P2 | À faire |
| MLB-01 | Prévoir l'évolution d'un prix (modèle B) | P3 | À faire |
| ANO-01 | Repérer les prix anormaux | P2 | À faire |
| APP-T1 | Comparer les formes d'application possibles | P1 | À faire |
| APP-01 | Construire l'application : fiche carte et marché | P1 | À faire |
| APP-02 | Gérer sa collection dans l'application | P1 | À faire |
| APP-03 | Scanner une carte dans l'application | P1 | À faire |
| APP-04 | Montrer l'état du pipeline dans l'application | P1 | À faire |
| APP-05 | Afficher le prix prédit dans la fiche carte | P1 | À faire |
| APP-06 | Faire tourner le modèle de scan sur l'appareil | P1 | À faire |
| PRO-01 | Ouvrir la carte sur Cardmarket | P2 | À faire |
| PRO-02 | Ajouter un mode professionnel avec export de fichier | P2 | À faire |
| PRO-03 | Comparer le prix prédit et le prix saisi | P3 | À faire |
| PTC-01 | Rapprocher les identifiants de deux sources | — | Abandonné |
| PTC-02 | Recouper les prix de deux sources | — | Abandonné |
| PAG-01 | Présenter le projet sur une page web | P3 | À faire |
| DCK-01 | Lancer le projet avec Docker | P2 | À faire |
| DCK-02 | Construire l'image Docker en intégration continue | P2 | À faire |
| DBT-T1 | Essayer le moteur dbt Fusion | P2 | À faire |

## Documentation, gouvernance et essais de départ

| Lot | Contenu | Priorité | Statut |
| --- | --- | --- | --- |
| DOC-01 | README et licence | P1 | Fait |
| DOC-02 | Décrire l'architecture et les décisions | P1 | À faire |
| DOC-03 | Rédiger le rapport des résultats | P1 | À faire |
| DOC-04 | Préparer la démonstration et son plan de secours | P1 | À faire |
| GOV-01 | Plan de gouvernance des données ([pgd.md](pgd.md)) | P1 | Fait |
| GOV-02 | Plan de reprise d'activité | P1 | À faire |
| GOV-03 | Risques et conformité ([risques.md](risques.md), [conformite.md](conformite.md)) | P1 | Fait |
| GOV-04 | Calendrier, suivi mensuel et bilan Green IT ([calendrier.md](calendrier.md), [green-it.md](green-it.md)) | P1 | Fait |
| GOV-05 | Dossier de veille ([veille.md](veille.md)) | P1 | Fait |
| GOV-06 | Règles métier ([regles-metier.md](regles-metier.md)) | P1 | Fait |
| GOV-07 | Relier chaque règle à ses tests | P1 | Fait |
| COL-T1, T2, T3, T4, T8 | Essais de départ sur la source : prix par langue, couverture française, durée de la collecte, historique existant, droit de republier | P1 | Fait |
| SUR-T5 | Sept jours de collecte sans trou | P1 | Fait |
| EMB-T9 | Calcul des empreintes sur un processeur sans carte graphique | P1 | Fait |
| SCN-T7 | Comptage des cartes physiques disponibles | P1 | Fait |
| P0-DEC | Décision de poursuivre après les essais (porte 0) | P1 | Fait |

## Révisions

Un lot terminé, ajouté ou abandonné met ce document à jour dans la même pull request.

| Date | Changement |
| --- | --- |
| 26 décembre 2026 | Première version |
