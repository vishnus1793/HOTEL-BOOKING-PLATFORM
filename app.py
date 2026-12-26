from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///hotel.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Room Model
class Room(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Float, nullable=False)
    available = db.Column(db.Boolean, default=True)

# Booking Model
class Booking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    room_id = db.Column(db.Integer, db.ForeignKey('room.id'), nullable=False)
    guest_name = db.Column(db.String(100), nullable=False)
    check_in = db.Column(db.Date, nullable=False)
    check_out = db.Column(db.Date, nullable=False)
    room = db.relationship('Room', backref=db.backref('bookings', lazy=True))

# Create database tables
with app.app_context():
    db.create_all()

@app.route('/')
def home():
    rooms = Room.query.all()
    return render_template('home.html', rooms=rooms)

@app.route('/book/<int:room_id>', methods=['POST'])
def book_room(room_id):
    guest_name = request.form['guest_name']
    check_in = request.form['check_in']
    check_out = request.form['check_out']

    room = Room.query.get(room_id)
    if room and room.available:
        new_booking = Booking(
            guest_name=guest_name,
            check_in=check_in,
            check_out=check_out,
            room=room
        )
        db.session.add(new_booking)
        db.session.commit()
        room.available = False
        db.session.commit()
        return redirect(url_for('home'))
    return "Room not available", 400

@app.route('/cancel/<int:booking_id>')
def cancel_booking(booking_id):
    booking = Booking.query.get(booking_id)
    if booking:
        booking.room.available = True
        db.session.delete(booking)
        db.session.commit()
    return redirect(url_for('home'))

if __name__ == '__main__':
    app.run(debug=True)