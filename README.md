# Jeu

## Préparation du bot Discord (`site/`)

Site interactif pour choisir les fonctionnalités du futur bot Discord avant tout développement :
160 fonctionnalités proposées dans 16 catégories, choix conserver / réfléchir / refuser, priorités,
commentaires, idées personnelles, comparaison, recherche et filtres, récapitulatif (coûts, complexité,
ordre de développement) et exports PDF, Markdown et JSON.

Lancer en local :

```bash
cd site && python3 -m http.server 8000
# puis ouvrir http://localhost:8000
```

Les choix sont sauvegardés automatiquement dans le navigateur (et dans le stockage de l'artefact quand le site est ouvert depuis claude.ai).

Le catalogue des fonctionnalités se trouve dans `site/data-1.js` et `site/data-2.js`.
