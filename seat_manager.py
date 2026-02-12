from models import Seat, db
from sqlalchemy import func

class SeatManager:
    def __init__(self, db_instance):
        self.db = db_instance

    def get_seating(self):
        seats = Seat.query.order_by(Seat.row, Seat.letter).all()
        seating_map = {}
        for seat in seats:
            row = seat.row
            if row not in seating_map:
                seating_map[row] = []

            seating_map[row].append({
                "seat_id": seat.seat_id,
                "occupied": seat.passenger_name is not None,
                "passenger": seat.passenger_name,
                "seat_type": seat.seat_type
            })
        return list(seating_map.values())

    def assign_first_available(self, passenger_name):
        seat = Seat.query.filter_by(passenger_name=None).order_by(Seat.row, Seat.letter).first()
        if not seat:
            return None

        updated = Seat.query.filter_by(seat_id=seat.seat_id, passenger_name=None)\
                            .update({"passenger_name": passenger_name})
        if updated == 0:
            return None

        db.session.commit()
        return seat.seat_id

    def assign_specific_seat(self, seat_id, passenger_name):
        seat = Seat.query.filter_by(seat_id=seat_id).first()
        if not seat:
            return False, "Seat does not exist"

        if seat.passenger_name is not None:
            return False, "Seat already taken"

        updated = Seat.query.filter_by(seat_id=seat_id, passenger_name=None)\
                            .update({"passenger_name": passenger_name})
        if updated == 0:
            return False, "Seat already taken"

        db.session.commit()
        return True, f"Seat {seat_id} assigned to {passenger_name}"

    def filter_by_type(self, seat_type):
        seats = Seat.query.filter_by(seat_type=seat_type).all()
        return [dict(
            seat_id=s.seat_id,
            row=s.row,
            letter=s.letter,
            seat_type=s.seat_type,
            passenger_name=s.passenger_name
        ) for s in seats]

    def count_available_seats(self):
        return Seat.query.filter_by(passenger_name=None).count()

    def count_available_by_type(self, seat_type):
        return Seat.query.filter_by(seat_type=seat_type, passenger_name=None).count()

    def check_seat(self, seat_id):
        seat = Seat.query.filter_by(seat_id=seat_id).first()
        if not seat:
            return False, "Seat does not exist"
        if seat.passenger_name is None:
            return True, f"Seat {seat_id} is available"
        return True, f"Seat {seat_id} is occupied by {seat.passenger_name}"

    def find_passenger(self, name):
        seat = Seat.query.filter(func.lower(Seat.passenger_name) == name.lower()).first()
        if seat:
            return f"{name} is seated at {seat.seat_id}"
        return f"No passenger named {name} found"
