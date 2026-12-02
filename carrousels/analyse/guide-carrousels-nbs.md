# Les carrousels de The Next Big Sh*t : analyse et guide de production

Base analysée : **122 carrousels** publiés entre le 28 août et le 30 novembre 2026, soit **906 slides** lues une par une.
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

## 5. Ce qu'on en tire pour Order & Chaos

1. **Même gabarit, ton identité** : couverture photo plein cadre et titre gras, slides texte en haut / photo en bas, une slide « leçon », puis « Commente CHAOS ». C'est la structure que le moteur produit déjà.
2. **7 à 9 slides, 40 mots maximum par slide**, une première ligne en gras qui relance, et les chiffres en couleur.
3. **Publier vers 18h**, et éviter le créneau 15h-17h.
4. **Choisir les sujets avec un grand nom ou un pays et un angle contre-intuitif.** Dans ta réserve, les meilleurs candidats sont : « OpenAI paie 8 000 $/mois pour rendre les commerçants accros », « L'IA est une bulle, et c'est génial », « Comment la Chine a pris la couronne du jeu mobile » (avec un angle Tencent/Riot plus fort que le leur), « Le luxe français s'effondre », « Mistral vs OVH ».
5. **Une vraie légende éditoriale** (3-5 paragraphes), pas seulement la promo de la newsletter.
6. **Garder les sponsors hors des carrousels**, ou les rendre vraiment éditoriaux : c'est ce qui fait le moins de likes chez eux.
7. **Le « commente » ne fait pas de commentaires en masse sur les carrousels** (6 en médiane). Le carrousel sert à être enregistré et partagé. Pour la collecte d'abonnés, les posts image « carte d'actu » font mieux (2 600 likes et 339 commentaires sur « L'économie US cartonne »).
