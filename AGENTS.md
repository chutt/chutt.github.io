# Consignes pour ce dépôt

Site Jekyll de l'association (chutt.org), publié depuis la branche `master`.

## Construire en local

```bash
LANG=en_US.UTF-8 LC_ALL=en_US.UTF-8 bundle exec jekyll build
```

Sans locale UTF-8, la construction échoue avec `Encoding::CompatibilityError`.

## Structure

- Les pages de rubrique (`tag/*.md`) utilisent `_layouts/tagpage.html`, qui choisit
  le contenu à inclure selon l'URL.
- La feuille de style du site est `_includes/css/main.css`. Réutiliser les boutons
  existants (`btn btn-outline`, `btn btn-success`).
- Le contenu du site est en français.

## Capteur d'air

- `_includes/capteur-air.html` affiche les données ; `scripts/fetch_capteur.py` les
  prépare ; `.github/workflows/capteur-air.yml` les publie sur la branche
  `donnees-capteur`, réécrite à chaque passage.
- L'API AirCarto refuse les appels depuis le navigateur sur chutt.org (CORS) :
  les données passent donc par l'action GitHub.
- Aperçu local : générer un JSON avec le script, puis remplacer
  `capteur_data_url` par un second fichier de configuration (`--config`).
- Les seuils affichés (OMS, directive (UE) 2024/2881) sont écrits dans la page.
