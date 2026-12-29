// Contenu de ShieldMe : questions, réglages, démarches, contacts et modèles.
// Aucun lien n'est ouvert automatiquement : tout passe par un appui de l'utilisateur.

export const VERSION = '1.0.0';

export const CATS = {
  comptes: 'Comptes et mots de passe',
  public: 'Informations publiques',
  lieu: 'Localisation',
  habitudes: 'Habitudes',
};

// good : réponse protectrice. w : poids dans le score (6 = critique, 2 = mineur).
export const QUESTIONS = [
  { id: 'unique', cat: 'comptes', good: 'oui', w: 6, q: 'As-tu un mot de passe différent pour chaque compte important ?',
    risk: 'Mots de passe réutilisés', why: 'Si un seul site fuit, tous les comptes qui partagent ce mot de passe deviennent accessibles.',
    fix: 'Commence par ta boîte mail, puis TikTok et tes autres réseaux. L’app Mots de passe de l’iPhone peut créer et retenir un mot de passe unique par compte.', go: 'fuites' },
  { id: 'mfa', cat: 'comptes', good: 'oui', w: 6, q: 'La double authentification est-elle active sur ta boîte mail principale ?',
    risk: 'Boîte mail sans double authentification', why: 'Ta boîte mail permet de réinitialiser presque tous tes autres comptes.',
    fix: 'Active la validation en deux étapes dans les réglages de sécurité de ta messagerie, de préférence avec une application d’authentification.' },
  { id: 'recup', cat: 'comptes', good: 'oui', w: 3, q: 'Ton e-mail et ton numéro de récupération sont-ils à jour sur tes comptes ?',
    risk: 'Moyens de récupération périmés', why: 'Un ancien numéro ou un vieil e-mail peut t’empêcher de reprendre un compte volé.',
    fix: 'Vérifie les moyens de récupération de ta boîte mail et de chaque réseau social.' },
  { id: 'vol', cat: 'comptes', good: 'oui', w: 3, q: 'La « Protection en cas de vol de l’appareil » est-elle activée sur ton iPhone ?',
    risk: 'Protection en cas de vol inactive', why: 'Sans elle, quelqu’un qui connaît ton code peut changer des réglages sensibles après avoir pris ton téléphone.',
    fix: 'Réglages › Face ID et code › Protection en cas de vol de l’appareil.' },
  { id: 'sim', cat: 'comptes', good: 'oui', w: 2, q: 'As-tu un code PIN sur ta carte SIM ou eSIM ?',
    risk: 'SIM sans code PIN', why: 'Une SIM volée peut servir à recevoir tes codes de connexion par SMS.',
    fix: 'Réglages › Données cellulaires › PIN SIM. Demande d’abord le code actuel à ton opérateur : trois erreurs bloquent la SIM.' },

  { id: 'nom', cat: 'public', good: 'non', w: 5, q: 'Ton nom complet est-il visible sur un profil public ?',
    risk: 'Nom complet visible', why: 'Le nom complet sert de point de départ pour retrouver une adresse, une école ou des proches.',
    fix: 'Remplace-le par un prénom seul ou un pseudo sans lien avec ton identité.', go: 'profils' },
  { id: 'pseudo', cat: 'public', good: 'non', w: 5, q: 'Utilises-tu le même pseudo sur plusieurs plateformes ?',
    risk: 'Même pseudo partout', why: 'Une seule recherche suffit alors à relier tous tes comptes entre eux.',
    fix: 'Garde un pseudo différent par usage : public, jeux, amis proches.', go: 'profils' },
  { id: 'tel', cat: 'public', good: 'non', w: 5, q: 'Ton numéro de téléphone est-il visible quelque part en ligne ?',
    risk: 'Numéro de téléphone exposé', why: 'Il permet le harcèlement direct et facilite l’usurpation de ta ligne.',
    fix: 'Retire-le de tes profils et annonces, puis désactive la recherche par numéro sur chaque réseau.', go: 'recherche' },
  { id: 'ecole', cat: 'public', good: 'non', w: 5, q: 'Peut-on deviner ton école ou ton lieu de travail en regardant tes profils ?',
    risk: 'École ou travail identifiable', why: 'C’est un lieu où tu te trouves à heures fixes.',
    fix: 'Retire le nom, les uniformes, les logos et les géotags. Vérifie aussi les anciennes publications.', go: 'profils' },
  { id: 'naissance', cat: 'public', good: 'non', w: 3, q: 'Ta date de naissance complète ou ton âge sont-ils visibles ?',
    risk: 'Date de naissance ou âge visible', why: 'La date de naissance sert souvent à vérifier une identité.',
    fix: 'Masque-la dans tes profils et évite l’année de naissance dans tes pseudos.', go: 'profils' },
  { id: 'liens', cat: 'public', good: 'non', w: 3, q: 'Tes comptes sont-ils reliés entre eux (liens en bio, connexions affichées) ?',
    risk: 'Comptes reliés entre eux', why: 'Un compte anonyme cesse de l’être dès qu’il pointe vers un compte à ton nom.',
    fix: 'Retire les liens croisés et masque les connexions, surtout sur Discord.', go: 'discord' },
  { id: 'moteur', cat: 'public', good: 'non', w: 4, q: 'Une recherche de ton nom sur Google montre-t-elle des informations personnelles ?',
    risk: 'Informations visibles dans les moteurs de recherche', why: 'C’est le premier endroit où regarde une personne malveillante.',
    fix: 'Demande la suppression au site d’origine, puis le déréférencement au moteur de recherche.', go: 'messages' },

  { id: 'direct', cat: 'lieu', good: 'non', w: 5, q: 'T’arrive-t-il de publier un lieu pendant que tu y es encore ?',
    risk: 'Publications en direct d’un lieu', why: 'Cela indique où te trouver, maintenant.',
    fix: 'Publie après être parti, et sans géotag.' },
  { id: 'domicile', cat: 'lieu', good: 'non', w: 5, q: 'Peut-on reconnaître ton domicile ou ton quartier dans tes photos et vidéos ?',
    risk: 'Domicile reconnaissable', why: 'Une façade, une vue de fenêtre ou un nom de rue suffit souvent à localiser une adresse.',
    fix: 'Passe ces publications en privé ou supprime-les. Filme devant un mur neutre.', go: 'tiktok' },
  { id: 'partage', cat: 'lieu', good: 'non', w: 6, q: 'Partages-tu ta position (Snap Map, Localiser, carte Instagram) avec des personnes que tu ne connais pas en vrai ?',
    risk: 'Position partagée avec des inconnus', why: 'Ces personnes peuvent voir ton domicile et tes trajets.',
    fix: 'Active le mode fantôme sur Snapchat et vérifie la liste des personnes dans l’app Localiser.', go: 'snapchat' },
  { id: 'exif', cat: 'lieu', good: 'non', w: 2, q: 'L’appareil photo de ton iPhone enregistre-t-il la position des photos ?',
    risk: 'Photos avec position GPS', why: 'Une photo envoyée en fichier original peut contenir les coordonnées exactes de la prise de vue.',
    fix: 'Réglages › Confidentialité et sécurité › Service de localisation › Appareil photo › Jamais.', go: 'photo' },

  { id: 'inconnus', cat: 'habitudes', good: 'non', w: 4, q: 'Acceptes-tu des abonnés ou amis que tu ne connais pas ?',
    risk: 'Inconnus parmi tes contacts', why: 'Un compte privé ne protège que si tu connais les personnes à l’intérieur.',
    fix: 'Trie ta liste d’abonnés et retire les comptes que tu ne reconnais pas. Ils ne reçoivent pas d’alerte.', go: 'reseaux' },
  { id: 'proches', cat: 'habitudes', good: 'non', w: 3, q: 'Tes proches publient-ils des photos ou des infos sur toi sans te demander ?',
    risk: 'Proches qui publient sur toi', why: 'Tes réglages ne protègent pas ce que publient les autres.',
    fix: 'Demande-leur de retirer les informations sensibles et active la validation des identifications.' },
  { id: 'anciens', cat: 'habitudes', good: 'non', w: 3, q: 'As-tu d’anciens comptes que tu n’utilises plus ?',
    risk: 'Anciens comptes oubliés', why: 'Ils gardent des informations dépassées et finissent souvent dans des fuites.',
    fix: 'Cherche « bienvenue » ou « confirme ton compte » dans ta boîte mail, puis supprime les comptes inutiles.', go: 'recherche' },
  { id: 'fuite6', cat: 'habitudes', good: 'oui', w: 3, q: 'As-tu vérifié tes adresses e-mail dans un service de fuites ces 6 derniers mois ?',
    risk: 'Fuites non vérifiées récemment', why: 'De nouvelles fuites sont ajoutées en permanence aux bases de vérification.',
    fix: 'Fais la vérification et active l’alerte gratuite par e-mail.', go: 'fuites' },
];

// ---------- Réseaux sociaux ----------
const TT = 'Profil › ☰ › Paramètres et confidentialité › ';
export const NETS = {
  tiktok: {
    name: 'TikTok', hue: '#2ee59d',
    intro: 'Le compte privé et la suggestion de compte sont les deux réglages qui changent le plus ton exposition.',
    items: [
      { id: 'prive', w: 6, t: 'Compte privé activé', p: TT + 'Confidentialité › Compte privé', y: 'Tu valides chaque abonné. Les duos, collages et téléchargements de tes vidéos sont aussi bloqués.' },
      { id: 'suggere', w: 5, t: '« Suggérer votre compte à d’autres » désactivé', p: TT + 'Confidentialité › Suggérer votre compte à d’autres', y: 'Coupe toutes les options : contacts, amis Facebook, personnes qui ouvrent ou envoient des liens. C’est souvent ainsi qu’un compte anonyme est retrouvé.' },
      { id: 'contacts', w: 4, t: 'Synchronisation des contacts désactivée', p: TT + 'Confidentialité › Synchroniser les contacts et les amis Facebook', y: 'Retire aussi les contacts déjà synchronisés. Vérifie en plus dans Réglages iPhone › Confidentialité et sécurité › Contacts.' },
      { id: 'a2f', w: 6, t: 'Validation en deux étapes activée', p: TT + 'Sécurité et autorisations › Validation en deux étapes', y: 'Choisis au moins deux méthodes. L’application d’authentification est la plus solide.' },
      { id: 'appareils', w: 4, t: 'Appareils connectés vérifiés', p: TT + 'Sécurité et autorisations › Gérer les appareils', y: 'Retire tout appareil que tu ne reconnais pas, puis change ton mot de passe.' },
      { id: 'position', w: 5, t: 'Position refusée à TikTok', p: 'Réglages iPhone › Confidentialité et sécurité › Service de localisation › TikTok › Jamais', y: 'TikTok fonctionne très bien sans ta position.' },
      { id: 'bio', w: 5, t: 'Bio, pseudo et photo sans indice personnel', p: 'Profil › Modifier le profil', y: 'Pas d’école, de ville, d’âge, de nom complet ni de lien vers un compte à ton nom.' },
      { id: 'videos', w: 5, t: 'Anciennes vidéos relues', p: 'Profil › vidéo › ••• › Paramètres de confidentialité', y: 'Cherche une façade, un nom de rue, un uniforme, une plaque, une vue de fenêtre, un courrier. Passe la vidéo sur « Moi uniquement » en cas de doute.' },
      { id: 'mp', w: 3, t: 'Messages directs limités', p: TT + 'Confidentialité › Messages directs', y: 'Choisis Amis ou Personne. TikTok réserve les messages aux 16 ans et plus.' },
      { id: 'abos', w: 3, t: 'Liste des abonnements masquée', p: TT + 'Confidentialité › Liste des abonnements › Moi uniquement', y: 'Cette liste révèle tes amis réels, donc ton école et ta ville.' },
      { id: 'coms', w: 2, t: 'Commentaires limités et filtrés', p: TT + 'Confidentialité › Commentaires', y: 'Limite aux amis et ajoute ton nom, ta ville et ton école aux mots-clés filtrés.' },
      { id: 'dl', w: 2, t: 'Téléchargement des vidéos désactivé', p: TT + 'Confidentialité › Téléchargements', y: 'Cela n’empêche pas un enregistrement d’écran, mais limite les copies faciles.' },
      { id: 'duo', w: 2, t: 'Duo et collage limités', p: TT + 'Confidentialité › Duo / Collage', y: 'Évite que ton image soit reprise dans la vidéo d’un inconnu.' },
      { id: 'statut', w: 1, t: 'Statut d’activité désactivé', p: TT + 'Confidentialité › Statut d’activité', y: 'Personne ne voit quand tu es en ligne.' },
    ],
    links: [
      ['Paramètres du compte, page officielle', 'https://www.tiktok.com/safety/fr-fr/account-settings'],
      ['Signaler sur TikTok, page officielle', 'https://www.tiktok.com/safety/fr-fr/reporting'],
      ['Formulaire « atteinte à la vie privée »', 'https://www.tiktok.com/legal/report/privacy?lang=fr'],
    ],
    report: 'Appui long sur la vidéo, le commentaire ou le message › Signaler › choisis le motif lié au partage d’informations personnelles ou au harcèlement. Pour un compte : profil › Partager › Signaler.',
  },
  snapchat: {
    name: 'Snapchat', hue: '#4f9bff',
    intro: 'La Snap Map est le point le plus sensible : règle-la en premier.',
    items: [
      { id: 'fantome', w: 6, t: 'Mode fantôme activé sur la Snap Map', p: 'Carte › roue dentée › Mode fantôme › Jusqu’à désactivation', y: 'Personne ne voit ta position. Un Snap que tu publies toi-même sur la carte peut quand même y apparaître.' },
      { id: 'a2f', w: 6, t: 'Authentification à deux facteurs activée', p: 'Profil › Réglages › Authentification à deux facteurs', y: 'Choisis l’application d’authentification et garde ton code de récupération hors du téléphone.' },
      { id: 'contact', w: 4, t: '« Me contacter » limité aux amis', p: 'Profil › Réglages › Contrôle de confidentialité › Me contacter', y: 'Les inconnus ne peuvent plus t’écrire directement.' },
      { id: 'ajout', w: 4, t: 'Suggestion de ton compte désactivée', p: 'Profil › Réglages › Contrôle de confidentialité › M’afficher dans les suggestions (Ajout rapide)', y: 'Ton compte n’est plus proposé aux amis d’amis.' },
      { id: 'tel', w: 4, t: 'Recherche par numéro et e-mail désactivée', p: 'Profil › Réglages › Numéro de mobile, puis E-mail', y: 'Décoche l’option qui permet aux autres de te trouver avec ces informations.' },
      { id: 'story', w: 3, t: 'Story visible par tes amis seulement', p: 'Profil › Réglages › Contrôle de confidentialité › Voir ma Story', y: 'Une story publique montre souvent des lieux et des habitudes.' },
      { id: 'amis', w: 4, t: 'Liste d’amis triée', p: 'Profil › Mes amis', y: 'Retire toute personne que tu n’as jamais rencontrée ou que tu ne reconnais pas.' },
      { id: 'nom', w: 2, t: 'Nom affiché sans nom de famille', p: 'Profil › Réglages › Nom', y: 'Ton nom affiché est visible même par des personnes qui ne sont pas tes amis.' },
      { id: 'position', w: 3, t: 'Accès à la position limité dans iOS', p: 'Réglages iPhone › Confidentialité et sécurité › Service de localisation › Snapchat', y: 'Choisis Jamais, ou « Lorsque l’app est active » avec la position exacte désactivée.' },
      { id: 'yeux', w: 1, t: 'Souvenirs sensibles dans « Mes yeux seulement »', p: 'Souvenirs › sélectionner › Masquer', y: 'Ce dossier est protégé par un code séparé.' },
    ],
    links: [
      ['Centre d’aide Snapchat', 'https://help.snapchat.com/hc/fr-fr'],
      ['Réglages de confidentialité (en anglais)', 'https://help.snapchat.com/hc/en-us/articles/7012343074580-How-do-I-change-my-privacy-settings-on-Snapchat'],
      ['Comment signaler un Snap (en anglais)', 'https://values.snap.com/safety/safety-reporting'],
    ],
    report: 'Appui long sur le Snap, le message ou le nom du compte › Signaler. Le signalement est confidentiel. Si la personne t’a bloqué, passe par le centre d’aide.',
  },
  instagram: {
    name: 'Instagram', hue: '#4f9bff',
    intro: 'Un compte professionnel ne peut pas être privé : repasse en compte personnel si besoin.',
    items: [
      { id: 'prive', w: 6, t: 'Compte privé activé', p: 'Profil › ☰ › Confidentialité du compte › Compte privé', y: 'Seuls les abonnés que tu approuves voient tes publications.' },
      { id: 'a2f', w: 6, t: 'Authentification à deux facteurs activée', p: 'Profil › ☰ › Espace Comptes › Mot de passe et sécurité › Authentification à deux facteurs', y: 'Préfère l’application d’authentification au SMS.' },
      { id: 'carte', w: 5, t: 'Partage de position désactivé sur la carte', p: 'Messages › Carte › réglages › Personne', y: 'Si la carte n’apparaît pas chez toi, choisis « Pas chez moi ».' },
      { id: 'bio', w: 4, t: 'Bio et photo sans indice personnel', p: 'Profil › Modifier le profil', y: 'Pas d’école, de ville, d’âge ni de lien vers tes autres comptes.' },
      { id: 'tags', w: 3, t: 'Identifications à approuver manuellement', p: 'Profil › ☰ › Identifications et mentions', y: 'Tu choisis ce qui apparaît sur ton profil.' },
      { id: 'lieux', w: 4, t: 'Lieux retirés des anciennes publications', p: 'Publication › ••• › Modifier › lieu', y: 'Plusieurs lieux proches suffisent à situer ton quartier.' },
      { id: 'contacts', w: 3, t: 'Importation des contacts désactivée', p: 'Espace Comptes › Vos informations et autorisations › Importer les contacts', y: 'Évite que ton compte soit suggéré à tout ton répertoire.' },
      { id: 'sessions', w: 4, t: 'Lieux de connexion vérifiés', p: 'Espace Comptes › Mot de passe et sécurité › Lieu de connexion', y: 'Déconnecte tout appareil inconnu.' },
      { id: 'statut', w: 2, t: 'Statut en ligne désactivé', p: 'Profil › ☰ › Messages et réponses aux stories › Afficher le statut en ligne', y: 'Personne ne voit quand tu es connecté.' },
      { id: 'abos', w: 3, t: 'Abonnés inconnus retirés', p: 'Profil › Abonnés › Supprimer', y: 'La personne retirée ne reçoit pas de notification.' },
    ],
    links: [
      ['Passer en compte privé', 'https://help.instagram.com/448523408565555'],
      ['Informations privées publiées par quelqu’un', 'https://help.instagram.com/122717417885747/'],
      ['Formulaire « violation de la vie privée »', 'https://help.instagram.com/contact/504521742987441'],
    ],
    report: '••• sur la publication ou le profil › Signaler. Pour un message : appui long › Signaler. Le signalement est anonyme.',
  },
  discord: {
    name: 'Discord', hue: '#2ee59d',
    intro: 'Les connexions affichées (Steam, Spotify, Xbox) sont le moyen le plus courant de relier un compte Discord à une identité.',
    items: [
      { id: 'connexions', w: 5, t: 'Connexions masquées sur le profil', p: 'Ton avatar › Paramètres › Connexions › Afficher sur le profil : désactivé', y: 'Elles révèlent tes pseudos sur d’autres plateformes.' },
      { id: 'a2f', w: 6, t: 'Authentification à deux facteurs activée', p: 'Paramètres › Compte › Authentification à deux facteurs', y: 'Garde les codes de secours hors du téléphone. Ne scanne jamais un QR code envoyé par quelqu’un : il peut ouvrir ton compte.' },
      { id: 'mp', w: 4, t: 'Messages privés des membres de serveurs bloqués', p: 'Paramètres › Contenu et réseau social › Autorisations sociales', y: 'Applique le changement à tous les serveurs existants quand Discord le propose.' },
      { id: 'demandes', w: 4, t: 'Demandes d’ami limitées', p: 'Paramètres › Contenu et réseau social › Demandes d’ami', y: 'Désactive « Tout le monde ».' },
      { id: 'profil', w: 4, t: 'Profil et « À propos » sans indice personnel', p: 'Paramètres › Profil', y: 'Pas d’âge, de ville, de prénom réel ni de lien vers d’autres comptes.' },
      { id: 'appareils', w: 4, t: 'Appareils connectés vérifiés', p: 'Paramètres › Appareils', y: 'Déconnecte tout ce que tu ne reconnais pas.' },
      { id: 'liens', w: 3, t: 'Liens et fichiers d’inconnus ignorés', p: 'Habitude à prendre', y: 'Un lien piégé peut relever ton adresse IP ou voler ta session. N’installe jamais un « jeu à tester ».' },
      { id: 'serveurs', w: 2, t: 'Anciens serveurs quittés', p: 'Appui long sur le serveur › Quitter', y: 'Supprime d’abord tes messages qui contiennent des informations personnelles : ils restent après ton départ.' },
      { id: 'activite', w: 1, t: 'Activité en cours masquée', p: 'Paramètres › Confidentialité de l’activité', y: 'Évite d’indiquer quand et à quoi tu joues.' },
    ],
    links: [
      ['Blocage et confidentialité (en anglais)', 'https://support.discord.com/hc/en-us/articles/217916488-Blocking-Privacy-Settings'],
      ['Comment signaler (en anglais)', 'https://support.discord.com/hc/en-us/articles/360000291932-How-to-Properly-Report-Issues-to-Trust-Safety'],
      ['Centre d’aide Discord', 'https://support.discord.com/hc/fr'],
    ],
    report: 'Appui long sur le message › Signaler. Partager ou menacer de partager des informations personnelles enfreint les règles de Discord. Ne supprime pas le message avant de l’avoir signalé.',
  },
};

// ---------- Vérification guidée ----------
export const SEARCH = [
  { id: 'nom', w: 5, t: 'Ton nom complet', need: ['nom'], q: f => `"${f.nom}"`, look: 'Regarde les deux premières pages, puis l’onglet Images.', fix: 'Demande la suppression au site, puis le déréférencement au moteur.' },
  { id: 'nomville', w: 5, t: 'Ton nom et ta ville', need: ['nom', 'ville'], q: f => `"${f.nom}" ${f.ville}`, look: 'Cherche une adresse, un club, un établissement, un article local.', fix: 'Contacte le club ou l’établissement pour faire retirer ton nom.' },
  { id: 'pseudo', w: 4, t: 'Ton pseudo principal', need: ['pseudo'], q: f => `"${f.pseudo}"`, look: 'Repère d’anciens comptes, forums et jeux liés à ce pseudo.', fix: 'Supprime ou renomme les comptes qui te relient à ton identité.' },
  { id: 'tel', w: 6, t: 'Ton numéro de téléphone', need: ['tel'], q: f => { const n = f.tel.replace(/\D/g, '').replace(/^33/, '0'); return `"${n}" OR "${n.replace(/(\d\d)(?=\d)/g, '$1 ')}"`; }, look: 'Petites annonces, annuaires, CV en ligne.', fix: 'Demande la suppression au site et passe sur liste rouge auprès de ton opérateur.' },
  { id: 'mail', w: 4, t: 'Ton adresse e-mail', need: ['mail'], q: f => `"${f.mail}"`, look: 'Forums, documents PDF, anciennes annonces.', fix: 'Utilise « Masquer mon adresse e-mail » d’iCloud+ ou une adresse dédiée pour tes inscriptions.' },
  { id: 'cv', w: 4, t: 'Tes documents en ligne', need: ['nom'], q: f => `"${f.nom}" filetype:pdf`, look: 'CV, listes de résultats, comptes rendus, inscriptions.', fix: 'Demande à l’organisme de retirer le document ou de masquer ton nom.' },
];
export const MANUAL = [
  { id: 'deconnecte', w: 4, t: 'Voir tes profils comme un inconnu', how: 'Ouvre un onglet privé dans Safari et affiche chacun de tes profils sans être connecté. Note ce qui reste visible.', fix: 'Passe en privé les profils qui montrent trop, et nettoie la bio.' },
  { id: 'image', w: 4, t: 'Ta photo de profil', how: 'Fais une recherche d’image avec ta photo de profil. Si elle apparaît ailleurs, tes comptes peuvent être reliés.', fix: 'Utilise une image différente sur chaque plateforme.', link: ['Ouvrir Google Images', 'https://images.google.com/'] },
  { id: 'annuaire', w: 5, t: 'Les annuaires', how: 'Cherche le nom du titulaire de la ligne fixe ou mobile de ton foyer. L’adresse y figure souvent.', fix: 'Demande l’inscription en liste rouge à l’opérateur : elle est gratuite.', link: ['Ouvrir les Pages Blanches', 'https://www.pagesjaunes.fr/pagesblanches'] },
  { id: 'comptes', w: 3, t: 'Tes anciens comptes', how: 'Dans ta boîte mail, cherche « bienvenue », « confirme ton adresse » et « mot de passe oublié ».', fix: 'Supprime les comptes inutiles, un par un.' },
];

// ---------- Fuites ----------
export const LEAK_DATA = [
  ['mdp', 'Mot de passe', 6, 'Change ce mot de passe sur le site touché et partout où tu l’as réutilisé, puis active la double authentification.'],
  ['tel', 'Téléphone', 4, 'Méfie-toi des SMS et appels urgents. Ne donne jamais un code reçu par SMS.'],
  ['adresse', 'Adresse postale', 5, 'Préviens les personnes de ton foyer et garde la preuve de la fuite dans ton coffre.'],
  ['naissance', 'Date de naissance', 3, 'Ne l’utilise plus comme réponse à une question secrète.'],
  ['ip', 'Adresse IP', 1, 'Elle ne donne qu’une zone approximative. Redémarre ta box : l’adresse change chez certains opérateurs.'],
  ['banque', 'Données bancaires', 6, 'Surveille tes comptes et préviens ta banque. Fais opposition au moindre doute.'],
];

// ---------- Mode urgence ----------
export const SOS_STEPS = [
  { id: 'calme', t: 'Ne réponds pas et ne paie rien', d: 'Une réponse, même pour te défendre, encourage la personne. Payer n’arrête presque jamais un chantage.' },
  { id: 'preuves', t: 'Garde les preuves avant tout', d: 'Capture l’écran avec le pseudo, la date et l’adresse (URL) visibles. Fais-le avant de signaler ou de bloquer : le contenu peut disparaître.', go: ['coffre', 'Ouvrir le coffre'] },
  { id: 'parler', t: 'Préviens quelqu’un de confiance', d: 'Un parent, un proche, un adulte de ton établissement. Si tu es mineur, le 3018 peut intervenir directement auprès des plateformes.', go: ['contacts', 'Voir les numéros'] },
  { id: 'prive', t: 'Passe tous tes comptes en privé', d: 'TikTok d’abord, puis Instagram, Snapchat (mode fantôme) et Discord. Coupe aussi les partages de position.', go: ['reseaux', 'Ouvrir les guides'] },
  { id: 'comptes', t: 'Sécurise ta boîte mail, puis tes comptes', d: 'Nouveau mot de passe unique, double authentification, déconnexion des autres appareils. La boîte mail en premier.' },
  { id: 'signaler', t: 'Signale chaque contenu', d: 'Utilise le signalement de la plateforme, puis PHAROS si le contenu est illicite. Demande à tes proches de signaler aussi, sans partager le contenu.', go: ['signaler', 'Liens de signalement'] },
  { id: 'retrait', t: 'Demande la suppression et le déréférencement', d: 'Écris au site avec un modèle prêt à envoyer, puis demande aux moteurs de recherche de masquer la page.', go: ['messages', 'Modèles de messages'] },
  { id: 'plainte', t: 'Porte plainte', d: 'Révéler des informations sur quelqu’un pour l’exposer à un risque est un délit (article 223-1-1 du Code pénal). Viens avec ton export de preuves. Un commissariat ou une gendarmerie ne peut pas refuser ta plainte.', go: ['messages', 'Préparer le résumé des faits'] },
  { id: 'suivi', t: 'Surveille les jours suivants', d: 'Commandes que tu n’as pas passées, appels masqués, perte soudaine de réseau mobile, connexions inconnues. Note chaque fait dans le coffre.' },
];

export const CONTACTS = [
  { n: '17', t: 'Police ou gendarmerie', d: 'Danger immédiat : quelqu’un est devant chez toi, menace de mort, agression.', tag: '24 h/24' },
  { n: '112', t: 'Urgences, partout en Europe', d: 'Gratuit, depuis un fixe ou un mobile, en France comme en voyage.', tag: '24 h/24' },
  { n: '114', t: 'Urgences par SMS', d: 'Pour les personnes sourdes, malentendantes ou qui ne peuvent pas parler.', tag: '24 h/24', sms: true, url: 'https://www.urgence114.fr' },
  { n: '3018', t: 'Violences numériques et harcèlement', d: 'Gratuit, anonyme et confidentiel, pour les jeunes, les parents et les professionnels. Peut demander un retrait rapide aux plateformes. Aussi par tchat et dans l’app 3018.', tag: '7 j/7, 9 h à 23 h', url: 'https://3018.fr', main: true },
  { n: '15', t: 'SAMU', d: 'Urgence médicale.', tag: '24 h/24' },
  { n: '18', t: 'Pompiers', d: 'Incendie, accident, personne en danger.', tag: '24 h/24' },
  { n: '3114', t: 'Prévention du suicide', d: 'Si tu as des idées noires. Gratuit et confidentiel.', tag: '24 h/24', url: 'https://3114.fr' },
  { n: '119', t: 'Enfance en danger', d: 'Pour un mineur en danger ou qui risque de l’être.', tag: '24 h/24', url: 'https://www.allo119.gouv.fr' },
  { n: '116 006', t: 'France Victimes', d: 'Aide juridique et psychologique aux victimes. Gratuit.', tag: '7 j/7, 9 h à 20 h', url: 'https://www.justice.fr/je-suis-victime/116006' },
];

export const REPORTS = [
  { h: 'Services publics français', l: [
    ['17Cyber', 'Diagnostic et tchat avec un policier ou un gendarme, 24 h/24', 'https://17cyber.gouv.fr'],
    ['PHAROS', 'Signaler un contenu illicite en ligne. Ne remplace pas une plainte.', 'https://www.internet-signalement.gouv.fr'],
    ['Moins de 18 ans : tchat dédié', 'Cyberharcèlement, menaces, chantage, avec des policiers et gendarmes spécialisés', 'https://www.masecurite.interieur.gouv.fr/fr/demarches-en-ligne/cyberharcelement-enfants-adolescents-mineurs'],
    ['Porter plainte', 'Démarches sur service-public.gouv.fr', 'https://www.service-public.gouv.fr/particuliers/vosdroits/F35460'],
    ['CNIL', 'Si un site ne répond pas à ta demande de suppression sous un mois', 'https://www.cnil.fr/fr/plaintes'],
  ] },
  { h: 'Plateformes', l: [
    ['TikTok', 'Formulaire d’atteinte à la vie privée', 'https://www.tiktok.com/legal/report/privacy?lang=fr'],
    ['Snapchat', 'Centre d’aide et formulaire de signalement', 'https://help.snapchat.com/hc/fr-fr'],
    ['Instagram', 'Formulaire de violation de la vie privée', 'https://help.instagram.com/contact/504521742987441'],
    ['Discord', 'Comment signaler (en anglais)', 'https://support.discord.com/hc/en-us/articles/360000291932-How-to-Properly-Report-Issues-to-Trust-Safety'],
  ] },
  { h: 'Moteurs de recherche', l: [
    ['Google : retirer des infos personnelles', 'Adresse, téléphone, doxxing', 'https://support.google.com/websearch/answer/9673730?hl=fr'],
    ['Google : droit à l’oubli', 'Demande européenne de déréférencement', 'https://support.google.com/legal/answer/10769224?hl=fr'],
    ['Bing', 'Demande de blocage de résultats en Europe', 'https://www.bing.com/webmaster/tools/eu-privacy-request?setlang=fr'],
    ['Google : résultats vous concernant', 'Suivi de tes coordonnées dans la recherche, avec alertes. Réservé aux plus de 18 ans, selon les pays.', 'https://myactivity.google.com/results-about-you?hl=fr'],
  ] },
  { h: 'Images intimes', l: [
    ['Take It Down', 'Moins de 18 ans au moment de l’image. L’image reste sur ton téléphone.', 'https://takeitdown.ncmec.org'],
    ['StopNCII', '18 ans et plus. L’image reste sur ton téléphone.', 'https://stopncii.org'],
  ] },
];

// ---------- Modèles ----------
export const INFO_KINDS = ['nom et prénom', 'adresse postale', 'numéro de téléphone', 'adresse e-mail', 'établissement scolaire', 'lieu de travail', 'photographies', 'informations sur ma famille'];
const v = (x, blank) => (x && x.trim()) || blank;
const infos = f => (f.kinds && f.kinds.length ? f.kinds.join(', ') : '[informations concernées]');
const d = f => (f.date ? new Date(f.date + 'T12:00').toLocaleDateString('fr-FR', { day: 'numeric', month: 'long', year: 'numeric' }) : '[date]');
const minor = f => (f.minor ? '\n\nJe précise que je suis mineur(e), ce qui rend cette demande particulièrement urgente.' : '');

export const TEMPLATES = [
  { id: 'plateforme', t: 'À une plateforme', s: 'TikTok, Snapchat, Instagram, Discord', subject: 'Signalement urgent : divulgation de mes informations personnelles',
    body: f => `Bonjour,

Un contenu publié sur votre plateforme divulgue mes informations personnelles sans mon consentement et m’expose à un risque.

Lien du contenu : ${v(f.url, '[lien]')}
Compte à l’origine de la publication : ${v(f.auteur, '[pseudo]')}
Informations divulguées : ${infos(f)}
Constaté le : ${d(f)}

Cette divulgation est susceptible de constituer un délit (article 223-1-1 du Code pénal français). Je vous demande, sur le fondement de l’article 16 du règlement (UE) 2022/2065 (DSA), de retirer ce contenu dans les plus brefs délais et de conserver les données utiles à une enquête.${minor(f)}

Je déclare de bonne foi que ces informations sont exactes.

Cordialement,
${v(f.nom, '[nom ou pseudo]')}
${v(f.mail, '[e-mail de contact]')}` },
  { id: 'site', t: 'À un site web', s: 'Droit à l’effacement, RGPD article 17', subject: 'Demande d’effacement de données personnelles (article 17 du RGPD)',
    body: f => `Madame, Monsieur,

Des données personnelles me concernant sont publiées sur votre site sans mon accord :

Page(s) : ${v(f.url, '[lien]')}
Données concernées : ${infos(f)}
Constaté le : ${d(f)}

En application de l’article 17 du Règlement général sur la protection des données (RGPD), je vous demande d’effacer ces données dans les meilleurs délais et de faire le nécessaire pour que la page ne soit plus référencée par les moteurs de recherche.

Leur diffusion m’expose à un risque de harcèlement et d’atteinte à ma sécurité.${minor(f)}

Vous disposez d’un délai maximal d’un mois pour me répondre (article 12.3 du RGPD). Sans réponse satisfaisante, je saisirai la CNIL.

Cordialement,
${v(f.nom, '[nom]')}
${v(f.mail, '[e-mail de contact]')}` },
  { id: 'moteur', t: 'À un moteur de recherche', s: 'Déréférencement, à coller dans le formulaire', subject: 'Demande de déréférencement',
    body: f => `Je demande le déréférencement de la page suivante, qui apparaît lors d’une recherche sur mon nom :

${v(f.url, '[lien]')}

Nom recherché : ${v(f.nom, '[nom]')}

Cette page contient des données personnelles me concernant (${infos(f)}), publiées sans mon consentement. Elles ne présentent aucun intérêt pour le public et m’exposent à un risque de harcèlement.${minor(f)}

Cette demande est fondée sur les articles 17 et 21 du RGPD.` },
  { id: 'faits', t: 'Résumé des faits pour une plainte', s: 'À remettre au commissariat ou à la gendarmerie', subject: 'Résumé des faits',
    body: f => `RÉSUMÉ DES FAITS

Personne concernée : ${v(f.nom, '[nom et prénom]')}${f.minor ? ' (mineur·e)' : ''}
Date de découverte : ${d(f)}
Compte ou personne à l’origine : ${v(f.auteur, '[pseudo]')}
Lien(s) : ${v(f.url, '[lien]')}
Informations divulguées : ${infos(f)}

Déroulement des faits, dans l’ordre :
1. [premier fait : date, heure, plateforme]
2. [deuxième fait]
3. [dernier fait]

Conséquences pour moi : [appels, messages, déplacements à mon domicile, peur, absences…]
Témoins éventuels : [noms]

Signalements déjà faits : [plateforme, PHAROS, 3018]

Textes pouvant être évoqués : article 223-1-1 du Code pénal (divulgation d’informations exposant à un risque), article 222-17 (menaces), article 222-33-2-2 (harcèlement).

Pièces jointes : captures d’écran, liens, export du coffre-fort de preuves.` },
  { id: 'proche', t: 'À un proche', s: 'Demander de l’aide simplement', subject: 'J’ai besoin de ton aide',
    body: f => `J’ai besoin de ton aide. Quelqu’un menace de publier ou a publié des informations personnelles sur moi (${infos(f)}).

Peux-tu m’aider à signaler les contenus et à garder les preuves ? S’il te plaît, ne réponds pas à cette personne, ne partage pas le contenu et ne donne aucune information sur moi à un inconnu, même s’il dit être un ami.

Est-ce qu’on peut se parler aujourd’hui ?` },
  { id: 'etab', t: 'À ton établissement ou employeur', s: 'Prévenir et demander une protection', subject: 'Divulgation d’informations personnelles me concernant',
    body: f => `Madame, Monsieur,

Je vous informe que des informations personnelles me concernant (${infos(f)}) ont été diffusées en ligne le ${d(f)} sans mon consentement.

Je vous demande de ne communiquer aucune information à mon sujet par téléphone, par message ou à l’accueil, et de me prévenir si une personne inconnue me demande.

Je souhaite également échanger avec vous sur les mesures à prendre pour ma sécurité.

Cordialement,
${v(f.nom, '[nom et prénom]')}` },
];

// ---------- Coffre ----------
export const EV_TYPES = ['Menace', 'Doxxing', 'Harcèlement', 'Chantage', 'Usurpation d’identité', 'Compte piraté', 'Autre'];
export const EV_NETS = ['TikTok', 'Snapchat', 'Instagram', 'Discord', 'WhatsApp', 'SMS ou appel', 'E-mail', 'Site web', 'En personne', 'Autre'];

// 128 mots simples : 7 mots tirés au hasard donnent 49 bits d'entropie.
export const WORDS = ('abeille acier amande ancre argile arbre astre atlas avion balai balcon bambou banane barque basalte bateau berger biche bison bocal bouclier boussole branche brique brume bulle cactus cadran caillou canal canard carafe carton cascade castor cerise chalet chance chaise cheval chemise citron clairon cloche colline comete compas copeau corail coton couteau crayon cuivre cygne dauphin delta desert diamant domino dragon dune ecaille echelle eclair ecorce encre epice erable etoile fable falaise farine faucon fenouil ferme feutre ficelle flamme fleuve flocon forge fougere fraise galet girafe givre glacier granit grenier grotte guitare hamac herisson hibou horizon igloo ivoire jardin jasmin jonque kayak lagune lanterne lavande legume levier licorne lilas losange loutre lune mangue marbre meteore miel moulin nacre nuage oasis ocean olive orage orbite palmier panda papier pepite phare pierre pinceau').split(' ').slice(0, 128);
