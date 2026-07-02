# Déploiement — Carte Auvergne-Rhône-Alpes (site statique)

> **Pour l'agent de déploiement.** ⚠️ Ce projet se déploie **exactement comme un
> site HTML statique classique**. Le code Python ne tourne **pas** sur le
> serveur : le fichier **`public/index.html`** est déjà généré, autonome, et
> prêt à servir (Leaflet + tuiles chargés depuis des CDN HTTPS par le
> navigateur du visiteur).
>
> **Racine web à servir : le dossier `public/`.** Rien d'autre à installer.

Cible : **`ecosynergie.dhippo.fr`** (DNS déjà configuré sur OVH → IP du VPS).

---

## Déploiement (comme les autres sites HTML)

```bash
# 1. Récupérer le code (ou 'git pull' si déjà cloné)
git clone https://github.com/<UTILISATEUR>/<REPO>.git /var/www/ecosynergie
cd /var/www/ecosynergie
```

La racine web est **`/var/www/ecosynergie/public`** (contient `index.html`).

### Vhost nginx (adapter à ton gabarit habituel)

```nginx
server {
    listen 80;
    server_name ecosynergie.dhippo.fr;

    root /var/www/ecosynergie/public;
    index index.html;

    location / {
        try_files $uri $uri/ =404;
    }
}
```

```bash
# Activer + recharger
nginx -t && systemctl reload nginx

# HTTPS (Let's Encrypt) — le DNS pointe déjà sur le VPS
certbot --nginx -d ecosynergie.dhippo.fr
```

Vérification :

```bash
curl -fsS https://ecosynergie.dhippo.fr | grep -q "EcoSynergie" && echo "OK : carte en ligne"
```

---

## Mettre à jour après un nouveau push GitHub

```bash
cd /var/www/ecosynergie && git pull
```

`public/index.html` étant versionné, un simple `git pull` suffit — aucune
reconstruction nécessaire.

---

## (Optionnel) Régénérer la carte depuis le Python

Utile seulement si l'on modifie les données/le style (`carte_aura.py`,
`donnees_aura.py`). À faire une fois, puis commiter le `public/index.html`
régénéré :

```bash
pip install -r requirements.txt
python carte_aura.py --no-open --output public/index.html
```

---

## Notes

- **Aucun runtime Python, port applicatif, ni process permanent** : c'est du
  fichier statique. Pas de systemd, pas de reverse proxy applicatif.
- Le site a besoin d'Internet **côté visiteur** (CDN Leaflet + tuiles), pas
  côté serveur.
- Les tuiles « Google » incluses sont non officielles (usage démo/POC).
