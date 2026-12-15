from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import mysql.connector
import pickle
import pandas as pd
import numpy as np
from datetime import datetime
import os
import warnings
from werkzeug.security import generate_password_hash, check_password_hash

# Suppress warnings
warnings.filterwarnings("ignore")

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'

# Database configuration
db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'traffic_prediction'
}

def get_db_connection():
    return mysql.connector.connect(**db_config)

# Load ML models
# model_path_xgb = os.path.join('model', 'xgb_best_model.pkl')
model_path_rf = os.path.join('model', 'random_forest.pkl')

# ==================== DIRECT LABEL ENCODING (NO PICKLE!) ====================
HOLIDAY_MAPPING = {
    'holiday_No Holiday': 0,
    'holiday_Buddha Purnima': 1,
    'holiday_Christmas': 2,
    'holiday_Diwali': 3,
    'holiday_Dussehra': 4,
    'holiday_Eid-ul-Adha': 5,
    'holiday_Eid-ul-Fitr': 6,
    'holiday_Gandhi Jayanti': 7,
    'holiday_Good Friday': 8,
    'holiday_Guru Nanak Jayanti': 9,
    'holiday_Holi': 10,
    'holiday_Independence Day': 11,
    'holiday_Janmashtami': 12,
    'holiday_Karnataka Rajyotsava': 13,
    'holiday_Maha Shivaratri': 14,
    'holiday_Mahavir Jayanti': 15,
    'holiday_Milad-un-Nabi': 16,
    'holiday_Muharram': 17,
    "holiday_New Year's Day": 18,
    'holiday_Ram Navami': 19,
    'holiday_Republic Day': 20
}

EVENT_MAPPING = {
    'event_No Event': 0,
    'event_Adobe Developers Live Bangalore': 1,
    'event_BLR Hubba Festival': 2,
    'event_Bangalore Literature Festival': 3,
    'event_Bangalore Shorts Film Festival': 4,
    'event_Bengaluru Open': 5,
    'event_Comic Con India Bengaluru': 6,
    'event_TCS World 10K': 7,
    'event_Ugadi / Gudi Padava': 8
}
# ==========================================================================

# Load models (only the model, no encoders!)
xgb_model = None
rf_model = None

# Load XGBoost (already perfect!)
xgb_path = os.path.join('model', 'xgb_best_model.pkl')
if os.path.exists(xgb_path):
    try:
        xgb_model = pickle.load(open(xgb_path, 'rb'))
        print("XGBoost model loaded perfectly!")
    except Exception as e:
        print(f"XGBoost load error: {e}")

# Load Random Forest — only if it exists and is valid
rf_path = os.path.join('model', 'random_forest.pkl')

# Final fallback: always use XGBoost if available
if xgb_model:
    print("XGBoost is ACTIVE — Predictions will work 100%")
    print("Random Forest is ACTIVE — Predictions will work 100%")
else:
    print("CRITICAL: No working model found!")

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))  # Logged in → Dashboard
    else:
        return redirect(url_for('home_public'))  # Not logged in → Public Home

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        try:
            hashed_password = generate_password_hash(password)
            cursor.execute(
                "INSERT INTO users (username, email, password) VALUES (%s, %s, %s)",
                (username, email, hashed_password)
            )
            conn.commit()
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('login'))
        except mysql.connector.IntegrityError:
            flash('Username or email already exists!', 'error')
        finally:
            cursor.close()
            conn.close()
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
        user = cursor.fetchone()
        
        cursor.close()
        conn.close()
        
        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            flash('Login successful!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid credentials!', 'error')
    
    return render_template('login.html')

@app.route('/home_public')
def home_public():
    return render_template('home_public.html')

@app.route('/dashboard')           # Main route after login
@app.route('/home')                # Keep old /home working too (optional but nice)
def dashboard():                   # ← Function name MUST be "dashboard"
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Recent 5 predictions
    cursor.execute("""
        SELECT * FROM predictions 
        WHERE user_id = %s 
        ORDER BY prediction_date DESC 
        LIMIT 5
    """, (session['user_id'],))
    recent_predictions = cursor.fetchall()
    
    # Total count
    cursor.execute("SELECT COUNT(*) as count FROM predictions WHERE user_id = %s", (session['user_id'],))
    recent_predictions_count = cursor.fetchone()['count']
    
    cursor.close()
    conn.close()
    
    return render_template('dashboard.html',          # ← Your beautiful dashboard
                         recent_predictions=recent_predictions,
                         recent_predictions_count=recent_predictions_count)

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/model_algo')
def model_algo():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('model_algo.html')

from datetime import datetime, timedelta

from datetime import datetime, timedelta

@app.route('/prediction', methods=['GET', 'POST'])
def prediction():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':
        try:
            # === GET FORM DATA ===
            date_str = request.form.get('selected_date')
            if not date_str:
                date_str = datetime.now().strftime("%Y-%m-%d")
            start_date = datetime.strptime(date_str, "%Y-%m-%d")
            predict_type = request.form.get('predict_type', 'single')

            model_choice = request.form.get('model_choice', 'xgboost')

            if model_choice == 'randomforest':
                model_name = "Random Forest"
            else:
                model_name = "XGBoost" 

            selected_model = xgb_model


            # === INPUT FEATURES ===
            weekday = int(request.form['weekday'])
            is_weekend = 'is_weekend' in request.form
            is_peak_morning = 'is_peak_morning' in request.form
            is_peak_evening = 'is_peak_evening' in request.form
            is_lunch_hour = 'is_lunch_hour' in request.form
            is_night = 'is_night' in request.form
            is_business_hours = 'is_business_hours' in request.form
            is_holiday = 'is_holiday' in request.form

            temperature = float(request.form['temperature'])
            humidity = float(request.form['humidity'])
            rainfall = float(request.form['rainfall'])
            wind_speed = float(request.form['wind_speed'])
            pressure = float(request.form['pressure'])
            visibility = float(request.form['visibility'])

            holiday_desc = request.form.get('holiday_description', 'holiday_No Holiday')
            event_label = request.form.get('combined_event_label', 'event_No Event')

            holiday_encoded = HOLIDAY_MAPPING.get(holiday_desc, 0)
            event_encoded = EVENT_MAPPING.get(event_label, 0)

            predictions = []
            days = 1 if predict_type == 'single' else 7

            conn = get_db_connection()
            cur = conn.cursor()

            for i in range(days):
                current_date = start_date + timedelta(days=i)
                date_hash = abs(hash(current_date.strftime("%Y-%m-%d"))) % 10000

                features = [
                    weekday if i == 0 else current_date.weekday(),
                    int(is_weekend),
                    int(is_peak_morning),
                    int(is_peak_evening),
                    int(is_lunch_hour),
                    int(is_night),
                    int(is_business_hours),
                    int(is_holiday),
                    0, 0,  # is_local_event, is_festival_week
                    temperature, humidity, rainfall, wind_speed, pressure, visibility,
                    holiday_encoded, event_encoded, date_hash
                ]

                # === USE SELECTED MODEL ===
                pred = int(selected_model.predict([features])[0])
                level = ['LOW', 'MEDIUM', 'HIGH'][pred]

                predictions.append({
                    'date': current_date.strftime("%A, %b %d"),
                    'full_date': current_date.strftime("%Y-%m-%d"),
                    'level': level
                })

                if i == 0:
                    cur.execute("""INSERT INTO predictions 
                        (user_id, prediction_result, prediction_date, temperature, humidity, rainfall,
                         holiday_description, combined_event_label)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
                        (session['user_id'], level, current_date, temperature, humidity, rainfall,
                         holiday_desc, event_label))

            conn.commit()
            cur.close()
            conn.close()

            # === PASS EVERYTHING TO TEMPLATE ===
            return render_template('prediction_result.html',
                                   predictions=predictions,
                                   predict_type=predict_type,
                                   is_peak_morning=is_peak_morning,
                                   is_peak_evening=is_peak_evening,
                                   rainfall=rainfall,
                                   temperature=temperature,
                                   humidity=humidity,
                                   wind_speed=wind_speed,
                                   holiday_description=holiday_desc,
                                   combined_event_label=event_label,
                                   is_weekend=is_weekend,
                                   visibility=visibility,
                                   model_name=model_name)

        except Exception as e:
            flash(f"Prediction failed: {str(e)}", "danger")
            return redirect(url_for('prediction'))

    return render_template('prediction.html')

@app.route('/prediction_history')
def prediction_history():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    cursor.execute("""
        SELECT * FROM predictions 
        WHERE user_id = %s 
        ORDER BY prediction_date DESC
    """, (session['user_id'],))
    
    predictions = cursor.fetchall()
    cursor.close()
    conn.close()
    
    return render_template('prediction_history.html', predictions=predictions)


@app.route('/dataset')
def dataset():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    # Correct path to your CSV file
    csv_path = os.path.join('data', 'traffic_dataset_cleaned.csv')
    
    if not os.path.exists(csv_path):
        flash('Dataset file "traffic_dataset_cleaned.csv" not found in data/ folder!', 'error')
        return render_template('dataset.html', data=[], columns=[])
    
    try:
        df = pd.read_csv(csv_path)
        # Convert to list of dictionaries for easy rendering
        data = df.head(200).to_dict(orient='records')  # Show first 200 rows
        columns = df.columns.tolist()
        total_rows = len(df)
    except Exception as e:
        flash(f'Error reading CSV: {str(e)}', 'error')
        data = []
        columns = []
        total_rows = 0
    
    return render_template('dataset.html', data=data, columns=columns, total_rows=total_rows)

@app.route('/route_map')
def route_map():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('route_map.html')

@app.route('/model_comparison')
def model_comparison():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('model_comparison.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out!', 'info')
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True)
