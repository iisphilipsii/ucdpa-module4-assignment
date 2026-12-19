"""Squad Builder: a Flask web app for managing a football squad."""

import os
from datetime import date

from dotenv import load_dotenv
from flask import Flask, flash, redirect, render_template, request, url_for
from sqlalchemy.exc import IntegrityError

from models import Player, Teamsheet, TeamsheetPlayer, db

# Positions in the order the squad is listed.
POSITION_ORDER = {"GK": 1, "DEF": 2, "MID": 3, "FWD": 4}

# The formations the teamsheet form offers.
FORMATIONS = ["4-4-2", "4-3-3", "4-2-3-1", "3-5-2"]

# Headings for the position groups on the teamsheet form, in squad order.
POSITION_GROUPS = {
    "GK": "Goalkeepers",
    "DEF": "Defenders",
    "MID": "Midfielders",
    "FWD": "Forwards",
}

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


def check_player_form(form):
    """Return an error message if the player form is invalid, else None."""
    first_name = form["first_name"].strip()
    last_name = form["last_name"].strip()
    if not first_name or not last_name:
        return "Please enter a first name and a last name."
    if len(first_name) > 50 or len(last_name) > 50:
        return "Names can be at most 50 characters long."
    if form["position"] not in POSITION_ORDER:
        return "Please choose a position from the list."
    try:
        shirt_number = int(form["shirt_number"])
    except ValueError:
        return "Shirt number must be a whole number from 1 to 99."
    if shirt_number < 1 or shirt_number > 99:
        return "Shirt number must be a whole number from 1 to 99."
    return None


def check_teamsheet_form(form):
    """Return an error message if the match details are invalid, else None."""
    opponent = form["opponent"].strip()
    if not opponent:
        return "Please enter the opponent."
    if len(opponent) > 100:
        return "The opponent can be at most 100 characters long."
    try:
        date.fromisoformat(form["match_date"])
    except ValueError:
        return "Please enter a valid match date."
    if form["venue"] not in ("Home", "Away"):
        return "Please choose Home or Away."
    if form["formation"] not in FORMATIONS:
        return "Please choose a formation from the list."
    return None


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
        error = check_player_form(request.form)
        if error:
            # Show the form again with what was typed, with the error.
            flash(error, "error")
            return render_template(
                "player_form.html", player=request.form, title="Add player"
            )
        player = Player(
            first_name=request.form["first_name"].strip(),
            last_name=request.form["last_name"].strip(),
            position=request.form["position"],
            shirt_number=int(request.form["shirt_number"]),
        )
        db.session.add(player)
        try:
            db.session.commit()
        except IntegrityError:
            # The UNIQUE rule on shirt_number refused the save. Roll back so
            # the session can be used again, then let user pick again.
            db.session.rollback()
            flash(
                f"Shirt number {player.shirt_number} is already taken.",
                "error",
            )
            return render_template(
                "player_form.html", player=request.form, title="Add player"
            )
        flash(
            f"Player added: {player.first_name} {player.last_name} "
            f"(#{player.shirt_number}).",
            "success",
        )
        # Redirect after saving, so refreshing the page can't add it twice.
        return redirect(url_for("list_players"))
    return render_template("player_form.html", player=None, title="Add player")


@app.route("/players/<int:player_id>/edit", methods=["GET", "POST"])
def edit_player(player_id):
    """Show the form filled in for one player, and save any changes."""
    player = db.get_or_404(Player, player_id)
    if request.method == "POST":
        error = check_player_form(request.form)
        if error:
            flash(error, "error")
            return render_template(
                "player_form.html", player=request.form, title="Edit player"
            )
        player.first_name = request.form["first_name"].strip()
        player.last_name = request.form["last_name"].strip()
        player.position = request.form["position"]
        player.shirt_number = int(request.form["shirt_number"])
        try:
            db.session.commit()
        except IntegrityError:
            # Another player has this number. Rolling back also resets this
            # player to the saved values, so need to take number from the form.
            db.session.rollback()
            number = int(request.form["shirt_number"])
            flash(f"Shirt number {number} is already taken.", "error")
            return render_template(
                "player_form.html", player=request.form, title="Edit player"
            )
        flash(
            f"Player updated: {player.first_name} {player.last_name} "
            f"(#{player.shirt_number}).",
            "success",
        )
        return redirect(url_for("list_players"))
    return render_template(
        "player_form.html", player=player, title="Edit player"
    )


@app.route("/players/<int:player_id>/delete", methods=["POST"])
def delete_player(player_id):
    """Delete one player, and with them any teamsheet selections."""
    player = db.get_or_404(Player, player_id)
    # Build the message first. After the commit the player is gone.
    message = (
        f"Player deleted: {player.first_name} {player.last_name} "
        f"(#{player.shirt_number})."
    )
    db.session.delete(player)
    db.session.commit()
    flash(message, "success")
    return redirect(url_for("list_players"))


@app.route("/teamsheets")
def list_teamsheets():
    """List every teamsheet, with the latest match first."""
    teamsheets = Teamsheet.query.order_by(Teamsheet.match_date.desc()).all()
    return render_template("teamsheets.html", teamsheets=teamsheets)


@app.route("/teamsheets/new", methods=["GET", "POST"])
def add_teamsheet():
    """Show the new teamsheet form, and save the teamsheet when it's sent."""
    position_order = db.case(POSITION_ORDER, value=Player.position)
    players = Player.query.order_by(position_order, Player.shirt_number).all()
    if request.method == "POST":
        error = check_teamsheet_form(request.form)
        starters = []
        subs = []
        for player in players:
            role = request.form.get(f"role_{player.id}")
            if role == "Starting":
                starters.append(player)
            elif role == "Sub":
                subs.append(player)
        if not error and len(starters) > 11:
            error = f"You picked {len(starters)} starters. The most is 11."
        if not error and len(subs) > 7:
            error = f"You picked {len(subs)} subs. The most is 7."
        if error:
            flash(error, "error")
        else:
            teamsheet = Teamsheet(
                opponent=request.form["opponent"].strip(),
                match_date=date.fromisoformat(request.form["match_date"]),
                venue=request.form["venue"],
                formation=request.form["formation"],
                notes=request.form["notes"].strip() or None,
            )
            for player in starters:
                selection = TeamsheetPlayer(player=player, role="Starting")
                teamsheet.selections.append(selection)
            for player in subs:
                selection = TeamsheetPlayer(player=player, role="Sub")
                teamsheet.selections.append(selection)
            # One commit saves the teamsheet and all its selections in a
            # single transaction. every row is saved or none are.
            db.session.add(teamsheet)
            db.session.commit()
            flash(
                f"Teamsheet saved: {teamsheet.opponent} "
                f"({len(starters)} starters, {len(subs)} subs).",
                "success",
            )
            return redirect(url_for("list_teamsheets"))
    # A first visit, or a form with a problem - show it with what was typed.
    return render_template(
        "teamsheet_form.html",
        players=players,
        position_groups=POSITION_GROUPS,
        formations=FORMATIONS,
        form=request.form,
    )


@app.route("/teamsheets/<int:teamsheet_id>")
def view_teamsheet(teamsheet_id):
    """Show one teamsheet: the match details, the starters and the subs."""
    teamsheet = db.get_or_404(Teamsheet, teamsheet_id)
    position_order = db.case(POSITION_ORDER, value=Player.position)
    selections = (
        TeamsheetPlayer.query.filter_by(teamsheet_id=teamsheet.id)
        .join(Player)
        .order_by(position_order, Player.shirt_number)
        .all()
    )
    # Starters are grouped by position for the page. Subs are one list.
    starters = {code: [] for code in POSITION_GROUPS}
    subs = []
    for selection in selections:
        if selection.role == "Starting":
            starters[selection.player.position].append(selection.player)
        else:
            subs.append(selection.player)
    return render_template(
        "teamsheet.html",
        teamsheet=teamsheet,
        starters=starters,
        subs=subs,
        position_groups=POSITION_GROUPS,
    )


@app.route("/teamsheets/<int:teamsheet_id>/delete", methods=["POST"])
def delete_teamsheet(teamsheet_id):
    """Delete one teamsheet, and with it all of its selections."""
    teamsheet = db.get_or_404(Teamsheet, teamsheet_id)
    # Build the message first. After commit teamsheet gone
    message = f"Teamsheet deleted: {teamsheet.opponent}."
    db.session.delete(teamsheet)
    db.session.commit()
    flash(message, "success")
    return redirect(url_for("list_teamsheets"))
