---
type: reference
statut: en cours
redige_le: 2026-11-15
---

# Bilan Green IT

*Rédigé le 15 novembre 2026, chiffres d'octobre et de novembre 2026 (novembre arrêté au 15). Mis à jour avec les rapports de [suivi](suivi/).*

Cartograph tourne sans serveur ni GPU : une collecte par jour sur un runner GitHub, le reste sur un poste personnel. Ce bilan chiffre l'énergie du calcul distant et liste les choix qui la limitent.

## Choix sobres

| Choix | Effet mesuré | Source |
| --- | --- | --- |
| Une seule collecte par jour, lancée par cron-job.org | un job quotidien, sans relance automatique | ORC-02 |
| Une requête de prix par produit Cardmarket, pas par carte et par langue | 29 314 requêtes au lieu d'environ 58 000 | COL-01 |
| Le lundi, prix lus dans les fiches du catalogue au lieu d'une seconde passe | 2 h 04 au lieu de 3 h 54 de runner, soit environ 1 h 50 de moins par semaine | optimisation de la collecte, 9 novembre 2026 |
| Pause de 0,1 s entre deux requêtes, nouvelles tentatives espacées | charge limitée sur l'API gratuite de TCGdex | COL-01 |
| Parquet compressé en zstd, aucune donnée quotidienne commitée | environ 905 Mo de Parquet par an ; dépôt `cartograph-data` à 37 Kio | test T3, manifeste du 15 novembre 2026 |
| Images des cartes jamais stockées ni publiées | téléchargées le temps du calcul, puis supprimées avec la machine | spec maîtresse, licences |
| Modèles d'embedding pré-entraînés, utilisés sur CPU, sans entraînement | index complet estimé à 8 minutes (open_clip) ou 15 minutes (DINOv2) sur un runner | test T9 |
| Fine-tuning seulement s'il est décidé fin mars 2027, d'après le jeu de réglage | aucun calcul GPU à ce jour | SCN-D1 |

## Chiffres

Énergie estimée des minutes de runner de la collecte (`collect.yml` de `cartograph-data`), d'après les rapports de suivi :

| Mois | Exécutions | Minutes | Énergie | Émissions | Équivalent payant |
| --- | --- | --- | --- | --- | --- |
| Octobre 2026 | 9 | 650 | 0,20 kWh | 0,07 kg CO₂e | 7,80 $ |
| Novembre 2026 (au 15) | 20 | 1 879 | 0,57 kWh | 0,22 kg CO₂e | 22,55 $ |

Extrapolation sur un an, au rythme de novembre (prix seuls environ 76 minutes, lundi environ 124 minutes) : environ 580 minutes par semaine, soit environ 30 000 minutes, 9 kWh et 3,5 kg CO₂e par an. Le calcul de l'index d'embeddings ajoute moins de 15 minutes à chaque recalcul complet.

Contrôle qualité (`quality.yml` de `cartograph-prices`, dépôt privé, QUA-02), mesuré le 8 décembre 2026 sur six runs manuels, verts comme rouges : 2 min 11 s à 2 min 38 s, soit 3 minutes facturées par run. Lancé une fois par collecte : environ 90 minutes par mois, 4,5 % du quota gratuit de 2 000 minutes d'un compte personnel ; les relances à la main s'ajoutent, 3 minutes chacune. Sur un runner privé de 2 processeurs et 8 Go (9,1 W) : environ 0,014 kWh par mois, 0,16 kWh et 0,06 kg CO₂e par an. L'étape de statut (INF-01), mesurée le 10 décembre 2026 sur deux runs, dure environ 1 s, sans changer les 3 minutes facturées. Du 16 au 24 décembre 2026, les runs de `main` avant INF-02 duraient de 2 min 08 s à 3 min 18 s, soit 3 ou 4 minutes facturées. L'étape d'export (INF-02), mesurée le 24 décembre sur un run d'essai, dure 4 s ; le run entier, 3 min 24 s (4 minutes facturées).

Copie B2 (`backup.yml` de `cartograph-prices`, INF-01), mesurée le 10 décembre 2026 sur un run manuel : 1 min 59 s, soit 2 minutes facturées, une fois par mois : environ 24 minutes par an, 0,1 % du quota privé. Stockage : 122 Mo de Parquet en décembre 2026, dans les 10 Go gratuits de B2 ; la copie n'écrase rien, le bucket grossit comme les Releases (environ 905 Mo par an).

Pour comparer : 9 kWh correspondent à quelques jours de fonctionnement d'un réfrigérateur domestique ; c'est un ordre de grandeur, pas une mesure.

## Hypothèses

- Runner de dépôt public : 4 processeurs, 16 Go de mémoire.
- Runner de dépôt privé (`quality.yml`) : 2 processeurs, 8 Go de mémoire ; ses minutes entrent dans le quota de 2 000 minutes par mois.
- Puissance selon la méthode [Cloud Carbon Footprint](https://www.cloudcarbonfootprint.org/docs/methodology/) : moyenne Azure de 0,78 à 3,76 W par processeur, 50 % d'utilisation faute de mesure, 0,392 W par Go de mémoire, PUE de 1,185, soit 18,2 W.
- Facteur d'émission de la région East US (0,379 kg CO₂e par kWh) : la région réelle des runners n'est pas publiée.
- Minutes arrondies au-dessus par job, comme la facturation de GitHub ; équivalent payant au prix d'un runner Linux de 4 processeurs (0,012 $ la minute, [page de prix de GitHub](https://docs.github.com/en/billing/reference/actions-runner-pricing)). Rien n'est payé : les minutes sont gratuites pour un dépôt public.
- Valeurs dans `cartograph.config`, consultées le 15 novembre 2026.

## Limites

- Estimation, pas mesure : GitHub ne donne ni la consommation ni la région d'un runner.
- Hors périmètre : poste personnel, réseau, stockage des Releases, serveurs de TCGdex, fabrication du matériel.
- Novembre est un mois partiel ; le bilan se complète avec chaque rapport mensuel.
