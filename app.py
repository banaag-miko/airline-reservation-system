from dotenv import load_dotenv
load_dotenv()

from flask import Flask, request, render_template
from seat_manager import SeatManager
from models import db, init_db
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_limiter.errors import RateLimitExceeded
from utils.decorators import api_response
from services.ai_service import ask_chatbot

app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///airline.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

with app.app_context():
    init_db(rows=10)

seat_manager = SeatManager(db)

limiter = Limiter(
    key_func=get_remote_address, 
    default_limits=["200 per day", "50 per hour"]  
)

limiter.init_app(app)

@app.errorhandler(RateLimitExceeded)
def rate_limit_handler(e):
    return {
        "success": False,
        "data": None,
        "error": {"message": "Too many requests. Please try again later."}
    }, 429

@app.route("/")
def home():
    seating = seat_manager.get_seating()
    return render_template("index.html", seating=seating)

@app.route("/assign-first", methods=["POST"])
@api_response()
def assign_first():
    data = request.json
    name = data.get("name")
    seat = seat_manager.assign_first_available(name)

    if seat:
        return {"message": f"Assigned seat {seat}"}
    return {"message": "No seats available"}, 400

@app.route("/assign-seat", methods=["POST"])
@api_response()
def assign_specific():
    data = request.json
    seat_id = data.get("seat_id")
    name = data.get("name")

    if not seat_id or not name:
        return {"message": "Seat ID and passenger name are required"}, 400

    success, message = seat_manager.assign_specific_seat(seat_id, name)

    if success:
        return {"message": message}
    
    return {"message": message}, 400

@app.route("/chatbot", methods=["POST"])
@limiter.limit("3 per minute")
@api_response()
def chatbot():
    data = request.get_json()
    question = data.get("question", "").lower()
    
    context_data = {
        "total_available": seat_manager.count_available_seats(),
        "window": seat_manager.count_available_by_type("Window"),
        "aisle": seat_manager.count_available_by_type("Aisle"),
        "middle": seat_manager.count_available_by_type("Middle")
    }
    
    answer = ask_chatbot(question, context_data)
    
    print(answer)
    
    return {
        "answer": answer,
        "followups": []
    }

    # return {
    #     "answer": answer,
    #     "followups": []
    # }

    # if not question:
    #     return {
    #         "answer": "Please select a question.",
    #         "followups": []
    #     }

    # if "total seats" in question or "how many seats" in question:
    #     count = seat_manager.count_available_seats()
    #     return {
    #         "answer": f"There are {count} seats available.",
    #         "followups": [
    #             "How many window seats?",
    #             "How many aisle seats?",
    #             "How many middle seats?"
    #         ]
    #     }

    # if "window" in question:
    #     count = seat_manager.count_available_by_type("Window")
    #     return {
    #         "answer": f"There are {count} window seats available.",
    #         "followups": [
    #             "How many aisle seats?",
    #             "How many total seats?"
    #         ]
    #     }

    # if "aisle" in question:
    #     count = seat_manager.count_available_by_type("Aisle")
    #     return {
    #         "answer": f"There are {count} aisle seats available.",
    #         "followups": [
    #             "How many window seats?",
    #             "How many total seats?"
    #         ]
    #     }

    # if "middle" in question:
    #     count = seat_manager.count_available_by_type("Middle")
    #     return {
    #         "answer": f"There are {count} middle seats available.",
    #         "followups": [
    #             "How many window seats?",
    #             "How many total seats?"
    #         ]
    #     }

    # return {
    #     "answer": "How can I assist you?",
    #     "followups": [
    #         "How many total seats?",
    #         "How many window seats?",
    #         "How many aisle seats?",
    #         "How many middle seats?"
    #     ]
    # }

@app.route("/filter/<seat_type>")
def filter_seats(seat_type):
    seats = seat_manager.filter_by_type(seat_type.capitalize())
    return seats

if __name__ == "__main__":
    app.run(debug=True)
