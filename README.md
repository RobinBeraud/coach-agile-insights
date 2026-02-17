# Coach-Agile (MVP)
Une application web (FastAPI + SQLite + HTMX) pour faciliter des sessions de questions puissantes (Scrum Master / Coach Agile).

## Fonctionnalités (MVP)
- Créer une session (nom, catégories de questions)
- Partager un lien participants
- Tirer une question aléatoire (facilitateur)
- Collecter des réponses anonymes
- Page "Insights" (liste + export CSV)

## Stack
- FastAPI (Python)
- SQLModel (SQLite)
- Jinja2 templates
- HTMX pour interactions sans SPA
- Tailwind via CDN

## Lancer en local
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```
Puis ouvrir http://127.0.0.1:8000

## Déploiement sur un serveur (ex: coach-agile.com)
### Option A — Docker (recommandée)
1) Sur ton serveur:
```bash
git clone <ton-repo> coach-agile
cd coach-agile
docker build -t coach-agile:latest .
docker run -d --name coach-agile -p 8000:8000 -v $(pwd)/data:/app/data coach-agile:latest
```

2) Reverse proxy + HTTPS (Caddy très simple)
Installe Caddy puis crée `/etc/caddy/Caddyfile`:
```
coach-agile.com {
  reverse_proxy 127.0.0.1:8000
}
```
Recharge Caddy. Il gère automatiquement Let's Encrypt.

3) DNS
- Crée un enregistrement A `coach-agile.com` vers l'IP de ton serveur.

### Option B — Sans Docker (systemd)
- Installe Python 3.11+, installe requirements, lance via uvicorn/gunicorn + reverse proxy.

## Données / Questions
Les questions sont stockées dans `app/data/questions.seed.json`.
Tu peux les éditer / compléter puis relancer l'app: elle importe automatiquement si la base est vide.

## Licence
Le code de cette app: MIT (fichier LICENSE).
