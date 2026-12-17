"""Squad Builder: a Flask web app for managing a football squad."""

import os

from dotenv import load_dotenv
from flask import Flask, flash, redirect, render_template, request, url_for

from models import Player, db

# Positions in the order the squad is listed.
POSITION_ORDER = {"GK": 1, "DEF": 2, "MID": 3, "FWD": 4}

# Read DATABASE_URL and SECRET_KEY from .env when running locally.
# On Render there is no .env file. The values come from the dashboard.
load_dotenv()

database_url = os.environ.get("DATABASE_URL")
if not database_url:
    raise RuntimeError(
        "DATABASE_URL is not set. Add it to .env locally, "
        "or to the environment variables on Render."
    )

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY")
app.config["SQLALCHEMY_DATABASE_URI"] = database_url
# Neon stops an idle database and closes idle connections.
# Test each pooled connection before using it instead of failing on a dead one.

app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {"pool_pre_ping": True}
# db is created in models.py without an app, so models.py never has
# to import app.py, this links them once the config is set.
db.init_app(app)


@app.route("/")
def index():
    """Show the home page."""
    return render_template("index.html")


@app.route("/players")
def list_players():
    """List the squad by position (GK to FWD), then by shirt number."""
    position_order = db.case(POSITION_ORDER, value=Player.position)
    players = Player.query.order_by(position_order, Player.shirt_number).all()
    return render_template("players.html", players=players)


@app.route("/players/add", methods=["GET", "POST"])
def add_player():
    """Show the add player form, and save the new player when it's sent."""
    if request.method == "POST":
        player = Player(
            first_name=request.form["first_name"],
            last_name=request.form["last_name"],
            position=request.form["position"],
            shirt_number=int(request.form["shirt_number"]),
        )
        db.session.add(player)
        db.session.commit()
        flash(
            f"Player added: {player.first_name} {player.last_name} "
            f"(#{player.shirt_number}).",
            "success",
        )
        # Redirect after saving, so refreshing the page can't add it twice.
        return redirect(url_for("list_players"))
    return render_template("player_form.html")
