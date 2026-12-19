# Squad Builder

A Flask and PostgreSQL web app where a football manager builds a squad of players and picks teamsheets for matches.

**Live site:** https://squad-builder-g5kl.onrender.com/

The live site runs on Render's free plan, which goes to sleep after 15 minutes without visitors. The first visit after that can take about a minute while it wakes up, and then it's quick.

## Features

- **Squad:** list every player by position (GK, DEF, MID, FWD) and shirt number, and add, edit and delete players.
- **Validation:** names are required, the position must be a real one, and the shirt number must be from 1 to 99. These are checked in the browser, in Python and in the database. A shirt number that's already taken gives a clear message instead of an error.
- **Teamsheets:** create a teamsheet for a match (opponent, date, home or away, formation, notes) and pick each player as Starting or Sub, with at most 11 starters and 7 subs. List teamsheets with the latest match first, view one with its starters grouped by position, and delete it.
- **Design:** one base template shared by every page, hand-written CSS in the logo's colours, and a layout that works on a phone.

## Tech stack

- Python 3.14 and Flask 3.1
- Flask-SQLAlchemy (SQLAlchemy 2.1) with the psycopg2-binary PostgreSQL driver
- PostgreSQL hosted on Neon (free plan, Frankfurt)
- gunicorn on Render (free web service, Frankfurt)
- Jinja templates and plain CSS (no CSS framework, no JavaScript)

## Database design

```mermaid
erDiagram
    PLAYERS ||--o{ TEAMSHEET_PLAYERS : "is picked in"
    TEAMSHEETS ||--o{ TEAMSHEET_PLAYERS : "lists"
    PLAYERS {
        int id PK
        varchar first_name "NOT NULL"
        varchar last_name "NOT NULL"
        varchar position "GK, DEF, MID or FWD"
        int shirt_number "UNIQUE, 1 to 99"
    }
    TEAMSHEETS {
        int id PK
        varchar opponent "NOT NULL"
        date match_date "NOT NULL"
        varchar venue "Home or Away"
        varchar formation "NOT NULL"
        text notes "optional"
    }
    TEAMSHEET_PLAYERS {
        int id PK
        int teamsheet_id FK
        int player_id FK
        varchar role "Starting or Sub"
    }
```

- **players** and **teamsheets** have a many-to-many relationship: a player can be picked for many teamsheets, and a teamsheet has many players. **teamsheet_players** is the junction table. Each row links one player to one teamsheet and stores their **role** (Starting or Sub).
- **Constraints in the database:**
  - NOT NULL on every required column
  - a UNIQUE shirt number
  - CHECK rules for the position, shirt number (1 to 99), venue and role
  - a UNIQUE rule on (teamsheet_id, player_id), so a player can only appear once on a teamsheet
- **Cascades:** both foreign keys use ON DELETE CASCADE, and the SQLAlchemy relationships use `cascade="all, delete-orphan"`. Deleting a teamsheet deletes its selections, and deleting a player removes them from every teamsheet. The trade-off is that old teamsheets lose a deleted player.

## Running it locally

You need Python 3.14 and a PostgreSQL database. A free Neon project works.

1. Clone the repo and create a virtual environment:
   ```bash
   git clone https://github.com/iisphilipsii/ucdpa-module4-assignment.git
   cd ucdpa-module4-assignment
   python3.14 -m venv venv
   source venv/bin/activate        # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```
2. Create a file called `.env` in the project folder. It's listed in `.gitignore`, so it's never committed.
   ```
   DATABASE_URL=postgresql+psycopg2://USER:PASSWORD@HOST/DBNAME?sslmode=require
   SECRET_KEY=any-long-random-string
   ```
   The address must start with `postgresql+psycopg2://`. SQLAlchemy 2.1 uses a different driver for a plain `postgresql://` address, and this project installs psycopg2-binary. To make a secret key, run `python -c "import secrets; print(secrets.token_hex(32))"`.
3. Create the tables, then add the sample squad of 16 fictional players. `seed.py` asks you to type `yes`, because it deletes any existing players and teamsheets.
   ```bash
   python create_tables.py
   python seed.py
   ```
4. Start the app and open http://127.0.0.1:5000:
   ```bash
   flask --app app run --debug
   ```

## Environment variables

| Name | What it is |
|---|---|
| `DATABASE_URL` | The PostgreSQL connection string, starting `postgresql+psycopg2://`. The app stops with a clear error if it's missing. |
| `SECRET_KEY` | A long random string that Flask uses to sign the cookie that holds flash messages. |

## Deploying

The live site uses a Neon database and a Render web service, both on free plans in Frankfurt.

### 1. Database on Neon

1. Create a project at https://console.neon.tech, in the AWS Europe Central 1 (Frankfurt) region.
2. Click **Connect** and copy the connection string. Change the start from `postgresql://` to `postgresql+psycopg2://`.
3. Put it in your local `.env`, then run `python create_tables.py` and `python seed.py`. The tables live in Neon, so you only need to do this once.

### 2. Web service on Render

The repo contains a Render Blueprint, `render.yaml`, and a `.python-version` file that pins Python 3.14.

1. Push the repo to GitHub.
2. In the Render dashboard, choose **New → Blueprint**, connect the GitHub repo and pick the `main` branch. Render reads `render.yaml`: one free Python web service in Frankfurt, built with `pip install -r requirements.txt` and started with `gunicorn app:app`.
3. When asked, enter the two secret values: `DATABASE_URL` (the same `postgresql+psycopg2://` string) and a new random `SECRET_KEY`.
4. Click **Deploy Blueprint**. When the log says the service is live, open its `onrender.com` address.

Every push to `main` redeploys the site automatically.

## Project structure

```
app.py                Flask app: configuration, form checks and all the routes
models.py             The db object and the Player, Teamsheet and TeamsheetPlayer models
create_tables.py      Creates the tables (run once)
seed.py               Adds 16 fictional players (asks before deleting data)
templates/            base.html and the page templates that extend it
static/css/style.css  The stylesheet
static/images/        Logo and favicon
render.yaml           Render Blueprint (deployment configuration)
.python-version       Pins Python 3.14 on Render
requirements.txt      Pinned package versions
```

All player names are fictional.

## AI assistance

I used Claude AI to generate the app logo, favicon and wireframe. I also used it as a tutor for explaining concepts. It explained each concept in a way that suits how I learn. It was especially helpful as a debugging tutor when something went wrong. I also regularly use Claude to learn how to structure professional looking README.md files in my repos.
