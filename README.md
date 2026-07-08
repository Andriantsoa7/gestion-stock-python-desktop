# Application de gestion de stock

## Téléchargement

La dernière version de l'application Windows est disponible dans la section Releases.

Télécharger :

- Gestion Stock Python v1.0.0
- gestion-stock.exe

Aucune installation de Python n'est nécessaire pour utiliser l'exécutable.

## Version

Version actuelle : v1.0.0

Première version stable de l'application desktop.



## Images

=>├──Images Screenshots

## Présentation

Cette application desktop permet de gérer simplement un stock de produits à partir d’une interface graphique en Python.

Elle couvre les opérations principales d’un petit système de gestion de stock :

- ajout, modification et suppression de produits
- enregistrement des entrées de stock
- enregistrement des sorties de stock
- consultation de l’état actuel du stock
- suivi des mouvements par produit
- visualisation graphique des stocks
- génération d’un rapport PDF de l’état du stock

L’application enregistre ses données dans une base SQLite locale.

## Fonctionnalités

- gestion complète des produits
- contrôle du stock disponible avant une sortie
- historique des entrées et des sorties
- recherche de produits par numéro ou désignation
- tableau de consultation du stock
- graphique des quantités en stock
- export PDF du récapitulatif
- interface desktop construite avec CustomTkinter

## Technologies utilisées

- Python
- CustomTkinter
- Tkinter
- SQLite
- Matplotlib
- fpdf2

## Structure du projet

├──src/
│        ├── app.py : interface graphique principale
│        ├── database.py : gestion de la base SQLite
│        ├── gestion_stock.py : logique métier
│        ├── requirements.txt : dépendances Python
│        ├── run_app.bat : lancement rapide sous Windows
│        └── paths.py : gestion des chemins

├──Images Screenshot/

## Installation et lancement

### 1. Cloner ou télécharger le projet

Récupérez le projet sur votre machine puis ouvrez le dossier dans VS Code ou dans un terminal.

### 2. Créer un environnement virtuel

Sous Windows :

```bash
python -m venv .venv
.venv\Scripts\activate
```

### 3. Installer les dépendances

```bash
pip install -r requirements.txt
```

### 4. Lancer l’application

```bash
python app.py
```

Sous Windows, vous pouvez aussi double-cliquer sur `run_app.bat`.

## Données et fichiers générés

L’application crée automatiquement :

- un dossier `data/` pour la base SQLite
- un dossier `rapports/` pour les PDF générés

Ces dossiers sont ignorés par Git afin de ne pas mélanger les données d’utilisation avec le code source.

## Comportement métier important

- une sortie ne peut pas dépasser le stock disponible
- un produit lié à des mouvements de stock ne peut pas être supprimé
- les quantités doivent être des nombres entiers valides
- le PDF est généré localement dans le dossier `rapports/`

## Points techniques réalisés

- meilleure organisation des chemins de fichiers
- base de données stockée proprement dans un dossier dédié
- validation renforcée des quantités et des champs
- meilleure protection contre les suppressions incohérentes
- ajout d’un fichier de dépendances et d’un `.gitignore`
- préparation plus propre pour GitHub et pour un futur build

## Améliorations possibles

- ajout d’une authentification utilisateur
- export Excel ou CSV
- filtres avancés sur les mouvements
- statistiques plus détaillées
- alertes de stock faible
- packaging en exécutable avec installateur
