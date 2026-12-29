# ShieldMe

Application web en français pour protéger sa propre identité numérique contre le doxxing. Pensée pour l'iPhone, sans serveur, sans compte et sans traceur.

## Ce qu'elle fait

- **Accueil** : score sur 100 calculé à partir de tes réponses, risques, priorités, historique.
- **Identité** : vérification guidée de tes informations publiques, analyse de profils, de textes et des métadonnées de photos.
- **Fuites** : accès à Have I Been Pwned, Mozilla Monitor et aux alertes d'Apple, suivi des résultats, rappel de calendrier.
- **Réseaux** : guides TikTok, Snapchat, Instagram et Discord avec cases à cocher.
- **Coffre** : captures et notes chiffrées (AES-GCM 256, PBKDF2-SHA-256 à 600 000 itérations), export ZIP et sauvegarde chiffrée.
- **SOS** : procédure d'urgence, numéros français, liens de signalement, modèles de messages.

## L'installer sur l'iPhone (gratuit)

L'app est un ensemble de fichiers statiques. Il lui faut une adresse `https`, par exemple avec GitHub Pages :

1. Sur GitHub, ouvre **Settings › Pages** du dépôt qui contient ces fichiers.
2. Sous **Build and deployment**, choisis **Deploy from a branch**, la branche voulue et le dossier `/ (root)`.
3. Ouvre l'adresse affichée dans Safari, puis **Partager › Sur l'écran d'accueil**.
4. Crée ton coffre depuis l'icône installée : l'onglet Safari et l'app installée n'ont pas le même stockage.

Un dépôt GitHub ne publie qu'un seul site Pages à la fois : changer de branche remplace le site en ligne. Un dépôt réservé à ShieldMe évite ce problème, et sépare mieux les projets : tous les sites d'un même compte `*.github.io` partagent le même espace de stockage du navigateur. Le coffre est chiffré, mais les réponses au bilan ne le sont pas.

Le code publié est visible de tous. Tes données ne s'y trouvent jamais : elles restent sur ton téléphone.

## Limites

- Aucune surveillance en temps réel ni en arrière-plan : iOS ne le permet pas à une app web.
- L'analyse de texte repose sur des règles fixes. Elle peut oublier une information ou en signaler une à tort.
- Vérifier une adresse e-mail dans l'app demanderait l'API payante de Have I Been Pwned et un serveur pour protéger la clé.
- Les notifications demanderaient un serveur d'envoi.
- Une phrase secrète perdue ne peut pas être retrouvée.

## Développement

Aucune dépendance à l'exécution, aucune étape de compilation.

```sh
npm test                      # détection, score, ZIP
node tests/e2e.cjs            # parcours complet, demande Playwright et Chromium
node tools/build-artifact.mjs # version Artifact dans dist/
```

Après une modification, change `VERSION` dans `sw.js` pour que les téléphones reçoivent la mise à jour.
