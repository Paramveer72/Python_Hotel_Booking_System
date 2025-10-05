from flask import Flask, render_template, request, redirect, session, url_for  # type: ignore
from pymongo import MongoClient  # type: ignore
from bson.objectid import ObjectId  # type: ignore

app = Flask(__name__)
app.secret_key = 'your_secret_key'

# MongoDB Connection
client = MongoClient("mongodb+srv://param123:1234@cluster0.jpguthp.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0")
db = client['hotel_booking_db']
users_collection = db['users']
bookings_collection = db['bookings']
hotels_collection = db['hotels']

# Sample Hotels Data (run once to populate)
def seed_hotels():
    if hotels_collection.count_documents({}) == 0:
        hotels = [
            {
                "name": "Hotel Paradise",
                "location": "Beachview",
                "description": "Luxury and comfort at its best",
                "amenities": ["Free WiFi", "Swimming Pool", "24/7 Room Service"],
                "image": "hotels/paradise.jpg"
            },
            {
                "name": "Mountain Retreat",
                "location": "Hills",
                "description": "Escape to the cozy chill of nature",
                "amenities": ["Spa", "Hot Tub", "Mountain View"],
                "image": "hotel2.jpg"
            },
            {
                "name": "City View Inn",
                "location": "City Center",
                "description": "Resort for business professionals",
                "amenities": ["Free WiFi", "Conference Rooms", "24/7 Service"],
                "image": "hotel3.jpg"
            },
            {
                "name": "Luxury Lodge",
                "location": "Downtown",
                "description": "Experience the height of luxury",
                "amenities": ["5-Star Dining", "Premium Rooms", "Spa"],
                "image": "hotel4.jpg"
            },
            {
                "name": "Seaside Resort",
                "location": "Coast",
                "description": "Ideal vacation setting by the sea",
                "amenities": ["Ocean View", "Swimming Pool", "Free Breakfast"],
                "image": "hotel5.jpg"
            }
        ]
        hotels_collection.insert_many(hotels)

@app.route('/')
def home():
    return redirect('/login')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = users_collection.find_one({'username': username, 'password': password})
        if user:
            session['username'] = username
            return redirect('/dashboard')
        else:
            return render_template('login.html', error="Invalid credentials")
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        user_data = {
            "username": request.form['username'],
            "email": request.form['email'],
            "age": request.form['age'],
            "address": request.form['address'],
            "password": request.form['password']
        }
        users_collection.insert_one(user_data)
        return redirect('/login')
    return render_template('register.html')

@app.route('/dashboard')
def dashboard():
    if 'username' not in session:
        return redirect('/login')
    hotels = list(hotels_collection.find())
    return render_template('dashboard.html', username=session['username'], hotels=hotels)

@app.route('/hotel/<hotel_id>')
def hotel_details(hotel_id):
    if 'username' not in session:
        return redirect('/login')
    
    hotel = hotels_collection.find_one({"_id": ObjectId(hotel_id)})

    # Static list of images for now – ensure these exist in /static/images/
    hotel_images = [
        "room1.jpg",
        "room2.jpg",
        "lobby.jpg",
        "dining.jpg"
    ]

    return render_template('hotel_details.html', hotel=hotel, images=hotel_images)

@app.route('/book', methods=['GET', 'POST'])
def book_room():
    if 'username' not in session:
        return redirect('/login')
    if request.method == 'POST':
        booking = {
            "room_number": request.form['room_number'],
            "guest_name": request.form['guest_name'],
            "room_type": request.form['room_type'],
            "members": request.form['members'],
            "checkin": request.form['checkin'],
            "checkout": request.form['checkout'],
            "user": session['username']
        }
        bookings_collection.insert_one(booking)
        return redirect('/dashboard')
    return render_template('book_room.html', username=session['username'])

@app.route('/search', methods=['GET', 'POST'])
def search_booking():
    if 'username' not in session:
        return redirect('/login')
    booking = None
    if request.method == 'POST':
        room_number = request.form['room_number']
        booking = bookings_collection.find_one({"room_number": room_number})
    return render_template('search_booking.html', booking=booking, username=session['username'])

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')

if __name__ == '__main__':
    seed_hotels()  # populate hotels once
    app.run(debug=True)
