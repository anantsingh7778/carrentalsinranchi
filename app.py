import os
from datetime import datetime, date
from urllib.parse import quote, urlparse
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, flash, abort
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from flask_wtf.csrf import CSRFProtect

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "change-this-before-production")
db_url = os.environ.get("DATABASE_URL", "sqlite:///carrentals.db")
if db_url.startswith("postgres://"):
    db_url = db_url.replace("postgres://", "postgresql://", 1)
app.config["SQLALCHEMY_DATABASE_URI"] = db_url
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = os.environ.get("COOKIE_SECURE", "false").lower() == "true"
db = SQLAlchemy(app)
csrf = CSRFProtect(app)
login_manager = LoginManager(app)
login_manager.login_view = "login"

OWNER = "Bipin Kumar"
PHONE = "8310524216"
EMAIL = "info@ranchitaxiandcab.com"
ADDRESS = "Old Argora Talab, Ranchi, Jharkhand – 834004"

PAGES = [
("taxi-service-in-ranchi","Taxi Service in Ranchi","Taxi service in Ranchi for local travel, airport transfers and outstation journeys. Choose Sedan or SUV/Innova and confirm fares on WhatsApp.","Reliable local taxi booking in Ranchi"),
("car-rental-in-ranchi","Car Rental in Ranchi","Book a Sedan or SUV/Innova in Ranchi for local trips, airport transfers and outstation travel. Contact us on WhatsApp for fare details.","Car rental options in Ranchi"),
("ranchi-cab-service","Ranchi Cab Service","Explore cab booking in Ranchi for planned journeys, local travel and intercity trips. Select your preferred vehicle and request a quote on WhatsApp.","Cab booking made simple"),
("ranchi-taxi-booking","Ranchi Taxi Booking","Request a taxi in Ranchi by sharing pickup, destination, travel date and vehicle preference. Fare and availability are confirmed on WhatsApp.","Request your taxi booking"),
("ranchi-taxi-rental","Ranchi Taxi Rental","Ranchi taxi rental for local and outstation travel. Choose Sedan or SUV/Innova and discuss trip details and pricing directly with our team.","Taxi rental in Ranchi"),
("sedan-rental-in-ranchi","Sedan Rental in Ranchi","Ask about Sedan availability for local journeys, airport transfers and outstation trips from Ranchi. Fares are confirmed on WhatsApp.","Sedan travel option"),
("innova-rental-in-ranchi","Innova Rental in Ranchi","Request an Innova (SUV) for your Ranchi journey. Share passenger count, route and date to receive availability and fare confirmation.","SUV / Innova booking"),
("suv-rental-in-ranchi","SUV Rental in Ranchi","Explore SUV / Innova booking in Ranchi for suitable local and outstation journeys. Contact us to confirm availability and pricing.","SUV option in Ranchi"),
("ranchi-airport-taxi","Ranchi Airport Taxi","Plan an airport pickup or drop in Ranchi. Share your flight timing, pickup point and preferred Sedan or SUV/Innova on WhatsApp.","Airport taxi requests"),
("airport-cab-in-ranchi","Airport Cab in Ranchi","Arrange an airport cab in Ranchi by sharing your arrival or departure details and vehicle preference. Confirm fare and availability before travel.","Airport cab booking"),
("outstation-taxi-from-ranchi","Outstation Taxi from Ranchi","Request an outstation taxi from Ranchi for your destination and travel date. One-way and return trip details can be discussed on WhatsApp.","Outstation travel requests"),
("local-taxi-in-ranchi","Local Taxi in Ranchi","Book a local taxi in Ranchi for city travel. Share your pickup, stops, date and preferred vehicle to request a quote.","Local city travel"),
("one-way-taxi-from-ranchi","One Way Taxi from Ranchi","Ask about one-way taxi journeys from Ranchi. Send your destination, date and vehicle preference for a fare quote.","One-way journey requests"),
("round-trip-taxi-from-ranchi","Round Trip Taxi from Ranchi","Plan a round-trip taxi from Ranchi. Share onward and return dates, destinations and vehicle choice for a quote.","Round-trip travel"),
("car-hire-in-ranchi","Car Hire in Ranchi","Hire a Sedan or SUV/Innova in Ranchi for your planned journey. Availability and fare are confirmed directly over WhatsApp.","Car hire enquiries"),
("ranchi-to-patna-taxi","Ranchi to Patna Taxi","Request a taxi for travel between Ranchi and Patna. Share your date, pickup point and Sedan or SUV/Innova preference for a quote.","Ranchi–Patna route enquiry"),
("ranchi-to-jamshedpur-taxi","Ranchi to Jamshedpur Taxi","Ask about taxi travel from Ranchi to Jamshedpur. Send your journey date and vehicle preference to confirm availability and fare.","Ranchi–Jamshedpur route enquiry"),
("ranchi-rent-a-car","Ranchi Rent a Car","Find car hire options in Ranchi for local and outstation journeys. Choose Sedan or SUV/Innova and request current pricing on WhatsApp.","Rent a car in Ranchi")
]

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    def set_password(self, password): self.password_hash = generate_password_hash(password)
    def check_password(self, password): return check_password_hash(self.password_hash, password)

class Booking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    service = db.Column(db.String(40), nullable=False)
    vehicle = db.Column(db.String(40), nullable=False)
    pickup = db.Column(db.String(200), nullable=False)
    destination = db.Column(db.String(200), nullable=False)
    travel_date = db.Column(db.String(20), nullable=False)
    travel_time = db.Column(db.String(20), nullable=False)
    passengers = db.Column(db.Integer, nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    notes = db.Column(db.Text)
    status = db.Column(db.String(30), default="Pending")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    customer = db.relationship("User", backref="bookings")

@login_manager.user_loader
def load_user(user_id): return db.session.get(User, int(user_id))

@app.context_processor
def inject_globals():
    return dict(owner=OWNER, phone=PHONE, email=EMAIL, address=ADDRESS)

@app.route("/")
def index():
    return render_template("index.html", pages=PAGES, today=date.today().isoformat())

@app.route("/<slug>")
def seo_page(slug):
    page = next((p for p in PAGES if p[0] == slug), None)
    if not page: abort(404)
    return render_template("seo_page.html", page=page, pages=PAGES)

@app.route("/booking-options")
def booking_options():
    return render_template("booking_options.html")

@app.route("/quick-book", methods=["GET", "POST"])
def quick_book():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        phone = request.form.get("phone", "").strip()
        service = request.form.get("service", "Local")
        vehicle = request.form.get("vehicle", "Sedan")
        pickup = request.form.get("pickup", "").strip()
        destination = request.form.get("destination", "").strip()
        travel_date = request.form.get("travel_date", "")
        travel_time = request.form.get("travel_time", "")
        if not all([name, phone, pickup, destination, travel_date, travel_time]):
            flash("Please complete all required fields.", "error")
        elif vehicle not in ["Sedan", "SUV / Innova"]:
            flash("Please select a valid vehicle.", "error")
        else:
            message = (
                f"Hello, I want to make a quick taxi booking.\n"
                f"Name: {name}\nPhone: {phone}\nService: {service}\n"
                f"Vehicle: {vehicle}\nPickup: {pickup}\nDestination: {destination}\n"
                f"Date: {travel_date}\nTime: {travel_time}"
            )
            return render_template("quick_booking_result.html", message=message)
    return render_template("quick_booking.html", today=date.today().isoformat())

@app.route("/signup", methods=["GET","POST"])
def signup():
    if current_user.is_authenticated: return redirect(url_for("dashboard"))
    if request.method == "POST":
        name=request.form.get("name","").strip(); email=request.form.get("email","").strip().lower()
        phone=request.form.get("phone","").strip(); password=request.form.get("password","")
        if not all([name,email,phone,password]) or len(password)<8:
            flash("Please complete all fields. Password must be at least 8 characters.","error")
        elif User.query.filter_by(email=email).first():
            flash("An account with this email already exists.","error")
        else:
            user=User(name=name,email=email,phone=phone); user.set_password(password)
            db.session.add(user); db.session.commit(); login_user(user)
            flash("Account created successfully.","success"); return redirect(url_for("dashboard"))
    return render_template("auth.html", mode="signup")

@app.route("/login", methods=["GET","POST"])
def login():
    if current_user.is_authenticated: return redirect(url_for("dashboard"))
    if request.method == "POST":
        user=User.query.filter_by(email=request.form.get("email","").strip().lower()).first()
        if user and user.check_password(request.form.get("password","")):
            login_user(user)
            next_url = request.args.get("next", "")
            if next_url.startswith("/") and not next_url.startswith("//"):
                return redirect(next_url)
            return redirect(url_for("admin" if user.is_admin else "dashboard"))
        flash("Invalid email or password.","error")
    return render_template("auth.html", mode="login")

@app.route("/logout")
@login_required
def logout():
    logout_user(); flash("You have been logged out.","success"); return redirect(url_for("index"))

@app.route("/book", methods=["GET","POST"])
@login_required
def book():
    if request.method == "POST":
        b=Booking(user_id=current_user.id, service=request.form.get("service","Local"),
          vehicle=request.form.get("vehicle","Sedan"), pickup=request.form.get("pickup","").strip(),
          destination=request.form.get("destination","").strip(), travel_date=request.form.get("travel_date",""),
          travel_time=request.form.get("travel_time",""), passengers=int(request.form.get("passengers","1")),
          phone=request.form.get("phone","").strip(), notes=request.form.get("notes","").strip())
        if not all([b.pickup,b.destination,b.travel_date,b.travel_time,b.phone]) or b.vehicle not in ["Sedan","SUV / Innova"]:
            flash("Please fill all required booking details.","error")
        else:
            db.session.add(b); db.session.commit()
            msg=f"Taxi booking request #{b.id}\nName: {current_user.name}\nService: {b.service}\nVehicle: {b.vehicle}\nPickup: {b.pickup}\nDestination: {b.destination}\nDate: {b.travel_date}\nTime: {b.travel_time}\nPassengers: {b.passengers}\nPhone: {b.phone}\nNotes: {b.notes or 'None'}"
            return render_template("whatsapp.html", booking=b, message=msg)
    return render_template("book.html", today=date.today().isoformat())

@app.route("/dashboard")
@login_required
def dashboard():
    bookings=Booking.query.filter_by(user_id=current_user.id).order_by(Booking.created_at.desc()).all()
    return render_template("dashboard.html", bookings=bookings)

@app.route("/booking/<int:booking_id>/cancel", methods=["POST"])
@login_required
def cancel_booking(booking_id):
    b=Booking.query.get_or_404(booking_id)
    if b.user_id != current_user.id and not current_user.is_admin: abort(403)
    if b.status in ["Pending","Confirmed"]:
        b.status="Cancelled"; db.session.commit(); flash("Booking cancelled.","success")
    return redirect(url_for("admin" if current_user.is_admin else "dashboard"))

@app.route("/admin")
@login_required
def admin():
    if not current_user.is_admin: abort(403)
    bookings=Booking.query.order_by(Booking.created_at.desc()).all()
    stats={
        "total": len(bookings),
        "pending": sum(1 for b in bookings if b.status == "Pending"),
        "confirmed": sum(1 for b in bookings if b.status == "Confirmed"),
        "completed": sum(1 for b in bookings if b.status == "Completed"),
        "cancelled": sum(1 for b in bookings if b.status in ["Cancelled", "Rejected"]),
    }
    return render_template("admin.html", bookings=bookings, stats=stats)

@app.route("/admin/booking/<int:booking_id>", methods=["POST"])
@login_required
def update_booking(booking_id):
    if not current_user.is_admin: abort(403)
    b=Booking.query.get_or_404(booking_id)
    status=request.form.get("status")
    if status in ["Pending","Confirmed","Completed","Cancelled","Rejected"]:
        b.status=status; db.session.commit(); flash("Booking status updated.","success")
    return redirect(url_for("admin"))

@app.route("/robots.txt")
def robots():
    return app.response_class("User-agent: *\\nAllow: /\\nSitemap: https://carrentalsinranchi.vercel.app/sitemap.xml\\n", mimetype="text/plain")

@app.route("/sitemap.xml")
def sitemap():
    urls=["https://carrentalsinranchi.vercel.app/"]+[f"https://carrentalsinranchi.vercel.app/{p[0]}" for p in PAGES]
    xml='<?xml version="1.0" encoding="UTF-8"?>\\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f"<url><loc>{u}</loc></url>" for u in urls)+"</urlset>"
    return app.response_class(xml, mimetype="application/xml")

@app.errorhandler(403)
def forbidden(e): return render_template("message.html", title="Access denied", message="You do not have permission to view this page."),403
@app.errorhandler(404)
def not_found(e): return render_template("message.html", title="Page not found", message="The page you requested could not be found."),404

with app.app_context():
    db.create_all()

if __name__ == "__main__":
    app.run(debug=True)
