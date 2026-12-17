"""Database models for Squad Builder."""

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Player(db.Model):
    """A player in the squad."""

    __tablename__ = "players"
    # The database rejects bad values, even if a form check is missed.
    __table_args__ = (
        db.CheckConstraint(
            "position IN ('GK', 'DEF', 'MID', 'FWD')",
            name="ck_players_position",
        ),
        db.CheckConstraint(
            "shirt_number BETWEEN 1 AND 99",
            name="ck_players_shirt_number",
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    position = db.Column(db.String(3), nullable=False)
    shirt_number = db.Column(db.Integer, nullable=False, unique=True)
