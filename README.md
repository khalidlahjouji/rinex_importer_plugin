# RINEX To SHP

Extension QGIS qui parcourt récursivement un dossier de fichiers RINEX, lit les
coordonnées approximatives de station dans leur en-tête et ajoute les stations
trouvées au projet sous forme de points.

> Malgré son nom, l’extension ne crée pas actuellement de fichier Shapefile :
> elle produit une couche mémoire temporaire dans QGIS.

## Fonctionnalités

- Sélection d’un dossier racine et recherche récursive de fichiers portant les
  extensions `.obs`, `.rnx`, `.24o`, `.25o` ou `.26o` (sans distinction de
  majuscules/minuscules).
- Lecture des informations suivantes dans l’en-tête RINEX :
  - nom du fichier et nom de station (`MARKER NAME`) ;
  - hauteur d’antenne (`ANTENNA: DELTA H/E/N`) ;
  - coordonnées géocentriques approximatives X, Y, Z (`APPROX POSITION XYZ`).
- Conversion des coordonnées ECEF en latitude, longitude et hauteur
  ellipsoïdale, puis création d’un point en EPSG:4326.
- Affichage d’un journal et d’une barre de progression pendant le traitement.

Les fichiers dont l’en-tête ne contient pas de coordonnées XYZ sont ignorés.
Les attributs sont ajoutés à la couche mémoire `Import_RINEX_Khalid` : fichier,
station, hauteur d’antenne, latitude, longitude, hauteur ellipsoïdale et
coordonnées X/Y/Z ECEF.

## Prérequis

- QGIS 3.0 ou version ultérieure.
- Un fichier RINEX contenant un en-tête avec le champ `APPROX POSITION XYZ`.

L’extension utilise les bibliothèques Python et les API QGIS fournies avec QGIS ;
aucune dépendance Python externe n’est requise.

## Installation

### Depuis un ZIP

1. Placez les fichiers de l’extension (`__init__.py`, `metadata.txt`,
   `rinex_importer.py` et le dossier `icons`) à la racine d’un dossier nommé,
   par exemple, `rinex_importer_plugin`.
2. Compressez ce dossier en ZIP.
3. Dans QGIS, ouvrez **Extensions > Installer/Gérer les extensions…**.
4. Choisissez **Installer depuis un ZIP**, sélectionnez l’archive, puis
   confirmez l’installation.
5. Si nécessaire, activez **RINEX To SHP** dans l’onglet **Installées**.

### Installation manuelle

Copiez le dossier de l’extension dans le répertoire `python/plugins` du profil
utilisateur QGIS, puis activez **RINEX To SHP** dans
**Extensions > Installer/Gérer les extensions…**. Le chemin du profil varie
selon le système ; il est accessible depuis les options du profil QGIS.

## Utilisation

1. Cliquez sur l’icône ou l’entrée **RINEX Importer Pro** dans la barre
   d’outils des extensions.
2. Cliquez sur **Parcourir…** et choisissez le dossier racine à analyser.
3. Cliquez sur **Importer dans QGIS**.
4. Consultez le journal pour connaître les fichiers importés ou ignorés.

Les points sont ajoutés au projet QGIS dans une couche mémoire. Pour conserver
les résultats, faites un clic droit sur la couche et choisissez
**Exporter > Sauvegarder les entités sous…**, puis sélectionnez le format de
sortie souhaité (par exemple ESRI Shapefile ou GeoPackage).

## Limites

- Seules les extensions listées ci-dessus sont recherchées.
- Le traitement s’appuie sur les champs d’en-tête indiqués ; il n’analyse pas
  les observations GNSS ni les mesures de phase ou de code.
- La hauteur enregistrée est calculée à partir des coordonnées XYZ et
  correspond à une hauteur ellipsoïdale, pas nécessairement à une altitude
  orthométrique.
- Une nouvelle exécution crée une nouvelle couche mémoire ; elle ne met pas à
  jour une couche précédente.

## Métadonnées

- **Nom :** RINEX To SHP
- **Auteur :** Khalid Lahjouji
- **Version :** 1.0
- **Catégorie :** Vector
