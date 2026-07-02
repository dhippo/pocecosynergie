"""Données géographiques de la région Auvergne-Rhône-Alpes (AURA).

Regroupe les constantes réutilisées par la carte : emprise, centre, URL de la
frontière officielle et liste des préfectures des 12 départements.
"""

# Emprise (bounding box) approximative de la région : (latitude, longitude).
BBOX_SUD_OUEST = (44.10, 2.05)   # coin sud-ouest
BBOX_NORD_EST = (46.80, 7.20)    # coin nord-est

# Centre approximatif de la région (là où l'on pose le « point Python »).
CENTRE_REGION = (45.50, 4.60)

# Frontière officielle de la région au format GeoJSON (données libres).
# Source : projet france-geojson de Grégoire David (licence ouverte).
URL_GEOJSON_REGION = (
    "https://raw.githubusercontent.com/gregoiredavid/france-geojson/"
    "master/regions/auvergne-rhone-alpes/region-auvergne-rhone-alpes.geojson"
)

# Les 12 préfectures des 12 départements de la région Auvergne-Rhône-Alpes.
VILLES = [
    {"nom": "Lyon", "departement": "Rhône (69)", "lat": 45.7640, "lon": 4.8357,
     "prefecture_region": True},
    {"nom": "Clermont-Ferrand", "departement": "Puy-de-Dôme (63)", "lat": 45.7772, "lon": 3.0870},
    {"nom": "Grenoble", "departement": "Isère (38)", "lat": 45.1885, "lon": 5.7245},
    {"nom": "Saint-Étienne", "departement": "Loire (42)", "lat": 45.4397, "lon": 4.3872},
    {"nom": "Annecy", "departement": "Haute-Savoie (74)", "lat": 45.8992, "lon": 6.1294},
    {"nom": "Chambéry", "departement": "Savoie (73)", "lat": 45.5646, "lon": 5.9178},
    {"nom": "Valence", "departement": "Drôme (26)", "lat": 44.9334, "lon": 4.8924},
    {"nom": "Bourg-en-Bresse", "departement": "Ain (01)", "lat": 46.2057, "lon": 5.2258},
    {"nom": "Privas", "departement": "Ardèche (07)", "lat": 44.7348, "lon": 4.5992},
    {"nom": "Aurillac", "departement": "Cantal (15)", "lat": 44.9257, "lon": 2.4433},
    {"nom": "Le Puy-en-Velay", "departement": "Haute-Loire (43)", "lat": 45.0430, "lon": 3.8850},
    {"nom": "Moulins", "departement": "Allier (03)", "lat": 46.5657, "lon": 3.3320},
]
