"""POC — Carte interactive de la région Auvergne-Rhône-Alpes (style Google Plans).

Génère un fichier HTML autonome (``carte_aura.html``) que l'on ouvre dans
n'importe quel navigateur :

  * on s'y déplace (pan) et on zoome à la souris, comme sur Google Maps ;
  * plusieurs fonds de carte sont disponibles (plan, satellite, Google...) ;
  * un marqueur « point Python » 🐍 est **déplaçable** à la souris ;
  * barre de recherche, plein écran, mini-carte, position du curseur, etc.

Dépendances : ``folium`` (et ``requests`` en option, pour la vraie frontière).
    pip install -r requirements.txt

Lancement :
    python carte_aura.py
    # → génère carte_aura.html puis l'ouvre dans le navigateur
"""
from __future__ import annotations

import argparse
import json
import webbrowser
from pathlib import Path

import folium
from folium.plugins import (
    Fullscreen,
    Geocoder,
    LocateControl,
    MeasureControl,
    MiniMap,
    MousePosition,
)

import donnees_aura as d

ICI = Path(__file__).resolve().parent
# Le site déployable : un HTML statique autonome dans public/ (racine web nginx).
FICHIER_HTML = ICI / "public" / "index.html"
CACHE_GEOJSON = ICI / "region-aura.geojson"

VERT = "#1a7f37"        # couleur d'accent EcoSynergie
VERT_CLAIR = "#2ea043"

# Types d'objets GeoJSON acceptés (RFC 7946).
_TYPES_GEOJSON = {
    "FeatureCollection", "Feature", "GeometryCollection", "Point",
    "MultiPoint", "LineString", "MultiLineString", "Polygon", "MultiPolygon",
}


def _est_geojson(objet) -> bool:
    """Vrai si l'objet ressemble à un GeoJSON exploitable par folium."""
    return isinstance(objet, dict) and objet.get("type") in _TYPES_GEOJSON


def charger_frontiere_region():
    """Retourne le GeoJSON de la frontière de la région, ou ``None``.

    Stratégie (tolérante au hors-ligne ET aux réponses malformées) :
      1. cache local s'il existe et qu'il est un GeoJSON valide ;
      2. téléchargement via ``requests``, validé, puis mis en cache ;
      3. ``None`` → la carte se rabat sur un simple rectangle d'emprise.

    La validation de forme évite qu'un 200 au contenu inattendu (fichier
    amont déplacé, enveloppe d'erreur JSON d'un proxy…) ne soit mis en cache
    puis passé à ``folium.GeoJson``, ce qui ferait planter toute la carte.
    """
    if CACHE_GEOJSON.exists():
        try:
            cache = json.loads(CACHE_GEOJSON.read_text(encoding="utf-8"))
            if _est_geojson(cache):
                return cache
        except (json.JSONDecodeError, OSError):
            pass  # cache corrompu → on retente le téléchargement

    try:
        import requests
    except ImportError:
        return None

    try:
        reponse = requests.get(d.URL_GEOJSON_REGION, timeout=10)
        reponse.raise_for_status()
        geojson = reponse.json()
    except Exception:  # réseau coupé, DNS, timeout, JSON invalide...
        return None

    if not _est_geojson(geojson):
        return None  # HTTP 200 mais contenu inattendu → repli rectangle

    try:
        CACHE_GEOJSON.write_text(json.dumps(geojson), encoding="utf-8")
    except OSError:
        pass  # pas grave si l'on ne peut pas écrire le cache
    return geojson


def _ajouter_fonds_de_carte(carte: folium.Map) -> None:
    """Ajoute les différents fonds de carte (le premier est celui affiché)."""
    # Fond « plan » clair et lisible, très proche du rendu Google Plans.
    folium.TileLayer(
        tiles="https://{s}.basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}{r}.png",
        attr="© OpenStreetMap © CARTO",
        name="Plan",
        max_zoom=20,
    ).add_to(carte)

    folium.TileLayer("OpenStreetMap", name="OpenStreetMap").add_to(carte)
    folium.TileLayer("CartoDB positron", name="Plan épuré").add_to(carte)

    # Vue satellite (source Esri, libre d'usage).
    folium.TileLayer(
        tiles="https://server.arcgisonline.com/ArcGIS/rest/services/"
        "World_Imagery/MapServer/tile/{z}/{y}/{x}",
        attr="© Esri, Maxar, Earthstar Geographics",
        name="Satellite",
        max_zoom=19,
    ).add_to(carte)

    # Fonds Google (tuiles non officielles — pour la démo / POC uniquement).
    folium.TileLayer(
        tiles="https://mt1.google.com/vt/lyrs=m&x={x}&y={y}&z={z}",
        attr="© Google",
        name="Google Plans",
        max_zoom=20,
    ).add_to(carte)
    folium.TileLayer(
        tiles="https://mt1.google.com/vt/lyrs=s&x={x}&y={y}&z={z}",
        attr="© Google",
        name="Google Satellite",
        max_zoom=20,
    ).add_to(carte)


def _ajouter_rectangle_emprise(carte: folium.Map) -> None:
    """Repli : trace un simple rectangle sur l'emprise de la région."""
    folium.Rectangle(
        bounds=[list(d.BBOX_SUD_OUEST), list(d.BBOX_NORD_EST)],
        color=VERT,
        weight=2,
        fill=True,
        fill_opacity=0.04,
        popup="Emprise approximative d'Auvergne-Rhône-Alpes",
    ).add_to(carte)


def _ajouter_frontiere(carte: folium.Map) -> None:
    """Trace le contour de la région (GeoJSON réel, sinon rectangle d'emprise)."""
    frontiere = charger_frontiere_region()
    if frontiere is not None:
        try:
            folium.GeoJson(
                frontiere,
                name="Contour Auvergne-Rhône-Alpes",
                style_function=lambda _f: {
                    "color": VERT,
                    "weight": 2.5,
                    "fillColor": VERT_CLAIR,
                    "fillOpacity": 0.06,
                },
                highlight_function=lambda _f: {"fillOpacity": 0.15, "weight": 3},
                tooltip="Région Auvergne-Rhône-Alpes",
            ).add_to(carte)
            return
        except Exception:
            pass  # GeoJSON inexploitable → on retombe sur le rectangle
    _ajouter_rectangle_emprise(carte)


def _ajouter_villes(carte: folium.Map) -> None:
    """Pose un point sur chaque préfecture de département."""
    groupe = folium.FeatureGroup(name="Préfectures (12)", show=True)
    for ville in d.VILLES:
        prefecture_region = ville.get("prefecture_region", False)
        contenu = f"<b>{ville['nom']}</b><br>{ville['departement']}"
        if prefecture_region:
            contenu += "<br><i>Préfecture de région</i>"
        folium.CircleMarker(
            location=(ville["lat"], ville["lon"]),
            radius=9 if prefecture_region else 6,
            color=VERT,
            weight=2,
            fill=True,
            fill_color=VERT_CLAIR,
            fill_opacity=0.9,
            tooltip=ville["nom"],
            popup=folium.Popup(contenu, max_width=250),
        ).add_to(groupe)
    groupe.add_to(carte)


def _ajouter_point_python(carte: folium.Map) -> None:
    """Ajoute le fameux « point Python » : un marqueur déplaçable à la souris.

    Un panneau en bas de carte affiche en permanence ses coordonnées, mises à
    jour en direct à chaque lâcher (événement Leaflet ``dragend``).
    """
    lat0, lon0 = d.CENTRE_REGION
    point = folium.Marker(
        location=[lat0, lon0],
        draggable=True,
        tooltip="Point Python 🐍 — glissez-moi !",
        popup=folium.Popup(
            "<b>Point Python 🐍</b><br>"
            "Marqueur déplaçable : glissez-le, sa position s'affiche en bas.",
            max_width=250,
        ),
        icon=folium.Icon(color="green", icon="leaf", prefix="fa"),
    )
    point.add_to(carte)

    # Panneau flottant affichant la position courante du point.
    panneau = f"""
    <div id="coord-point" style="position: fixed; bottom: 18px; left: 50%;
         transform: translateX(-50%); z-index: 9999; background: {VERT};
         color: white; padding: 8px 16px; border-radius: 10px;
         box-shadow: 0 2px 10px rgba(0,0,0,0.25); pointer-events: none;
         font-family: system-ui, -apple-system, sans-serif; font-size: 14px;">
      🐍 Point Python : {lat0:.5f}, {lon0:.5f}
    </div>"""
    carte.get_root().html.add_child(folium.Element(panneau))

    # Au lâcher du marqueur : on met à jour le panneau ET le popup.
    # Enveloppé dans l'événement 'load' pour ne dépendre d'aucun ordre de rendu.
    script = f"""
    window.addEventListener('load', function () {{
      var marqueur = {point.get_name()};
      marqueur.on('dragend', function (e) {{
        var p = e.target.getLatLng();
        var txt = p.lat.toFixed(5) + ', ' + p.lng.toFixed(5);
        var boite = document.getElementById('coord-point');
        if (boite) {{ boite.innerHTML = '🐍 Point Python : ' + txt; }}
        marqueur.setPopupContent('<b>Point Python 🐍</b><br>Position : ' + txt);
      }});
    }});
    """
    carte.get_root().script.add_child(folium.Element(script))


def _ajouter_controles(carte: folium.Map) -> None:
    """Ajoute les contrôles interactifs qui donnent le « feeling » Google Maps."""
    Fullscreen(position="topleft", title="Plein écran",
               title_cancel="Quitter le plein écran").add_to(carte)
    Geocoder(position="topleft", collapsed=True, add_marker=True).add_to(carte)
    LocateControl(position="topleft").add_to(carte)
    MeasureControl(position="topright", primary_length_unit="kilometers",
                   primary_area_unit="hectares").add_to(carte)
    MiniMap(toggle_display=True, position="bottomright").add_to(carte)
    MousePosition(position="bottomleft", prefix="Lat, Lon :", num_digits=5).add_to(carte)


def _ajouter_titre(carte: folium.Map) -> None:
    """Bandeau titre flottant en haut de la carte.

    ``pointer-events: none`` garantit que le bandeau ne bloque jamais les
    clics vers les contrôles (plein écran, recherche…) même s'il les recouvre
    sur un écran étroit ; une media-query le réduit sur mobile.
    """
    titre = f"""
    <style>
      #bandeau-titre {{
        position: fixed; top: 12px; left: 50%; transform: translateX(-50%);
        z-index: 9999; background: rgba(255,255,255,0.92); padding: 8px 18px;
        border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.2);
        font-family: system-ui, -apple-system, sans-serif; font-weight: 600;
        color: {VERT}; font-size: 15px; white-space: nowrap;
        pointer-events: none;
      }}
      @media (max-width: 640px) {{
        #bandeau-titre {{ font-size: 12px; padding: 5px 10px; top: 6px; }}
      }}
    </style>
    <div id="bandeau-titre">🗺️ EcoSynergie — Auvergne-Rhône-Alpes</div>"""
    carte.get_root().html.add_child(folium.Element(titre))


def construire_carte() -> folium.Map:
    """Construit et retourne la carte folium complète."""
    carte = folium.Map(
        location=list(d.CENTRE_REGION),
        zoom_start=8,
        tiles=None,            # on gère nos propres fonds de carte
        control_scale=True,    # échelle métrique en bas à gauche
    )

    _ajouter_fonds_de_carte(carte)
    _ajouter_frontiere(carte)
    _ajouter_villes(carte)
    _ajouter_point_python(carte)
    _ajouter_controles(carte)
    _ajouter_titre(carte)

    # Cadre la vue sur l'ensemble de la région au chargement.
    carte.fit_bounds([list(d.BBOX_SUD_OUEST), list(d.BBOX_NORD_EST)])

    # Sélecteur de couches (fonds de carte + calques), déployé par défaut.
    folium.LayerControl(collapsed=False).add_to(carte)
    return carte


def main(argv=None) -> None:
    parseur = argparse.ArgumentParser(
        description="Génère la carte interactive Auvergne-Rhône-Alpes (HTML).")
    parseur.add_argument(
        "-o", "--output", default=str(FICHIER_HTML),
        help="Chemin du fichier HTML à générer (défaut : carte_aura.html).")
    parseur.add_argument(
        "--no-open", action="store_true",
        help="Ne pas ouvrir le navigateur — mode serveur / build / CI.")
    args = parseur.parse_args(argv)

    sortie = Path(args.output)
    sortie.parent.mkdir(parents=True, exist_ok=True)  # crée le dossier au besoin

    carte = construire_carte()
    carte.save(str(sortie))
    print(f"✅ Carte générée : {sortie}")

    if not args.no_open:
        print("   Ouverture dans le navigateur…")
        try:
            webbrowser.open(sortie.resolve().as_uri())
        except Exception:
            print("   (Ouverture auto impossible — ouvrez le fichier à la main.)")


if __name__ == "__main__":
    main()
