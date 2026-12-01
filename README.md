# Coach Agile Insights

Powerful questions for a team, asked live, answered anonymously.

A small web app for Scrum Masters and agile coaches. You open a session, share a link, draw a question, and the team answers from their phones without their names attached. You get the answers on one page and as a CSV.

Status: MVP. It works, it is small, and it is meant to be read and extended.

## What it does

- Create a session and pick the question categories.
- Share a participant link (a short session code).
- Draw a random question as the facilitator.
- Collect anonymous answers in real time.
- Read them on an "Insights" page and export them as CSV.

The questions live in `app/data/questions.seed.json` (in French). Edit the file to add your own: the app imports it when the database is empty.

## Run it locally

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Then open http://127.0.0.1:8000

## Deploy it

With Docker:

```bash
docker build -t coach-agile-insights .
docker run -d --name coach-agile-insights -p 8000:8000 -v $(pwd)/data:/app/data coach-agile-insights
```

Put a reverse proxy with HTTPS in front of it. With Caddy, the whole configuration is:

```
your-domain.example {
  reverse_proxy 127.0.0.1:8000
}
```

Without Docker: Python 3.11 or later, install the requirements, run uvicorn behind a reverse proxy.

## Stack

FastAPI, SQLModel on SQLite, Jinja2 templates, HTMX for the live parts, Tailwind from the CDN. No JavaScript build.

## Contributing

Issues and pull requests are welcome. Ideas: question sets in English, a facilitator password per session, a word cloud on the Insights page, tests.

## License

MIT License, see [LICENSE](LICENSE).

---

🇫🇷 Outil de facilitation par les questions puissantes pour Scrum Masters et coachs agiles : sessions en direct, réponses anonymes, export CSV. Maintenu par [Robin Béraud-Sudreau](https://github.com/RobinBeraud) ([coach-agile.com](https://coach-agile.com), [Corporate Mavericks](https://corporatemavericks.com)).
