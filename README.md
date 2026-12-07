# PyMoney — Simulateur de paiement et analyse de transactions

**PyMoney** est une application Python en ligne de commande permettant de gérer des comptes et opérations financières, d'exporter l'historique des transactions, d'analyser les données avec `pandas` et `matplotlib`, de détecter des opérations atypiques (`fraude.py`) et de générer des rapports (`rapport.py`).

## Dépendances et environnement

Le projet utilise **Python >= 3.10** et **`uv`** pour la gestion de l'environnement virtuel et des dépendances :

* **Outil d'environnement et de paquets :** `uv` (`pyproject.toml` et `uv.lock`).
* **Bibliothèques Python principales :**
  * `pandas` : chargement, nettoyage (`to_datetime`, `to_numeric`, gestion des valeurs manquantes/corrompues), calculs statistiques et génération de graphiques.
  * `matplotlib` : rendu et sauvegarde des graphiques PNG générés par `pandas`.
  * Modules de la bibliothèque standard Python : `os`, `json`, etc. (selon les besoins des modules).

### Installation et synchronisation

1. Installer les dépendances dans l'environnement virtuel géré par `uv` :
   ```Terminal de vs code `` on tape cette commande après avoir finir d'ecris du code dans tout les fichiers 
   ``uv sync`` cette commande permet de faire une synchronisation 
2. fait un`` uv lock ``sur le terminal  pour mettre à jours notre pyproject.toml 
apres modification et aussi que le fichier uv aussi se met à jour aussi

### Fonctionnalité de chaque fichier 

1. ``main.py`` : point d'entrée principal de l'application ; affiche le menu interactif (les 8 menu) , orchestre les actions et gère les erreurs de saisie ou d'exécution via try / except.
2. ``config.py`` : centralise les constantes, seuils et paramètres de configuration du projet.(les montant,solde max ,le taux de transfére et aussi un liste de retrait  )
3. ``donnees.py ``: gère la structure et l'accès aux données de comptes, titulaires et historiques de transactions.
4. ``operation.py ``: contient la logique métier des opérations (dépôts, retraits, transferts, vérifications de règles) et lève des exceptions (try) en cas de règle non respectée. Elle contient des accés bloquer lorsque l'utilisation tape numéro non valider alors l'accès à l'application est bloqué
5. ``stockage.py`` : gère la lecture, la sauvegarde et l'export des données (notamment JSON et CSV), avec gestion des exceptions liées aux fichiers (try / except).
6. ``analyse.py`` : charge les transactions (JSON / CSV), nettoie les colonnes (date, montant, frais, type), calcule les statistiques globales et par compte, et produit les graphiques PNG (repartition_types.png, activite_horaire.png, volume_temps.png, graphique_alertes.png).
7. ``fraude.py ``: identifie les transactions suspectes ou atypiques selon les critères définis.
8. `` rapport.py ``: met en forme et affiche les rapports d'analyse et de synthèse.
9. ``generateur.py`` : génère des données de test ou de simulation pour alimenter le projet.
10. ``pyproject.toml & uv.lock`` : définissent les métadonnées du projet, les dépendances et leurs versions exactes.

###   PRESENTATION ET REPARTITIONS DES BINOME 

1. PRESENTATION  des binome 

1- BOURAIMA  Koudoussiayath Atinouke 
2-BAWA Iziyath Arike

2. Repartitions des taches entre les binomes 

1- BAWA Arike a faire comme taches
le fichier main.py , donnees.py, config.py,rapport.py, generateur.py
2- Atinouke a créer comme fichier 
le fichier operation.py,fraude.py,analyse.py,pyproject.toml 
mais il ya certaines fichier qu'on l'a fait ensemble par exemple les fichier analyse.py ,main.py, generateur.py 

### Comment lancer l'application (le projet)

Tout d'abord aller sur le terminal de vs code 
1. Tape d'abord comme commande ``uv sync ``pour faire la syndronisation 

2. Et maintenant taper la commande ``uv run main.py ``
 Le déroulement se fait en deux temps :

Connexion : Le programme demande d'entrer un numéro de compte. Tu peux ouvrir le fichier donnees.py, copier l'un des numéros de compte disponibles, puis le coller dans le terminal et valider.

Menu principal : Une fois connecté, le menu s'affiche avec les options suivantes :

 1. Solde : affiche le solde actuel du compte.

 2. Dépôt : demande un montant entier, exécute le dépôt et sauvegarde les données si l'opération réussit.

 3. Retrait : demande un montant entier, vérifie les règles métier (solde, plafond, etc.), effectue le retrait et sauvegarde en cas de succès.

 4. Transfert : demande le numéro du destinataire et le montant à transférer, exécute le transfert et sauvegarde si l'opération réussit.

 5. Historique : affiche l'historique des transactions du compte connecté.

 6. Exporter en CSV : demande le nom ou le chemin du fichier CSV (ex. historique.csv ou historique-0166544433.csv) et exporte l'historique du compte.

 7. Rapport d'analyse global : charge les transactions, calcule les statistiques globales et met à jour les graphiques PNG.

 8. Mes statistiques (Export CSV + Stats du compte) : exporte l'historique du compte courant vers un fichier CSV (nom par défaut historique_<numero>.csv), puis affiche les statistiques propres à ce compte.

 0. Quitter : effectue une dernière sauvegarde des données et ferme l'application.

3. comment fonnctionne ces menue

Pour vérifier l'ensemble du cycle fonctionnel depuis le menu principal :

Dépôt (option 2) : saisir un montant valide et vérifier que le solde augmente et que la sauvegarde s'effectue.

Retrait (option 3) : saisir un montant de retrait valide et vérifier la mise à jour du solde (ou le message d'erreur si une règle est dépassée).

Transfert (option 4) : saisir un numéro de destinataire et un montant, puis vérifier la mise à jour du solde et l'enregistrement de l'opération.
Historique (option 5) : montre l'historique de tout ce qu'on a fait comme transaction
Apres on entre l'option 0 pour quitter afin de générer automatiquement le ``fichier compte.json`` où les transactions ,les depots etc sont sauvegarder .

4. Apres tout ça on ratape la commande uv run main.py pour aller dans les autres menues afin de générer les fichier csv et entrer le menu 7 qui va géner les images en graphe.png 

5. Apres tout ça entrez 0 pour quitter et taper la commande uv run rapport.py .Cette commande permet d'afficher des images graphique comme activité_horaire.png,graphique_alertes.png,repartition_types.png et aussi elle genére un fichier d'alertes.csv 