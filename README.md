# Syrit Bansi — AI Portfolio (Django)

A professional portfolio website built with Django. It showcases my AI course projects and connects them to my background in finance, technology and international business. It also includes an AI chat assistant that answers visitors' questions about me.

**Live site:** https://syrit-bansi-portfolio.onrender.com

**Pages:** Home · About · Projects (filterable by category) · Project detail pages · Skills · Resume · Contact

**Stack:** Python · Django 5.2 · Bootstrap 5 · SQLite · Google Gemini API · WhiteNoise · Gunicorn · Render

---

## Projects featured

| Required project | Portfolio project |
|---|---|
| Campus SkillSwap Django Project | CourtFlow – Pickleball League Scheduler (Django), built for a real client |
| Google AI Studio Media Project | The $100 Million Movie Challenge (team project) |
| n8n Agent Workflow Project | Ace Handy Man Services multi-agent workflow |
| LangChain Agent Project | AI job search agent (LangChain + Adzuna API) |
| Machine Learning Project (scikit-learn) | Handwritten digit recognition (k-nearest neighbors, 97.78% accuracy) |
| Chatbot Project | Portfolio AI Assistant, the chat bubble on this site |

Each project has its own detail page with: title, one-sentence summary, business problem, tools used, key features, my role, biggest challenge, what I learned, a screenshot, and GitHub or demo links.

## How it's built

### Django models (`portfolio/models.py`)
- **Project:** title, slug, summary, description, category, tools used, business problem, key features, contribution, challenges, lessons learned, image, alt text, GitHub URL, demo URL, featured flag, sort order and timestamps
- **Skill:** name, group (Finance, Technical Tools, AI Coursework, Global Business, Certifications, Languages) and note
- **Experience:** organization, role, location, dates, highlights, type (work, research, leadership) and an international flag

All content is managed through the **Django admin**, which requires a staff login. Public pages need no login.

### Portfolio AI Assistant (`portfolio/chatbot.py`)
- A chat bubble on every page, with suggested questions, a new-chat button and an expand view
- On each question, Django builds the assistant's knowledge from the **live database** (bio, education, experience, skills and every project) plus `portfolio/chatbot_knowledge.md`, then calls the **Google Gemini API**
- Guardrails: answers only from that content, never invents facts, stays on topic, and won't share private details
- The API key stays on the server. Requests are CSRF-protected and rate-limited per visitor and per day.

### Tests
```bash
python manage.py test portfolio   # 28 tests: pages, models, admin access, chatbot (Gemini mocked)
```

## Run locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # then add your GEMINI_API_KEY (free at aistudio.google.com/apikey)
python manage.py migrate
python manage.py loaddata portfolio/fixtures/content.json
python manage.py createsuperuser
python manage.py runserver
```

The site runs at http://127.0.0.1:8000 and the admin at http://127.0.0.1:8000/admin/.

## Updating content

Content is edited **locally in the admin**, then published:

```bash
python manage.py dumpdata portfolio --indent 2 -o portfolio/fixtures/content.json
git add -A && git commit -m "Update content" && git push
```

Render rebuilds on every push. `build.sh` creates a fresh SQLite database and loads `content.json`, so the live site always matches the last export. This needs no external database, and nothing expires.

- **Project images:** add them to `static/img/projects/` and set the project's *Static image* field (e.g. `img/projects/courtflow-home.png`).
- **Chatbot knowledge:** edit `portfolio/chatbot_knowledge.md`. Everything in it can be repeated to any visitor.
- **Name, bio, contact, education, headshot, resume PDF:** edit `portfolio/profile.py`.

## Deployment (Render)

`render.yaml` defines one free web service: build with `bash build.sh`, start with `gunicorn config.wsgi:application`.

Environment variables set in Render:
- `SECRET_KEY` (generated)
- `DEBUG=false`
- `GEMINI_API_KEY`, which turns on the chat assistant
- *(optional)* `DJANGO_SUPERUSER_USERNAME`, `DJANGO_SUPERUSER_PASSWORD` and `DJANGO_SUPERUSER_EMAIL`, which create an admin login on the live site at each build. Edits made in the live admin are temporary, so publish real changes through `content.json`.

`.env`, `db.sqlite3`, `.venv/`, `media/` and `staticfiles/` are git-ignored, so no secrets are committed.

---

*Built by Syrit Bansi for an AI course final project.*
