# POC — Carte interactive Auvergne-Rhône-Alpes 🗺️

Petit **proof of concept** en Python : générer une carte interactive **style
Google Maps** centrée sur la région **Auvergne-Rhône-Alpes**, dans laquelle on
se déplace (pan/zoom) et où l'on pose un **« point Python » 🐍 déplaçable**.

La carte s'appuie sur [**folium**](https://python-visualization.github.io/folium/)
(qui utilise [Leaflet.js](https://leafletjs.com/) sous le capot) et produit un
**fichier HTML autonome** ouvrable dans n'importe quel navigateur — aucun
serveur à faire tourner.

---

## 🚀 Installation & lancement

```bash
cd poc-carte-ecosynergie

# 1. (recommandé) un environnement virtuel
python3 -m venv .venv && source .venv/bin/activate

# 2. dépendances
pip install -r requirements.txt

# 3. générer la carte (crée public/index.html et l'ouvre dans le navigateur)
python carte_aura.py
```

> Sans environnement virtuel, `pip install folium requests` suffit.

---

## ✨ Ce que fait le POC

- 🖱️ **Navigation Google-Maps-like** : déplacement à la souris, zoom molette.
- 🐍 **Point Python déplaçable** : un marqueur que l'on attrape et glisse ; son
  popup l'explique.
- 🗺️ **6 fonds de carte** au choix (sélecteur en haut à droite) : *Plan*,
  *OpenStreetMap*, *Plan épuré*, *Satellite* (Esri), *Google Plans*,
  *Google Satellite*.
- 🟢 **Contour officiel de la région** (GeoJSON réel, téléchargé et mis en cache ;
  repli automatique sur un rectangle si hors-ligne).
- 📍 **Les 12 préfectures** de département (Lyon, Grenoble, Clermont-Ferrand…).
- 🔎 **Barre de recherche** d'adresse, **plein écran**, **mini-carte**,
  **ma position**, **outil de mesure** de distances, **affichage lat/lon** du
  curseur et **échelle** métrique.

---

## 📁 Structure

| Fichier | Rôle |
|---|---|
| `carte_aura.py` | Script principal — construit la carte et génère `public/index.html`. |
| `donnees_aura.py` | Données de la région (emprise, centre, villes, URL du contour). |
| `public/index.html` | **Le site déployable** : HTML statique autonome (à ouvrir ou servir). |
| `DEPLOY.md` | Procédure de mise en ligne (site statique + nginx + sous-domaine). |
| `app_streamlit.py` | **Bonus optionnel** — version web « live » (voir plus bas). |
| `requirements.txt` | Dépendances. |

---

## 🎛️ Personnalisation rapide

- **Déplacer le point de départ** : modifier `CENTRE_REGION` dans
  `donnees_aura.py`.
- **Ajouter des lieux** : compléter la liste `VILLES` (nom, `lat`, `lon`).
  On peut y injecter n'importe quels points métier EcoSynergie (sites,
  partenaires, capteurs…).
- **Changer le fond par défaut** : c'est le **premier** `TileLayer` ajouté dans
  `_ajouter_fonds_de_carte()`.

---

## 🌐 Bonus — application web « live » (Streamlit)

Pour une carte servie par un vrai serveur, avec lecture des coordonnées en
temps réel :

```bash
pip install streamlit streamlit-folium
streamlit run app_streamlit.py
```

---

## 🚀 Mise en ligne

Le POC se déploie **comme un site HTML statique** : le Python ne tourne pas sur
le serveur, il sert seulement à générer `public/index.html` (fichier autonome).
On sert le dossier `public/` avec nginx sur un sous-domaine — voir
**[`DEPLOY.md`](DEPLOY.md)** pour la procédure complète (vhost + HTTPS).

---

## ℹ️ Notes

- Les tuiles **Google** utilisées ici sont **non officielles** et ne sont là que
  pour la démonstration. Pour un usage en production, privilégier
  [OpenStreetMap](https://www.openstreetmap.org/copyright), les fonds
  [CARTO](https://carto.com/) / [Esri](https://www.esri.com/) (déjà présents),
  ou l'[API Google Maps Platform](https://developers.google.com/maps) officielle
  avec une clé.
- Barre de recherche et « ma position » nécessitent une connexion Internet côté
  navigateur (services Nominatim / géolocalisation).
- Données du contour : projet libre
  [france-geojson](https://github.com/gregoiredavid/france-geojson).
