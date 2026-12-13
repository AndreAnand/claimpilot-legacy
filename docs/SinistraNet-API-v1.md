# SinistraNet - Documentation API v1

> Document officiel remis par la DSI d'Atlas Assurances (fictif). Dernière mise à jour : mars 2021.
> **Note for the showcase:** this document is intentionally incomplete and partly outdated. Finding the gaps is the job of the Discover stage (`claimpilot-discovery/scripts/probe_api.py`).

## Authentification

En-tête `Authorization: Bearer <jeton>`. Le jeton est fourni par la DSI.

## GET /v1/sinistres/{num_sinistre}

Retourne un sinistre.

| Champ | Type | Description |
|---|---|---|
| num_sinistre | string | Identifiant du sinistre (SIN-xxxxxxxx) |
| num_police | string | Police associée |
| date_survenance | string | Date de survenance (AAAA-MM-JJ) |
| type_sinistre | string | COLLISION, BRIS_DE_GLACE, VOL, INCENDIE |
| montant_estime_eur | number | Montant estimé |
| statut | string | OUVERT, CLOS |
| code_expert | string | Code de l'expert mandaté |

## GET /v1/polices/{num_police}

| Champ | Type | Description |
|---|---|---|
| num_police | string | Identifiant de la police |
| titulaire | string | Nom du titulaire |
| formule | string | TIERS ou TOUS_RISQUES |
| franchise_eur | number | Franchise |

## Codes d'erreur

| Code HTTP | Signification |
|---|---|
| 401 | Jeton invalide |
| 404 | Ressource introuvable |
