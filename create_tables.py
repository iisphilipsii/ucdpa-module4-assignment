"""Create the Squad Builder tables in the database.

Run it once for a new database: python create_tables.py
"""

from app import app
from models import db


def create_tables():
    """Create every table defined in models.py."""
    with app.app_context():
        db.create_all()
    print("Done: created any tables that didn't exist yet.")


if __name__ == "__main__":
    create_tables()
