"""Squad Builder: a Flask web app for managing a football squad."""

from flask import Flask

app = Flask(__name__)


@app.route("/")
def index():
    """Show a simple message to prove the app is running."""
    return "Squad Builder is running."
