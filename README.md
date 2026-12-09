# Syrit Bansi — AI Portfolio (Django)

A professional portfolio website built with Django 5.2 LTS. It showcases AI coursework projects and connects them to finance, technology and international business.

**Pages:** Home · About · Projects (filterable by category) · Project detail pages (all 10 required sections) · Skills · Resume · Contact

**Stack:** Python, Django 5.2, Bootstrap 5, SQLite locally / PostgreSQL on Render, WhiteNoise, Gunicorn

---

## Project structure

```
config/                  Django project package (settings, urls, wsgi)
portfolio/               Main app
  models.py              Project, Skill, Experience models
  views.py / urls.py     Page views and routes
  admin.py               Admin screens for editing all content
  profile.py             Name, bio, contact links, education (site-wide copy)
  management/commands/seed_portfolio.py   Creates initial records (safe to re-run)
  tests.py               Route, model, seed and access tests
templates/               base.html, 404.html, portfolio/* pages and includes
static/css/site.css      Custom styling (ivory / forest green / charcoal)
static/img/projects/     Put project screenshots here
build.sh / render.yaml   Render deployment
```

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env               # Windows: copy .env.example .env
python manage.py migrate
python manage.py seed_portfolio
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000. The admin is at http://127.0.0.1:8000/admin/.

Run the tests:

```bash
python manage.py test portfolio
```

## Editing content

Only logged-in admin users can edit content. Public pages don't require a login.

| What | Where |
|---|---|
| Project write-ups, tools, links, featured flag, order | Admin → Projects |
| Skills, certifications, languages | Admin → Skills |
| Work, research and leadership entries | Admin → Experiences |
| Name, bio, contact links, education, headshot, resume PDF | `portfolio/profile.py` |

**Pending states:** The six projects start with only their titles and the tool named in each title. Any empty section shows a "pending" note instead of invented content. A project counts as complete once its summary, business problem and contribution are filled in.

**Home page:** Tick **Featured** on up to three completed projects to show them as cards on the home page. Until then, the home page lists all six projects.

**Text fields:** In "Tools used" and "Key features", put one item per line.

### Adding screenshots (recommended way)

1. Save the image as `static/img/projects/<name>.png`, e.g. `static/img/projects/chatbot.png`.
2. In admin, set the project's **Static image** to `img/projects/chatbot.png` and write the **Image alt text**.
3. Commit and push. Render will redeploy with the image.

This is the safest option on Render, because files uploaded through admin are lost on every redeploy unless a paid persistent disk is attached. If you do attach a disk, set `SERVE_MEDIA=true` and `MEDIA_ROOT=<disk mount path>/media`, then use the **Image** upload field.

### Headshot and resume PDF

- **Headshot:** add `static/img/headshot.jpg` and set `"photo": "img/headshot.jpg"` in `portfolio/profile.py`.
- **Resume PDF:** add a public-safe version (no phone number) as `static/files/Syrit_Bansi_Resume.pdf` and set `"resume_pdf": "files/Syrit_Bansi_Resume.pdf"`. A **Download PDF** button will then appear on the Resume page.

## Deploy to Render

1. Push this folder to a GitHub repository. `.env`, `db.sqlite3`, `media/` and `staticfiles/` are git-ignored.
2. In Render, choose **New + → Blueprint** and select the repository. Render reads `render.yaml` and creates:
   - a free **PostgreSQL** database (`syrit-portfolio-db`)
   - a **web service** that runs `./build.sh`, then `gunicorn config.wsgi:application`
   - environment variables: `DATABASE_URL` (from the database), `SECRET_KEY` (generated), `DEBUG=false`
3. Wait for the deploy to finish. `build.sh` installs dependencies, runs `collectstatic`, runs `migrate`, then `seed_portfolio`.
4. Create your admin user: open the web service, go to **Shell**, and run `python manage.py createsuperuser`.
5. Visit `https://<your-service>.onrender.com/admin/` and fill in the project details.

`ALLOWED_HOSTS` and `CSRF_TRUSTED_ORIGINS` automatically include Render's hostname. For a custom domain, add it to both variables (comma-separated; CSRF entries need `https://`).

<details>
<summary>Manual setup (without the Blueprint)</summary>

- Create a PostgreSQL database in Render and copy its **Internal Database URL**.
- Create a **Web Service** from the repo with these settings:
  - Runtime: Python 3
  - Build command: `./build.sh`
  - Start command: `gunicorn config.wsgi:application`
- Environment variables:
  - `DATABASE_URL` = the internal URL
  - `SECRET_KEY` = a long random string
  - `DEBUG` = `false`
  - `PYTHON_VERSION` = `3.12.7`

</details>

> Note: Render's free PostgreSQL databases expire after a limited period (check Render's current terms). Upgrade or migrate the database before then if the site needs to stay live.

## Submission checklist

- [ ] GitHub repository link
- [ ] Live Render URL (after deployment has been verified)
- [ ] Project write-ups, screenshots and links filled in for all six projects
- [ ] Optional: headshot and public-safe resume PDF
