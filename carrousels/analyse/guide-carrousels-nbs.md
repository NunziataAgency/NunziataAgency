# Les carrousels de The Next Big Sh*t : analyse et guide de production

Base analysée : **122 carrousels** publiés entre le 28 août et le 30 novembre 2026, soit **906 slides** lues une par une. Chaque carrousel a sa fiche détaillée dans `fiches-carrousels-nbs.md`.
Les données sont dans `carrousels/base-nbs/` : `carrousels-nbs.csv` (une ligne par carrousel, texte de chaque slide) et `posts.jsonl` (données complètes). Les images des slides sont dans le dossier du projet `carrousels/base-nbs/slides/<code>/`.

> Réserve : les likes ont été relevés le 2 décembre. Un post de septembre a eu 3 mois pour en accumuler, un post de fin novembre quelques jours. Les comparaisons entre périodes sont donc à prendre avec précaution. Les comparaisons de format, de sujet et d'heure restent valables.

## 1. Les chiffres clés

| | Valeur |
|---|---|
| Likes, médiane | **291** (soit 0,24 % des 120 000 abonnés) |
| Likes, 1 carrousel sur 4 au-dessus de | 504 |
| Likes, 1 sur 10 au-dessus de | 716 |
| Records | **21 914** (Lego), 4 538 (Niel/Pigasse/Legend), 1 881 (a16z / écoles de commerce) |
| Commentaires, médiane | **6** seulement : le « Commente NBS » ne marche pas fort sur les carrousels |
| Rythme | 1 à 2 carrousels par jour ouvré, presque rien le week-end |
| Nombre de slides | **7 (37 %) ou 8 (29 %)**. 6 : 18 %. 9 et plus : 15 % |
| Texte par slide | **~40 mots en médiane**, 66 au maximum |

**Ce qui marche le mieux :**
- **Heure** : les carrousels publiés **vers 18h-19h** ont la meilleure médiane (561 likes). Ceux de 15h-17h sont les plus faibles (148). Le matin (6h-7h) et le midi (12h-14h) sont corrects (~310-360).
- **Longueur** : les carrousels de 9 slides font mieux (médiane 422) que ceux de 6 slides (197), et 7-8 slides se situent autour de 295. Un vrai récit en 8-9 temps vaut mieux qu'un sujet survolé.
- **Légende** : les légendes éditoriales (le sujet résumé en 3-5 paragraphes) font mieux (médiane 296) que celles réduites à la pub de la newsletter (189).

## 2. Le gabarit, identique sur 122 carrousels

**Slide 1 · Couverture**
- Photo plein cadre d'une personne ou d'une marque connue (Musk, Zuckerberg, Xi Jinping, Lego, LVMH…), assombrie en bas.
- Logo « THE NEXT BIG SH*T » en haut à gauche.
- **Titre blanc très gras, 3 ou 4 lignes**, en bas à gauche.
- Une sous-ligne courte + une flèche ▶ qui invite à glisser (« La stratégie la plus contre-intuitive du moment ▶ »).
- Parfois un badge rouge « ALERTE INFO » au-dessus du titre.

**Slides 2 à N-2 · Le récit**
- Fond blanc, **texte en haut, photo en bas** (environ moitié-moitié), compteur « 3/7 » en haut à droite, petit carré rouge « NBS » en bas à droite.
- Une **première ligne en gras** qui fait avancer l'histoire : « Pourquoi ? », « Le problème ? », « Et c'est là que l'histoire devient troublante », « Concrètement, comment ça marche ? ».
- 2 à 4 paragraphes très courts, avec **les chiffres et les mots clés en rouge**.
- Des listes en « → » ou en « 1) 2) 3) ».
- Les sources et les crédits photo en tout petit.

**Slide N-1 · La leçon** (texte seul, centré, sans photo)
- « La leçon est simple : », « Mais il reste un problème majeur : », « Je pense que le débat va dépasser… ».
- Un avis tranché, une phrase en rouge.
- « Si tu as apprécié ce contenu… 👉 » puis le logo.

**Slide N · L'appel à l'action** (sur 3 carrousels sur 4)
- « **ALERTE PÉPITE :** » en rouge.
- « 100.000 entrepreneurs reçoivent tous les jours nos rapports privés pour avoir un coup d'avance. »
- « 💬 Commente "NBS" pour y avoir accès gratuitement. »
- Un téléphone qui montre la newsletter.

## 3. Les accroches qui marchent

Classées d'après leurs meilleurs carrousels :

| Type d'accroche | Exemples (likes) |
|---|---|
| **Le contre-pied** : un fait qui va contre l'intuition | « Lego interdit l'IA à ses designers… et réalise le meilleur semestre de son histoire » (21 914) |
| **L'histoire de coulisses** d'un grand nom | « L'étrange offre de Xavier Niel et Pigasse pour racheter Legend » (4 538), « Quelle est vraiment la fortune de Cyril Hanouna ? » (700) |
| **« La fin de… ? »** | « La fin des écoles de commerce ? » (1 881) |
| **La question géo-éco** surprenante | « Pourquoi personne ne veut visiter l'Inde ? » (1 510), « Pourquoi toute la tech s'emballe pour le Kazakhstan ? » (1 094), « Le Maroc veut devenir le nouveau Dubaï » (818) |
| **Le rapprochement de deux géants** | « LVMH pourrait-il racheter Nike ? » (1 344), « Et si Peugeot avait compris le marché mieux que Tesla ? » (665) |
| **L'injonction** directe au lecteur | « Par pitié, ne devenez pas le stagiaire de ChatGPT » (1 253) |
| **La France qui va mal** | « L'Europe fait fuir les entrepreneurs » (808), « Le budget Macron est catastrophique » (624), « L'État est un (très) mauvais DRH » (593) |
| **L'accusation choc** | « Mark Zuckerberg est le plus grand voleur de propriété intellectuelle de l'histoire » (621) |

Règles communes : **un nom connu ou un pays dans le titre**, un verbe fort, et une promesse d'explication (« pourquoi », « comment », « le plan (très malin) de… »).

## 4. Ce qui ne marche pas

Les 15 derniers du classement (52 à 113 likes) sont presque tous :
- **des contenus sponsorisés ou proches de la pub** : « Cette IA révolutionne l'entrepreneuriat », « Cette IA automatise votre travail sans coder », « Investir dès 10 $ », « Comment ajouter 1 000 € à votre retraite », « Rencontrez les meilleures écoles de MBA » ;
- **des tendances molles sans enjeu** : croisières de luxe, parmesan, marché des bébés, jeu mobile ;
- **des titres sans nom connu ni chiffre** (« Overdose d'IA », « Faut-il dire NON aux patrons ? »).

## 5. Ce que montre la lecture des 122 carrousels, un par un

Chaque carrousel a sa fiche (sujet, accroche, structure slide par slide, chiffres, visuel, raison du score) dans `fiches-carrousels-nbs.md`. Ce qui en ressort :

**1. Un carrousel sur cinq est une pub, et c'est ce qui tire la moyenne vers le bas.**
26 carrousels sur 122 sont des collaborations commerciales (VAWorld, Limova, Dibsteur, Ramify, Enky, Online Asset, Richard Group Investment, Immo Insolite, QS, InvestorX, eToro). Médiane : **161 likes**, contre **358** pour les carrousels éditoriaux. Les pubs qui démarrent par un vrai sujet (rembourser ses études seulement quand on gagne assez : 513 ; la tournée de Céline Dion : 336) font 2 à 3 fois mieux que celles qui parlent du produit dès la couverture (52 à 113). Leurs commentaires viennent du mot-clé (« Commentez MBA », « DIBSTEUR »), pas d'un débat.

**2. Le titre gagnant contient un nom propre.** Les 10 premiers en ont tous un : Lego, Xavier Niel, a16z et HEC, l'Inde, LVMH et Nike, ChatGPT, le Kazakhstan, Dubaï, le Maroc, l'Europe. Les titres sans nom finissent en bas : « Overdose d'IA » (364), « Quel futur pour le commerce mondial ? » (211), « Faut-il dire NON aux patrons ? » (70).

**3. Les meilleurs thèmes** (médiane des carrousels éditoriaux) : géo-économie d'un pays (~500), la France qui va mal (~500), société et générations (~420). L'IA est le thème le plus fréquent (38 carrousels) mais seulement ~290 de médiane : le sujet est saturé, il faut un angle contre-intuitif (Lego qui refuse l'IA, l'IA qui *crée* du travail pour les consultants).

**4. Le récit avance par questions.** Les relances les plus utilisées en première ligne de slide : « Pourquoi ? / Mais alors pourquoi ? » (38 fois), « Et si… » (23), « Le problème : » (22), « Résultat : » (18), « Concrètement : » (9), « Pause. » (6). Les listes numérotées « 1) 2) 3) » servent les dangers, raisons ou exemples (1 slide par point).

**5. L'avant-dernière slide est une opinion à la première personne.** « Je pense que… », « Je vous parie que… », « Je suis très bullish sur… », « Donc vous me voyez venir » : la conclusion donne un avis tranché ou une idée de business concrète (« créer un Netflix de l'expérience physique », « les formations cognitives pour adultes »). Les carrousels qui s'arrêtent sur un fait sans avis performent moins.

**6. La couverture : un visage ou un objet-marque, jamais une illustration.** Photo de dirigeant ou de chef d'État (Musk, Xi, Macron, Arnault, Huang), logo en volume (Ikea, Vinted, Accenture), objet iconique (sac Shein, bague Oura). Les couvertures en illustration ou en avatar 3D (#90, #94, #110, #122) sont toutes en bas du classement.

**7. Plus long marche mieux quand l'histoire est riche.** 9 slides : médiane 625 ; 10 slides : 858 (peu de cas) ; 6 slides : 206. Mais étirer ne sert à rien : le carrousel à 11 slides avec la même photo répétée fait 70.

**8. NBS a changé de format en novembre.** Début novembre : titre court sans sous-ligne, crédit photo « archives » sous le titre, légende réduite à la pub de la newsletter, plus de slide « Si tu as apprécié » ni « ALERTE PÉPITE ». Fin novembre, retour du CTA (« 100.000 entrepreneurs ») et d'une légende qui finit par « Commentez NBS », plus des compteurs « 2/7 » et des petits schémas maison. Les carrousels éditoriaux avec CTA ont une médiane de 389, ceux sans CTA de 294 (à nuancer : ce sont aussi les plus récents).

**9. Deux carrousels NBS sur l'IPO d'Anthropic, deux scores faibles.** « L'IPO d'Anthropic cache un piège à 800 milliards $ » (195 likes, publié à 11h42) et « Cette semaine, Anthropic entre en bourse » (101 likes, 11h, sans CTA, annonce sans tension). Pour notre carrousel Anthropic : un angle à tension pour le lecteur (« ce que ça change pour vous », un chiffre-choc, un parallèle avec une entreprise française), 8-9 slides, publication vers 18h.

## 6. Ce qu'on en tire pour Order & Chaos

1. **Même gabarit, ton identité** : couverture photo plein cadre et titre gras, slides texte en haut / photo en bas, une slide « leçon », puis « Commente CHAOS ». C'est la structure que le moteur produit déjà.
2. **7 à 9 slides, 40 mots maximum par slide**, une première ligne en gras qui relance, et les chiffres en couleur.
3. **Publier vers 18h**, et éviter le créneau 15h-17h.
4. **Choisir les sujets avec un grand nom ou un pays et un angle contre-intuitif.** Dans ta réserve, les meilleurs candidats sont : « OpenAI paie 8 000 $/mois pour rendre les commerçants accros », « L'IA est une bulle, et c'est génial », « Comment la Chine a pris la couronne du jeu mobile » (avec un angle Tencent/Riot plus fort que le leur), « Le luxe français s'effondre », « Mistral vs OVH ».
5. **Une vraie légende éditoriale** (3-5 paragraphes), pas seulement la promo de la newsletter.
6. **Garder les sponsors hors des carrousels**, ou les rendre vraiment éditoriaux : c'est ce qui fait le moins de likes chez eux.
7. **Finir par un avis personnel ou une idée de business** sur l'avant-dernière slide (« Je parie que… »), relancer chaque slide par une question, et toujours une vraie photo en couverture (visage ou objet-marque), jamais une illustration.
8. **Le « commente » ne fait pas de commentaires en masse sur les carrousels** (6 en médiane). Le carrousel sert à être enregistré et partagé. Pour la collecte d'abonnés, les posts image « carte d'actu » font mieux (2 600 likes et 339 commentaires sur « L'économie US cartonne »).

## 7. Formats d'image des slides NBS (mesure automatique des 918 slides, 08/12/2026)

Méthode : chaque slide est réduite en 108×135 px, puis on mesure, ligne par ligne, la part de pixels qui ne sont pas du fond gris clair. Un bloc d'au moins 12 lignes chargées est compté comme visuel. Le visuel est « pleine largeur » s'il couvre plus de 92 % de la largeur. Les résultats ont été vérifiés à l'œil sur des échantillons. La frontière entre « texte + petit élément » et « texte seul » reste approximative.

| Position | Format | Part |
|---|---|---|
| Couverture (134) | Photo plein cadre + titre blanc en bas | ~100 % (montage 2 visages ou visage + marque fréquent) |
| Slides du milieu (540) | Texte en haut + photo pleine largeur en bas | 72 % (391) |
| | Texte + visuel encadré (capture d'article, logo, graphique, produit détouré) | 14 % (73) |
| | Texte + petit élément (schéma fléché, chiffre clé, petit graphique) ou texte seul | 10 % (54) |
| | Photo plein cadre | 4 % (22) |
| Avant-dernière (122) | Texte centré sans photo (conclusion + « si tu as apprécié… ») | 67 % |
| Dernière (122) | CTA texte + mockup téléphone | ~83 % |

- La photo du bas commence à 51 % de la hauteur (médiane), touche le bord bas et fait toute la largeur : la slide est coupée en deux moitiés.
- Le visuel encadré fait ~37 % de la hauteur, avec des marges.
- Il n'y a pas d'alternance stricte. La mise en page reste la même, et c'est le sujet de la photo qui alterne (visage, logo, lieu, produit, document). 37 carrousels sur 122 n'ont que des slides « texte + photo en bas ». Un visuel encadré arrive souvent en slide 2 ou 3.
- Plus il y a de photos, mieux ça marche. Avec moins de 60 % de slides photo, la médiane est de 194 likes. Entre 60 et 85 %, elle est de 317 likes, et au-dessus de 85 %, de 332 likes. Le top 20 a 76 % de slides photo.
- Règle O&C : couverture photo plein cadre, puis texte en haut et photo en bas sur ~4 slides sur 5, un visuel encadré pour une capture ou un graphique, l'avant-dernière slide en texte centré, et le CTA avec le téléphone. Le moteur `outils/rendu-nbs.mjs` applique ces proportions (photo = 662 px sur 1350, encadré = 500 px).
