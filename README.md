<div align="center">

<img src="frontend/public/logo.png" alt="Movie Tracker logo" width="128" height="128">

# Movie Tracker

**Track upcoming movies and TV shows and get notified by e-mail or calendar when they are released.**

[![Backend](https://github.com/aaronemeier/movie-tracker/actions/workflows/backend.yml/badge.svg)](https://github.com/aaronemeier/movie-tracker/actions/workflows/backend.yml)
[![Frontend](https://github.com/aaronemeier/movie-tracker/actions/workflows/frontend.yml/badge.svg)](https://github.com/aaronemeier/movie-tracker/actions/workflows/frontend.yml)
[![License: GPL-3.0](https://img.shields.io/badge/License-GPL--3.0-blue.svg)](LICENSE)
[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-support-yellow?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/aaronemeier)

</div>

---

## ✨ Highlights

- 🔍 **Search and discover**: Find any movie or TV show, or browse the upcoming releases on the start page.
- 📋 **Watchlist**: Keep everything you are waiting for in one place.
- ✉️ **E-mail notifications**: Get a message when a title on your watchlist is released, optionally with daily updates.
- 📅 **Calendar feed**: Subscribe to your watchlist's release dates from any calendar app via iCal.
- 📺 **Plex watchlist sync**: Import the titles from your Plex watchlist automatically.
- 🌍 **Multi-language support**: The interface and the e-mails are available in German and English language.
- 🐳 **Self-hosted**: Designed to run with a single `docker compose up`.

---

## 📸 Screenshots

<div align="center">

![Discover page with upcoming movies](docs/screenshots/discover-page.png)

<a href="docs/screenshots/watchlist-page.png"><img src="docs/screenshots/watchlist-page.png" alt="Watchlist" width="32%"></a>
<a href="docs/screenshots/settings-ical-page.png"><img src="docs/screenshots/settings-ical-page.png" alt="Profile settings with the calendar feed and notifications" width="32%"></a>
<a href="docs/screenshots/settings-plex-sync-page.png"><img src="docs/screenshots/settings-plex-sync-page.png" alt="Plex watchlist sync settings" width="32%"></a>

</div>

## 🚀 Getting Started

You need [Docker](https://docs.docker.com/get-docker/) and a free [OMDb API key](https://www.omdbapi.com/apikey.aspx)
(used for search and metadata).

```bash
git clone https://github.com/aaronemeier/movie-tracker.git
cd movie-tracker
cp .env.example .env   # Then set OMDB_API_KEY
docker compose up --build
```

Then create an account to log in with:

```bash
docker compose exec \
  -e DJANGO_SUPERUSER_USERNAME=admin \
  -e DJANGO_SUPERUSER_EMAIL=admin@example.com \
  -e DJANGO_SUPERUSER_PASSWORD=password \
  -e DJANGO_SUPERUSER_FIRST_NAME=System \
  -e DJANGO_SUPERUSER_LAST_NAME=Administrator \
  backend python manage.py createsuperuser --noinput
```

Now open [http://localhost:3000](http://localhost:3000) and log in with `admin@example.com` and `password`.

## 🛠 Development

All commands needed to lint, test, format are defined in the [`justfile`](justfile). You need
[just](https://just.systems) and [prek](https://github.com/j178/prek).

### 💻 Running locally

Start only the services and run backend and frontend on your machine:

```bash
just services
```

```bash
cp backend/.env.example backend/.env
just backend::install backend::migrate backend::createsuperuser
just backend::run
```

```bash
cp frontend/.env.example frontend/.env.local
just frontend::install
just frontend::dev
```

| Service               | URL                              |
|-----------------------|----------------------------------|
| App                   | http://localhost:3000            |
| API                   | http://localhost:8000            |
| Django admin          | http://localhost:8000/admin/     |
| Outgoing mail (inbox) | http://localhost:8025            |

### ✅ Checks

A typical workflow can look like this:

```bash
just install                          # Install dependencies and the git hooks
just backend::fix frontend::fix       # Format and fix lint findings
just backend::lint backend::test      # Verify the backend
just frontend::lint frontend::build   # Verify the frontend
just frontend::e2e                    # Run the Cypress E2E tests (this needs an OMDB_API_KEY set)
```

## 💖 Support

I made this project in my spare time. If you've enjoyed one of my projects or found something I built helpful,
consider supporting me with a coffee ☕ - it helps cover server costs and keeps me motivated to build and share
more cool stuff!

<a href="https://www.buymeacoffee.com/aaronemeier" target="_blank"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me a Coffee" height="60" width="217" style="height: 60px !important;width: 217px !important;" ></a>
