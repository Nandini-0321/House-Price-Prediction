import json
import os
from flask import Flask, request, jsonify, render_template
import logging

from services.prediction_service import prediction_service
from analytics import get_investment_score, future_price_prediction
from model_training import train_dual_models
from database.db import db
from auth.auth_service import bcrypt, register_user, authenticate_user
from flask_jwt_extended import JWTManager, jwt_required, get_jwt_identity

app = Flask(__name__)
# DB & Auth Config
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///houseiq.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JWT_SECRET_KEY'] = 'super-secret-key-pro'

db.init_app(app)
bcrypt.init_app(app)
jwt = JWTManager(app)

logging.basicConfig(level=logging.INFO)

with app.app_context():
    db.create_all()

@app.route('/')
def dashboard():
    return render_template('dashboard.html')


@app.route('/compare', methods=['GET', 'POST'])
def compare():
    if request.method == 'POST':
        # Dummy comparison API
        data = request.get_json()
        return jsonify({"success": True, "diff": "Property matching successful"})
    return render_template('compare.html')

@app.route('/portfolio')
def portfolio():
    return render_template('portfolio.html')

@app.route('/preferences')
def preferences():
    return render_template('preferences.html')

@app.route('/predict-price', methods=['POST'])
def predict_price():
    data = request.get_json()
    try:
        res = prediction_service.predict(data, target='price')
        if "error" in res:
             return jsonify({"success": False, "error": res["error"]}), 400
        return jsonify({"success": True, "data": res}), 200
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 400

@app.route('/predict-rent', methods=['POST'])
def predict_rent():
    data = request.get_json()
    try:
        res = prediction_service.predict(data, target='rent')
        if "error" in res:
             return jsonify({"success": False, "error": res["error"]}), 400
        return jsonify({"success": True, "data": res}), 200
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 400

@app.route('/analytics', methods=['POST'])
def get_analytics():
    data = request.get_json()
    price = data.get('price', 0)
    rent = data.get('rent', 0)
    city = data.get('city')
    
    investment = get_investment_score(price, rent)
    future = future_price_prediction(price)
    
    # Add city average comparison if city is provided
    city_avg = None
    city_avg_sqft = None
    if city and os.path.exists('models/analytics_data.json'):
        with open('models/analytics_data.json', 'r') as f:
            analytics_data = json.load(f)
            city_stats = analytics_data['city_averages'].get(city, {})
            city_avg = city_stats.get('city_avg_price')
            city_avg_sqft = city_stats.get('city_avg_sqft')
    
    return jsonify({
        "success": True,
        "data": {
            "investment_score": investment,
            "future_projections": future,
            "city_avg_comparison": city_avg,
            "city_avg_sqft": city_avg_sqft
        }
    })

@app.route('/train', methods=['POST'])
def train():
    try:
        metrics = train_dual_models()
        if not metrics:
            return jsonify({"error": "Training failed"}), 500
            
        prediction_service.load_models()
        return jsonify({"success": True, "metrics": metrics}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/locations', methods=['GET'])
def locations():
    # Provide location dictionary for frontend search bar from analytics data
    if os.path.exists('models/analytics_data.json'):
        with open('models/analytics_data.json', 'r') as f:
            analytics_data = json.load(f)
            locs = {city: stats['localities'] for city, stats in analytics_data['city_averages'].items()}
            return jsonify({"success": True, "data": locs})
    
    # Fallback if no data yet
    return jsonify({"success": False, "error": "Analytics data not found. Please train model."})

if __name__ == '__main__':
    # Start on 5001 to prevent conflicts with previously running app
    app.run(debug=True, port=5001)
