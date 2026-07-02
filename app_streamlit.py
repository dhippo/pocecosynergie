"""BONUS (optionnel) — Application web « live » avec Streamlit.

Contrairement au script principal qui génère un fichier HTML, cette version
lance un vrai serveur web : on déplace le point, on clique, et les coordonnées
s'affichent en temps réel dans la page.

Installation puis lancement :
    pip install streamlit streamlit-folium
    streamlit run app_streamlit.py
"""
import streamlit as st
from streamlit_folium import st_folium

import carte_aura

st.set_page_config(page_title="Carte AURA — EcoSynergie", layout="wide")
st.title("🗺️ EcoSynergie — Auvergne-Rhône-Alpes")
st.caption(
    "Déplacez le point Python 🐍, zoomez, changez de fond de carte, "
    "cliquez n'importe où pour lire les coordonnées."
)

carte = carte_aura.construire_carte()
etat = st_folium(carte, use_container_width=True, height=650,
                 returned_objects=["last_clicked"])

if etat and etat.get("last_clicked"):
    point = etat["last_clicked"]
    st.success(f"Dernier point cliqué → {point['lat']:.5f}, {point['lng']:.5f}")
