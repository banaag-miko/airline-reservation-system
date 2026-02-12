# Airline Reservation System

A simple web-based airline reservation system built with **Flask**.  
Users can reserve seats manually or automatically, and interact with a basic customer service chatbot for common queries.  

This project simulates an airplane seating layout and allows easy seat management.

---

## Features

- Displays **10 rows and 6 seats per row** as an airplane seating layout.
- **Manual seat reservation**: Enter your name and select a seat number.
- **Automatic seat assignment**: Assigns the first available seat automatically.
- **Customer service chatbot**: Answers common questions based on reservation data.

---

## Tech Stack

- **Backend**: Flask, SQLite, SQLAlchemy, Flask Limiter
- **Frontend**: HTML, CSS, JavaScript

---

## Setup Instructions

1. **Clone the repository**
   ```bash
   git clone <repo-url>
   cd <repo-folder>


2. **Create a virtual environment**
   python -m venv venv

3. **Activate the virtual environment**
   
   Windows: venv\Scripts\activate
   Mac/Linux: source venv/bin/activate

4. **Install dependencies**
   pip install -r requirements.txt

5. **Initialize the database (if needed)**
   python init_db.py

6. **Run the app**
   python app.py

7. **Open in browser**
   http://127.0.0.1:5000

## Usage
- Manual Seat Booking: Enter your name, select a seat, and click "Reserve".
- Automatic Seat Assignment: Click "Assign First Available Seat".
- Chatbot: Ask general questions about your reservation or seating.

## Environment Setup (Required for AI Chatbot)

This project integrates OpenAI for the `/chatbot` endpoint.

To enable the AI feature:

1. Create a `.env` file in the project root.
2. Add your OpenAI API key

## Rate Limiting

To prevent abuse and excessive usage, rate limiting has been implemented using **Flask-Limiter**.

- Global limit: `200 requests per day`
- Global limit: `50 requests per hour`
- Chatbot endpoint (`/chatbot`): **3 requests per minute per IP**

If the limit is exceeded, the API returns:

- HTTP Status: `429 Too Many Requests`
- JSON response:
{
  "success": false,
  "data": null,
  "error": "Too many requests. Please try again later."
}
