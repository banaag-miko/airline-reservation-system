from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Seat(db.Model):
    __tablename__ = "seats"

    seat_id = db.Column(db.String, primary_key=True)
    row = db.Column(db.Integer)
    letter = db.Column(db.String)
    seat_type = db.Column(db.String)
    passenger_name = db.Column(db.String, nullable=True)

def init_db(rows=10):
    db.create_all()

    if Seat.query.count() == 0:
        seat_letters = ["A", "B", "C", "D", "E", "F"]
        seat_types = {
            "A": "Window",
            "F": "Window",
            "B": "Middle",
            "E": "Middle",
            "C": "Aisle",
            "D": "Aisle"
        }

        for row in range(1, rows + 1):
            for letter in seat_letters:
                seat_id = f"{row}{letter}"
                seat = Seat(
                    seat_id=seat_id,
                    row=row,
                    letter=letter,
                    seat_type=seat_types[letter],
                    passenger_name=None
                )
                db.session.add(seat)
        db.session.commit()
