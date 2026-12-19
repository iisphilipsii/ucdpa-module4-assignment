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

    # Deleting a player deletes their selections, the same as the
    # ON DELETE CASCADE rule does in the database.
    selections = db.relationship(
        "TeamsheetPlayer",
        back_populates="player",
        cascade="all, delete-orphan",
    )


class Teamsheet(db.Model):
    """The match details for one game and the players picked for it."""

    __tablename__ = "teamsheets"
    __table_args__ = (
        db.CheckConstraint(
            "venue IN ('Home', 'Away')",
            name="ck_teamsheets_venue",
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    opponent = db.Column(db.String(100), nullable=False)
    match_date = db.Column(db.Date, nullable=False)
    venue = db.Column(db.String(4), nullable=False)
    formation = db.Column(db.String(10), nullable=False)
    notes = db.Column(db.Text, nullable=True)

    # Deleting a teamsheet deletes its selections, the same as the
    # ON DELETE CASCADE rule does in the database.
    selections = db.relationship(
        "TeamsheetPlayer",
        back_populates="teamsheet",
        cascade="all, delete-orphan",
    )

    def count_role(self, role):
        """Return how many players on this teamsheet have the given role."""
        count = 0
        for selection in self.selections:
            if selection.role == role:
                count += 1
        return count


class TeamsheetPlayer(db.Model):
    """One player picked on one teamsheet, as a starter or a sub."""

    __tablename__ = "teamsheet_players"
    __table_args__ = (
        # The same player can't be picked twice on one teamsheet.
        db.UniqueConstraint(
            "teamsheet_id",
            "player_id",
            name="uq_teamsheet_players_teamsheet_player",
        ),
        db.CheckConstraint(
            "role IN ('Starting', 'Sub')",
            name="ck_teamsheet_players_role",
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    teamsheet_id = db.Column(
        db.Integer,
        db.ForeignKey("teamsheets.id", ondelete="CASCADE"),
        nullable=False,
    )
    player_id = db.Column(
        db.Integer,
        db.ForeignKey("players.id", ondelete="CASCADE"),
        nullable=False,
    )
    role = db.Column(db.String(8), nullable=False)

    teamsheet = db.relationship("Teamsheet", back_populates="selections")
    player = db.relationship("Player", back_populates="selections")
