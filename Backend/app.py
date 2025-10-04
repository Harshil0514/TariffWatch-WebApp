import os
import json
from flask import Flask, jsonify, send_from_directory, request, redirect, url_for, flash, render_template
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from flask_cors import CORS

# --- App Initialization and Configuration ---
app = Flask(__name__,
            static_folder='../',
            static_url_path='',
            template_folder='../templates')
CORS(app)

app.config['SECRET_KEY'] = 'a_super_secret_key_change_this'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:////home/HarshilGehlotDev/TariffWatch-WebApp/Backend/users.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

DATA_DIR = os.path.join(os.path.dirname(__file__), '../data')

# --- Database Model Definition ---
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password_hash = db.Column(db.String(150), nullable=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


# --- Main Routing Logic ---
@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('index.html')


# --- User Authentication Routes (with Flash Messages) ---
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')

        # THIS IS THE NEW CHECK
        if not username:
            flash('A username is required.')
            return redirect(url_for('signup'))

        user_by_email = User.query.filter_by(email=email).first()
        user_by_username = User.query.filter_by(username=username).first()

        if user_by_email:
            flash('That email address is already registered.')
            return redirect(url_for('signup'))
        if user_by_username:
            flash('That username is already taken.')
            return redirect(url_for('signup'))

        new_user = User(username=username, email=email)
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()
        login_user(new_user)
        return redirect(url_for('dashboard'))
    return render_template('signup.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user = User.query.filter_by(email=email).first()
        if not user or not user.check_password(password):
            flash('No account found. Please check your details or sign up.')
            return redirect(url_for('login'))
        login_user(user)
        return redirect(url_for('dashboard'))
    return render_template('login.html')


@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))


@app.route('/api/status')
@login_required
def status():
    if current_user.is_authenticated:
        return jsonify({"logged_in": True, "user_name": current_user.username})
    else:
        return jsonify({"logged_in": False})


# --- Dashboard API Endpoints ---
@app.route('/api/gainers-losers/<country>')
# ... (rest of your API routes remain the same) ...
def get_gainers_losers(country):
    filepath = os.path.join(DATA_DIR, f'{country.lower()}_data.json')
    if os.path.exists(filepath):
        with open(filepath, 'r') as f: data = json.load(f)
        return jsonify(data)
    else:
        return jsonify({"error": "Data not found for this country"}), 404
@app.route('/api/chart/usa-india')
def get_usa_india_chart_data():
    data = {"labels": ["Electronics", "Automotive", "Textiles", "Pharma", "Steel"], "values": [15, 25, 50, 100, 50]}
    return jsonify(data)
@app.route('/api/chart/global-trends')
def get_global_trends_chart_data():
    data = {"labels": ["2020", "2021", "2022", "2023", "2024", "2025"], "values": [4.5, 4.2, 5.0, 4.8, 5.5, 5.2]}
    return jsonify(data)
@app.route('/api/map/tariff-rates')
def get_tariff_map_data():
    data = {"AFG": 7.1, "AGO": 10.9, "ALB": 2.4, "ARE": 4.8, "ARG": 12.8, "ARM": 5.9,
        "AUS": 2.6, "AUT": 3.2, "AZE": 8.0, "BDI": 23.3, "BEL": 3.2, "BEN": 12.0,
        "BFA": 12.0, "BGD": 25.5, "BGR": 3.2, "BHS": 18.7, "BIH": 7.4, "BLR": 6.3,
        "BLZ": 10.7, "BOL": 9.1, "BRA": 13.1, "BRN": 0.2, "BTN": 23.0, "BWA": 6.6,
        "CAF": 18.9, "CAN": 3.1, "CHE": 2.0, "CHL": 1.1, "CHN": 7.6, "CIV": 12.1,
        "CMR": 18.9, "COD": 14.5, "COG": 18.9, "COL": 7.0, "CRI": 5.5, "CUB": 9.0,
        "CYP": 3.2, "CZE": 3.2, "DEU": 3.2, "DJI": 21.6, "DNK": 3.2, "DOM": 7.9,
        "DZA": 15.1, "ECU": 9.6, "EGY": 10.9, "ERI": 11.5, "ESP": 3.2, "EST": 3.2,
        "ETH": 17.5, "FIN": 3.2, "FJI": 11.8, "FRA": 3.2, "GAB": 18.9, "GBR": 2.5,
        "GEO": 0.8, "GHA": 12.8, "GIN": 11.9, "GMB": 13.7, "GNB": 12.0, "GRC": 3.2,
        "GTM": 5.0, "GUY": 11.9, "HND": 5.7, "HRV": 3.2, "HTI": 3.1, "HUN": 3.2,
        "IDN": 8.1, "IND": 13.8, "IRL": 3.2, "IRN": 20.3, "IRQ": 5.5, "ISL": 1.2,
        "ISR": 2.9, "ITA": 3.2, "JAM": 13.8, "JOR": 6.9, "JPN": 2.5, "KAZ": 6.5,
        "KEN": 12.7, "KGZ": 4.8, "KHM": 11.2, "KOR": 8.1, "KWT": 4.7, "LAO": 8.5,
        "LBN": 5.4, "LBR": 15.3, "LBY": 20.0, "LKA": 10.7, "LSO": 6.6, "LTU": 3.2,
        "LUX": 3.2, "LVA": 3.2, "MAR": 11.7, "MDA": 5.8, "MDG": 10.9, "MEX": 5.6,
        "MKD": 4.8, "MLI": 12.0, "MMR": 7.2, "MNE": 5.5, "MNG": 5.0, "MOZ": 8.0,
        "MRT": 12.3, "MUS": 1.8, "MWI": 11.5, "MYS": 5.6, "NAM": 6.6, "NER": 12.0,
        "NGA": 12.1, "NIC": 5.0, "NLD": 3.2, "NOR": 2.2, "NPL": 12.8, "NZL": 1.9,
        "OMN": 5.3, "PAK": 12.1, "PAN": 7.0, "PER": 2.3, "PHL": 6.3, "PNG": 4.6,
        "POL": 3.2, "PRT": 3.2, "PRY": 10.7, "QAT": 4.7, "ROU": 3.2, "RUS": 6.7,
        "RWA": 13.6, "SAU": 4.9, "SDN": 18.1, "SEN": 12.0, "SGP": 0.0, "SLE": 13.3,
        "SLV": 5.2, "SOM": 9.6, "SRB": 5.7, "SUR": 9.2, "SVK": 3.2, "SVN": 3.2,
        "SWE": 3.2, "SWZ": 6.6, "SYR": 15.0, "TCD": 18.9, "TGO": 12.0, "THA": 9.7,
        "TJK": 7.7, "TKM": 6.1, "TTO": 9.5, "TUN": 17.5, "TUR": 6.2, "TZA": 12.1,
        "UGA": 12.7, "UKR": 2.7, "URY": 10.7, "USA": 2.8, "UZB": 10.0, "VEN": 12.2,
        "VNM": 9.5, "YEM": 5.7, "ZAF": 7.6, "ZMB": 13.3, "ZWE": 16.5
}
    return jsonify(data)


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, port=5000)