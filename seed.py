"""Fill the database with a sample squad of fictional players.

Run it with: python seed.py
It deletes every player and teamsheet first, so it asks before it starts.
"""

from app import app
from models import Player, Teamsheet, db

# Made up player names.
# Each tuple is (first name, last name, position, number).
SAMPLE_PLAYERS = [
    ("Ronan", "Kearney", "GK", 1),
    ("Fiachra", "Doherty", "GK", 16),
    ("Darragh", "Coyle", "DEF", 2),
    ("Eoin", "Lally", "DEF", 3),
    ("Tomás", "Brophy", "DEF", 4),
    ("Oisín", "Fahy", "DEF", 5),
    ("Niall", "Corcoran", "DEF", 15),
    ("Fionn", "Hartigan", "MID", 6),
    ("Cathal", "Mulvey", "MID", 8),
    ("Seán", "Tierney", "MID", 10),
    ("Pádraig", "Kilbride", "MID", 14),
    ("Ruairí", "Dolan", "MID", 17),
    ("Colm", "Rafferty", "FWD", 7),
    ("Dara", "Mulcahy", "FWD", 9),
    ("Lorcan", "Keogh", "FWD", 11),
    ("Aidan", "Gilsenan", "FWD", 19),
]


def seed():
    """Replace all players and teamsheets with the sample squad."""
    answer = input(
        "This deletes ALL players and teamsheets in the database.\n"
        'Type "yes" to continue: '
    )
    if answer != "yes":
        print("Cancelled: nothing was changed.")
        return

    with app.app_context():
        # Deleting a teamsheet also deletes its selections, because of
        # ON DELETE CASCADE rule on the link table.
        Teamsheet.query.delete()
        Player.query.delete()

        for first_name, last_name, position, shirt_number in SAMPLE_PLAYERS:
            player = Player(
                first_name=first_name,
                last_name=last_name,
                position=position,
                shirt_number=shirt_number,
            )
            db.session.add(player)

        # One commit. The deletes and the new players are saved together,
        # or not if anything fails.
        db.session.commit()
        print(f"Done: the squad now has {Player.query.count()} players.")


if __name__ == "__main__":
    seed()
