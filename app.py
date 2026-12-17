"""Squad Builder: a Flask web app for managing a football squad."""

import os

from dotenv import load_dotenv
from flask import Flask

from models import db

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
# Neon stops an idle database and closes idle connections. Test
# each pooled connection before using it instead of failing on a dead one.
app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {"pool_pre_ping": True}
# db is created in models.py without an app, so models.py never has
# to import app.py, this links them once the config is set.
db.init_app(app)


@app.route("/")
def index():
    """Show message to prove the app is running."""
    return "Squad Builder is running."
