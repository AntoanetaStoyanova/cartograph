---
type: reference
statut: fait
redige_le: 2026-12-26
---

# Surveillance de la collecte

*Rédigé le 26 décembre 2026.*

Ce document constate que la collecte quotidienne tourne toujours. Les codes de lots sont expliqués dans [lots.md](lots.md), les risques dans [risques.md](risques.md) (R6, R7).

## Constat du jour 60

La première collecte date du 28 octobre 2026 : le 26 décembre est son 60e jour.

**La collecte tourne toujours. Aucun jour de prix ne manque.**

| Point | Relevé le 26 décembre 2026 |
| --- | --- |
| Jours avec un fichier de prix | 60 sur 60, du 28 octobre au 26 décembre |
| Déclenchement | cron-job.org chaque jour à 03:17 UTC depuis le 1er novembre : une exécution pour chacun des 56 jours |
| Exécutions de `Collecte` | 74 : 68 réussies, 5 en échec, 1 annulée |
| Manifestes | 50, du 7 novembre au 26 décembre ; prix au statut `ok` dans 49 |
| `Qualité` (depuis le 7 décembre, runs manuels compris) | 28 runs : 22 réussis, 6 en échec entre le 7 et le 11 décembre ; réussi le 26 décembre |

La tâche cron-job.org (réponse `204` les 25 et 26 décembre) et le contrôle healthchecks.io (au vert) ont été vérifiés dans leurs interfaces le 26 décembre.

La suspension des workflows planifiés après 60 jours sans activité, à l'origine de ce contrôle, ne concerne pas la collecte : elle n'a plus de `schedule` depuis le 1er novembre (ORC-02).

### Exécutions de `Collecte` en échec ou annulées

Chacun de ces jours a ses prix, par une autre exécution du même jour.

| Date | Exécution | Cause |
| --- | --- | --- |
| 30 octobre | `41044860655` | Échec volontaire, essai des alertes (SUR-01) |
| 31 octobre | `41195887664` | Échec volontaire, essai des alertes |
| 7 novembre | `42387603283` | Variable `TCGDEX_USER_AGENT` absente au calcul du manifeste ; corrigé le jour même |
| 7 novembre | `42407696764` | Échec volontaire, essai du manifeste (STO-01). Il a remplacé le manifeste du jour : c'est celui sans statut `ok` |
| 9 novembre | `42555536124` | Collecte coupée par le délai maximal (erreurs HTTP 503 de TCGdex) ; délai relevé, collecte relancée le soir |
| 17 novembre | `44063453596` | Annulée volontairement |

Deux échecs sur six sont subis : ceux du 7 novembre (variable absente) et du 9 novembre.

### Refaire le relevé

```bash
gh run list -R AntoanetaStoyanova/cartograph-data --workflow collect.yml --limit 200
gh release view data-2026-12 -R AntoanetaStoyanova/cartograph-prices --json assets --jq '.assets[].name'
gh run list -R AntoanetaStoyanova/cartograph-prices --workflow quality.yml --limit 100
```

Les manifestes sont dans `manifest/` de `cartograph-data`. La deuxième commande demande l'accès au dépôt privé ; elle ne montre que des noms de fichiers.

## Incident du 27 décembre 2026

L'exécution `52049513906` a échoué à l'étape « Publier le catalogue » (`HTTP 422: Release.tag_name already exists`).

- **Cause probable :** une coupure vers l'API GitHub (`i/o timeout` relevé 30 secondes avant). L'échec de `gh release view catalogue` a été lu comme « Release absente », d'où une tentative de création.
- **Effet :** prix et brut envoyés ; `cards-*`, `card-changes-*` et `sets-*` du jour non publiés, alors que le manifeste les liste. Exécution relancée le jour même (`52087410744`).
- **Correction** (`collect.yml` de `cartograph-data`) : 5 tentatives pour le téléchargement du catalogue, les publications et l'envoi des prix. Au téléchargement, une coupure n'est plus confondue avec une Release absente, ce qui faisait continuer sans ancien catalogue.
- **Vérification :** scripts des étapes exécutés avec un faux `gh` (coupures courtes et longues, Release absente). Pas encore éprouvée sur une vraie coupure.

## Jetons

La liste, les droits et les dates d'expiration sont dans [`CONTRIBUTING.md`](../../CONTRIBUTING.md), « Jetons et secrets ». Le premier jeton expire le 28 octobre 2027, le dernier le 9 décembre 2027.

Tous sont à renouveler avant octobre 2027, clé B2 comprise. Rappel : agenda personnel, le 1er septembre 2027.
