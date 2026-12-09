# Analyse du compte Instagram @aktionnaire

Période : du 11 septembre au 9 décembre 2026, soit 3 mois. Relevé le 9 décembre.
Base : 451 posts avec leurs likes (148 carrousels, 151 posts statiques, 157 reels), 1 325 images de slides lues par OCR.
Données : `carrousels/base-aktionnaire/posts.jsonl`. Planches d'exemples : `/mnt/project-files/carrousels/aktionnaire/`.

> Réserves. Les likes ont été relevés le 9 décembre, donc un post de septembre a eu plus de temps pour en accumuler. Les heures sont en heure de Paris d'hiver (UTC+1), elles sont donc décalées d'une heure pour les posts d'avant le 25 octobre. Le classement automatique des slides et des sujets est approximatif. Il a été vérifié à l'œil sur des échantillons.

## 1. Les chiffres clés

| | Aktionnaire | NBS (pour comparer) |
|---|---|---|
| Abonnés | ~395 000 | ~120 000 |
| Posts par jour | **5,1** (week-end compris, moins le samedi et le dimanche) | 1 à 2, jours ouvrés |
| Likes médians d'un carrousel | **2 278** (0,58 % des abonnés) | 291 (0,24 %) |
| Commentaires médians d'un carrousel | 18 | 6 |

À taille égale, Aktionnaire fait **2,4 fois plus de likes par abonné** que NBS.

## 2. Quel format marche le mieux

| Format | Part des posts | Likes médians | Top 10 % (au-dessus de 4 984 likes) |
|---|---|---|---|
| **Post statique** (une image d'actu) | 33 % | **2 470** | **29 posts** |
| Carrousel | 32 % | 2 278 | 14 posts |
| Reel | 35 % | **830** | 3 posts |

- **Le post statique « carte d'actu » est leur meilleure arme.** C'est une photo plein cadre de la personne concernée, avec un titre blanc de 2 à 4 lignes en bas. Il y a souvent une étiquette rouge **BREAKING** (22 posts, médiane **2 974**) et la mention « Explications en description ↓ ». Toute l'explication est dans la légende (390 caractères en médiane). 4 des 7 posts les plus likés de la période sont des statiques, dont la mort de Warren Buffett (20 300) et le départ de Mbappé (20 300).
- Le carrousel fait aussi bien en médiane, mais il demande 10 fois plus de travail.
- **Le reel fait 3 fois moins.** Il ne perce qu'avec une scène virale (Trump qui appelle Jensen Huang sur scène : 18 500).

## 3. Les carrousels

**Longueur.** Ils font surtout 9 à 10 slides (51 carrousels), mais deux formats sortent du lot :
- les carrousels **très courts, de 3 slides** (une actu chaude en 3 images) : médiane **3 250** ;
- les carrousels **longs, de 12 slides** (une vraie enquête) : médiane **3 407**.

Les carrousels de 7 à 8 slides sont les plus faibles (~1 700).

**Les meilleurs carrousels** (likes) :
1. « Comment l'homme le plus riche d'Afrique est devenu encore plus riche », en 10 slides : 13 943
2. Les hommages après la mort de Warren Buffett, en 13 slides : 13 361
3. « Pourquoi Mark Zuckerberg est le seul CEO de la tech qui ne peut pas se faire virer ? On vous explique → », en 12 slides : 8 686
4. Nvidia vs GTA : le prix de l'action en 2013 et en 2026, en 8 slides : 7 980
4 bis. Les valeurs de la semaine (tops et flops en Bourse) : 6 321
5. Sam Altman et Emmanuel Macron, en 3 slides : 6 031
6. Anthropic : les grands gagnants de l'IPO, en 13 slides : 5 882
7. Les joueurs de rugby / foot les mieux payés : ~5 900
8. Le plan Lisnard à 200 milliards d'économies, « on vous explique » : 5 635 (et **242 commentaires**, le record : un sujet politique qui divise)

Les moins likés (~750) sont des sujets institutionnels sans visage connu (programme nucléaire, factures d'énergie, mobilisation des fonctionnaires).
**Ce qui compte, c'est le sujet et le visage connu, pas le type de carrousel.** Les classements, les explications et les récaps ont tous des médianes proches de 2 200 à 2 400.

**La couverture.** C'est une photo plein cadre de la personne (souvent deux visages côte à côte), avec un titre blanc au centre-bas, en question ou en affirmation forte. Elle se termine par « On vous explique → » en italique. Leur logo carré est en haut à droite.

**Les slides du milieu.** Trois mises en page tournent dans le même carrousel :
- **fond noir ou bleu nuit** avec le texte en haut, souvent posé sur une photo assombrie : ~45 % ;
- **photo plein cadre** avec du texte blanc par-dessus, une citation ou un gros chiffre : ~22 % ;
- **fond blanc** avec le texte en haut et la photo en bas (comme NBS) : ~20 %.

Les gros chiffres et les citations sont en **italique avec serif, en très grand** (« 100 000 », « Ce n'est pas un CEO, c'est un roi »). Le mot-marque AKTIONNAIRE est en bas au centre de chaque slide.

**Les intertitres.** Ils relancent la lecture, comme les questions de NBS. Les plus fréquents (en début de slide) :
« **Bref.** » (34, presque toujours l'avant-dernière slide), « **Un peu de recul.** » (23), « **Dans les faits** » (15), « Concrètement » (9), « Résultat » (9), « Problème » (9), « Dans le détail » (8), « Rappel » (8), « Flashback » (5), « Contexte » (5).
Ils ajoutent aussi des petites annotations manuscrites sur les photos (« Mark Zuckerberg, CEO de Meta ↓ »).

**La dernière slide.**

| Fin | Nombre | Likes médians |
|---|---|---|
| CTA **newsletter** (« Abonnez-vous à notre newsletter gratuite… lien en bio », avec un mockup de téléphone) | 16 | **2 862** |
| Dernière info ou slide « Bref. » | 75 | 2 430 |
| « Abonnez-vous à Aktionnaire pour ne rien rater » sur une photo | 54 | 2 130 |

**Le contenu sponsorisé** représente 21 carrousels sur 146 (14 %), marqués « Collaboration commerciale » : Odoo, Nalo, Corum, une série « La question du jour » avec un partenaire. Leur médiane est de **1 917**, soit -20 % par rapport aux autres. La pénalité est bien plus faible que chez NBS (-55 %), parce que la pub arrive après du contenu utile ou sous la forme d'une question au public.

## 4. Quand publier

- Les meilleurs créneaux sont **9 h-10 h** (~2 200 à 2 400) et **17 h** (~2 100). Le soir tard est rare mais fort.
- Le **creux est entre 12 h et 13 h** (~1 300).
- Les meilleurs jours sont le vendredi et le dimanche (~2 130). Le mercredi est le plus faible (1 532).

## 5. Ce qu'on en tire pour Order & Chaos

1. **Créer un format « carte d'actu » statique** : une photo plein cadre de la personne, un bandeau jaune « BREAKING » (à la place du rouge), un titre de 3 lignes et « Explications en légende ↓ ». On le publie dans l'heure sur les grosses actus avec un nom connu. C'est le meilleur rapport effort/likes chez Aktionnaire, et NBS fait la même observation (« L'économie US cartonne » : 2 600 likes).
2. **Garder les carrousels pour deux usages** : l'actu chaude en 3 slides, ou la grande explication en 10 à 12 slides. Éviter l'entre-deux de 7 à 8 slides.
3. **Le visage connu avant tout** : Nvidia/Huang, Buffett, Musk, Zuckerberg, Anthropic, les patrons français, le foot. Un sujet institutionnel sans visage fait 3 fois moins.
4. **La couverture** : photo plein cadre + question + « On vous explique → ». C'est la même règle que chez NBS.
5. **Ajouter nos intertitres** pour rythmer la lecture : « Bref. » en avant-dernière slide, « Un peu de recul. », « Dans les faits », « Concrètement », « Problème ».
6. **Varier les fonds** (noir, photo plein cadre, blanc) au lieu de garder la même mise en page sur tout le carrousel, et mettre les gros chiffres et citations en très grand.
7. **Notre CTA newsletter avec le téléphone est le bon choix** : c'est la fin qui marche le mieux chez eux.
8. **Les reels ne sont pas une priorité.**
9. **Le sponsorisé passe mieux s'il est déguisé en contenu utile** (une question du jour, un vrai sujet), avec la mention « Collaboration commerciale ».
10. **Publier vers 9 h-10 h ou 17 h**, pas à l'heure du déjeuner.
