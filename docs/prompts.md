## 1. Demander à l'IA de critiquer avant de produire

| Prompt | Pourquoi il est efficace | Résultat |
|---|---|---|
| « Quels points sont à préciser ? Je souhaiterai spécifier à une IA mon projet afon qu'elle le fasse » | Donne **l'objectif final** (spécifier pour une IA) avant de demander la critique : l'IA évalue le document selon ce qu'une IA de génération doit savoir | Liste priorisée des manques : contradictions, stack, modèle de données, UX, qualité |
| « Tu pars trop dans le détail je pense. Voici ma nouvelle version. Qu'est ce qu'il manque de primordial dans la conception ? » | Corrige le niveau de détail **et** relance l'audit sur la version à jour, avec le mot « primordial » qui force la hiérarchisation | 5 manques essentiels au lieu d'une liste exhaustive |
| « J'ai oublié ce que j'avais pris en compte ou pas par rapport à tes retours, reprenons où on s'était arrêtés » | Demande un **bilan de suivi** quand le fil devient long | Tableau « pris en compte / à corriger / toujours absent » |

## 2. Comprendre avant d'accepter (le « pourquoi »)

| Prompt | Pourquoi il est efficace | Résultat |
|---|---|---|
| « pourquooi utiliser SQLAlchemy 2.x), avec migrations Alembic » | Questionne un choix proposé par l'IA au lieu de le recopier | Problème résolu, alternatives, limites (SQLite) |
| « à quoi sert Alembic, pourquoi je devrais le remettre ? je ne souhaite pas détailler de fou non plus, juste choisir la structure et les points importants, l'IA pourra juger d'elle même le reste » | Pose la question **et** fixe le niveau de détail voulu | Décision éclairée : Alembic écarté, avec une consigne explicite « pas de migrations en V1 » |
| « une raison particulière de l'appeler seed/offers.json ? » | Interroge un détail de nommage | Explication de la convention, et conseil de structurer le fichier comme une vraie réponse d'API |
| « pourquoi pas juste supprimé ? » (à propos de `duplicate_of_id`) | Teste la justification d'un choix de modélisation | 4 raisons (réimport en boucle, cycle de vie, suivis, faux positifs) |
| « ingestion_run_id : import qui a créé l'offre (traçabilité) pour quoi faire » | Colle la ligne exacte du dictionnaire puis pose une question courte | Réponse honnête : champ facultatif → tu l'as retiré du schéma |
| « un critère peut être sur 1 ou + alertes ? pourquoi ? » | Vérifie la cohérence d'une cardinalité | Rappel 1-N vs N-N et règle d'intégrité |
| « le "doublon de" qui pointe vers offert lui-même il sert à quoi ? une offert même dubliquée a un id différent non ? » | Expose ta **compréhension actuelle** : l'IA peut corriger le bon malentendu | Explication de la relation réflexive avec un exemple à deux lignes |


## 3. Cadrer le périmètre et l'évolution

| Prompt | Pourquoi il est efficace | Résultat |
|---|---|---|
| « Si j'utilise, pour le moment, des données factices, ai-je besoin d'une bdd ? Si non, qu'est ce que je modifie pour préciser mes choix FUTURS de bdd mais que c'est pas ce qui va être mis en place pour cette v1 » | Sépare nettement **ce qui est fait maintenant** et **ce qui est prévu** ; met « FUTURS » en majuscules | Structure « V1 (à mettre en place) / Évolution future (à ne PAS implémenter) », réutilisée dans tout le document |
| « si j'utilise sqllite je dois choisir quoi ? » | Question ouverte sur les conséquences d'un choix | Liste des décisions induites (ORM, recherche, géolocalisation, WAL) |
| « comment je modifie ce texte pour que ça corresponde avec mes besoins » | Fournit le texte existant et demande une **adaptation**, pas une réécriture | Version alignée sur tes contraintes (interface, Meilisearch futur) |

## 4. Imposer un format précis

| Prompt | Pourquoi il est efficace | Résultat |
|---|---|---|
| « mets le moi sous la forme TABLE(type attribut1, type attribut2) » | Donne le **format exact** attendu | Schéma textuel réutilisable dans le rapport |
| « mets le moi sous forme de ligne type nom_attribut : description » | Idem, pour le dictionnaire de données | Liste uniforme, facile à coller |
| « Génère moi en un pour la partie 2 que je peux copier coller dans draw.io » | Précise l'**outil cible** et l'usage | Diagramme importable directement |
| « fais le moi en xml et surtout refais le en faisant un diagramme de ce style / Avec le user qui pointe vers l'app qui pointe vers la bdd etc » (avec image jointe) | Joint un **exemple visuel** et décrit en mots ce qu'il faut imiter | Diagramme de séquence reproduisant ton modèle |
| « ajoute les blocs blancs qui déterminent le début et la fin d'une action (positionné sur la grande ligne) » | Décrit un élément graphique précis sans connaître son nom (barres d'activation) | Barres d'activation sur les lignes de vie |
| « créé 3-4 adr en te basant sur ce modèle vu en cours ainsi que mes fonctionnalités ci-joint » + modèle collé | Fournit le **gabarit complet** et le nombre voulu | 4 ADR respectant ta structure |
| « Fais moi un tableau ave des backlog pour les fonctionnalités principales, secondaires et étendues en triant par must, sould, could, won't » | Donne les **axes de tri** et le référentiel (MoSCoW) | Backlog classé |
| « fais quelque chose de ce style » + fichier Excel du TD | Joint le **document de référence** plutôt que de décrire le format | Classeur reproduisant la matrice priorité × thème et les notes par story |


## 5. Recadrer l'IA quand elle dérive

| Prompt | Pourquoi il est efficace | Résultat |
|---|---|---|
| « tu vas trop dans le détail, je pense qu'un diagramme suffit » | Signale le défaut et propose la **forme** alternative | Réponses plus courtes, orientées schéma |
| « pourquoi t'as quand même mis les attributs ? » | Pointe l'écart avec la consigne initiale (« ne mets pas tous les attributs ») | L'IA reconnaît l'écart et refait un schéma avec les liens seuls |


## 6. Demander une partie rédigée pour le rapport

| Prompt | Pourquoi il est efficace | Résultat |
|---|---|---|
| « développe tout ça que je puisse l'ajouter à mon rapport » | Précise la **destination** du texte | Sections courtes avec justification « pourquoi ces choix » |
| « développe une partie sur la gestion des erreurs dans les retours des routes api et dans le code (catch/throw + dossier avec erreurs personnalisées etc + class qui catch toute les erreurs backend renvoyées et les gère à un seul endroit de manière centralisée (erreurs bdd, erreurs 404, erreurs 401, erreurs 500...)) » | Liste **les éléments attendus** entre parenthèses, avec des exemples de cas | Section complète : format unique, hiérarchie d'exceptions, gestionnaire central, erreurs BDD |
| « codes avec traduction côté frontend / en frontend il y aura une gestion des langues avec des variables gérées dans des fichiers de langues » | Répond à un choix proposé **et** donne la contrainte d'architecture | Format d'erreur basé sur des codes, vue-i18n |
| « écris une partie "langues" et précise qu'en v1 y a que le français mais qu'on pourra ajouter un fichier en.json pour mettre de l'anglais et qu'il y aura un selecteur de langue plus tard » | Donne le **contenu à inclure** en une phrase | Section « Langues » avec V1 / futur |


## 7. Générer le code à partir du cahier des charges

| Prompt | Pourquoi il est efficace | Résultat |
|---|---|---|
| « Génère moi le prototype v1 de l'application en fonction des spécifications de ce fichier » (avec le PDF joint) | Le **cahier des charges complet** devient la source de vérité : stack, ADR, schéma, routes, périmètre V1 et évolutions futures sont déjà décidés, la demande tient en une phrase | Prototype complet : backend FastAPI (SQLAlchemy, import, recherche, erreurs), frontend Vue, tests prioritaires, README. L'IA a précisé ce qui manquait et que le code n'était pas testé |
| « redonne moi toute les commandes pour lancer l'app » | Demande un **récapitulatif complet** après plusieurs modifications, avec chemins et ordre des étapes | Commandes adaptées à ton dossier Windows, avec ce qui n'est à faire qu'une fois |
| « ajoute ce qu'il faut + précise au tout début qu'il faut absolument lire le cahier-des-charges.pdf » (avec le README collé) | Colle le **fichier existant** et demande une modification ciblée, plus une consigne de placement précise (« au tout début ») | README complet, avec l'avertissement en tête, la structure du projet et la section données |


## 8. Cadrer l'architecture du code

| Prompt | Pourquoi il est efficace | Résultat |
|---|---|---|
| « Je veux que tu modifies l'application pour que ma partie backend soit organisée sous la forme route (fichier), Controller, Service, Repository afin de bien séparer chaque tâche. Hésites pas a créer un dossier qui contiendra les entités que tu pourras renvoyer dans les diverses catégories. Ces entités seront un reflet des tables de la base de données. De plus, au niveau des données, j'aimerai que tu aies un fichier dédié (sql) à la création des tables de la base ainsi qu'un dédié à l'ajout des fausses données. Enfin, la gestion/réception des erreurs doit se faire dans un fichier global. Dans le dossier qui contient ce fichier, tu pourras ajouter les erreurs personnalités de l'application s'il y en a (comme des erreurs créées avec un message spécifique comme OfferNotFoundError). » | Donne l'**architecture cible** couche par couche, **la raison** (« séparer chaque tâche »), un exemple de nom (`OfferNotFoundError`) et laisse l'IA libre sur le reste (« hésite pas à créer un dossier ») | Backend en couches, dossier `entities`, `schema.sql` et `seed.sql`, dossier `core/errors` avec exceptions et gestionnaire global |
| « Pour la partie frontend : organise toi de la manière suivante : un dossier pour le routeur, un dossier pour les composants, un dossier pour les vues, un dossier pour les utils (si besoin), un pour les services (authentification), un pour le css unique à chaque page (il y aura un css global aussi), et un pour les composants. Utilise la librairie bootstrap pour améliorer les pages frontend. » | Liste **les dossiers voulus** avec leur rôle, impose la **bibliothèque** (Bootstrap) et précise « si besoin » pour ne pas créer de dossiers inutiles | Frontend réorganisé (`router`, `views`, `components`, `services`, `utils`, CSS par page) avec Bootstrap |
| « Oui je souhaiterai un fichier qui spécifie chaque code d'erreur comme convenu. Donne moi juste les fichiers modifiés » | Renvoie à une **décision de la spécification** (« comme convenu ») et **limite la sortie** aux fichiers modifiés | `codes.py` et deux fichiers mis à jour, sans tout régénérer |

**Technique commune :** décrire la structure voulue et sa raison, puis laisser l'IA remplir. Demander « juste les fichiers modifiés » évite de retélécharger tout le projet.

## 9. Comprendre le code généré (audit)

| Prompt | Pourquoi il est efficace | Résultat |
|---|---|---|
| « C'est quoi tous les fichiers  __init__.py ? Je peux les supprimer ? » | Question + décision à prendre : l'IA répond **et** recommande | Rôle des fichiers, conseil de les garder (mypy, pytest), astuce pour les masquer |
| « Pourquoi mettre la gestion des erreurs dans cors/error ? » | Interroge un choix d'organisation, même avec une faute (« cors » pour « core ») | L'IA corrige le malentendu (core, pas CORS), justifie le dossier et **signale que `codes.py`, prévu dans la spécification, manquait** : cela a mené au prompt suivant |
| « que fait fake_data_adapter ? » | Question courte sur un fichier précis | Rôle de l'adaptateur : `fetch`, `convert`, rejets, `search_text`, `is_complete` |
| « est ce que dan le backend mes entités sont utilisées ? » | Demande une **vérification** du code, pas une explication | Tableau : trois entités (alertes) définies mais utilisées nulle part, avec le choix de les garder ou non |
| « Où est utilisée ma méthode "search" de like_search ? » | Demande de **traçage** : suivre un appel à travers les couches | Chemin complet route → controller → service → LikeSearch → repository, et rôle de `dependencies.py` |
| « 'est quoi seed.sql ? » | Question courte sur un fichier produit à ta demande | Rôle du fichier, moment d'exécution, pourquoi ne pas le modifier à la main |
| « C'est quoi la différence entre seed et fake_data ? » | Compare **deux éléments qui se ressemblent** | Tableau comparatif et mise en évidence d'une **redondance** des offres, avec la façon de la supprimer |
| « A quoi sert la catégorie utils en frontend et la partie services ? » | Demande la différence entre deux dossiers | Distinction nette : `services` parle à l'API, `utils` aide sans afficher ni appeler l'API |


## 10. Dépanner l'environnement

| Prompt | Pourquoi il est efficace | Résultat |
|---|---|---|
| Message d'erreur PowerShell collé tel quel + « pourtant je viens de l'installer » | Colle l'**erreur exacte** et précise ce qui a déjà été fait | Diagnostic (raccourci du Microsoft Store), puis `py -m venv` et réglage des alias |
| « si j'installe python 3.14.11 ça ira ? » | Question de compatibilité avec une **version précise** | L'IA a vérifié que cette version existe et que le projet demande 3.11 minimum |
| « maintenant si je veux juste lancer l'application après avoir tout fermé, je fais quoi ? » | Décrit le **cas d'usage réel** (relancer, pas réinstaller) | Deux terminaux, avec uniquement les commandes utiles |