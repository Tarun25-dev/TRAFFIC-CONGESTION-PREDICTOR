# Traffic Congestion Level Prediction

Predicts hourly traffic congestion (**Low / Medium / High**) for Bangalore using temporal, weather and event-based features, with a Flask web app for interactive predictions.

Based on our IEEE ICSEDIS 2026 paper: *"Traffic Congestion Level Prediction Using Temporal, Weather, and Event Based Features"*.

## Highlights

- Multi-stream features: time of day, weather, holidays and local events
- Four models compared: Logistic Regression, SVM, Random Forest, XGBoost
- **XGBoost: 99.14% accuracy**, Random Forest: 98.69% (80/20 split)
- Web app with user login, single-day and 7-day predictions, and prediction history

## Demo

- [Execution Video](https://drive.google.com/file/d/15joI3yAwe03ICgRdILHVx_kip1dZO5nA/view?usp=sharing)
- [Server Setup Video](https://drive.google.com/file/d/1_-2mDWbZjYZmANzHygqYh8NGOr0vJLis/view?usp=sharing)

## Dataset

Structured synthetic hourly dataset for Bangalore, 2024 (8,761 records).

| Group | Features |
|---|---|
| Temporal | weekday, weekend, morning/evening peak, lunch hour, night, business hours |
| Weather | temperature, humidity, rainfall, wind speed, pressure, visibility |
| Events | holiday (21 categories), local event (9 categories), festival week |

**Target classes:** Low (5,368), Medium (3,116), High (277).

## Model Results

| Model | Accuracy |
|---|---|
| Logistic Regression | 61.84% |
| SVM (RBF) | 61.84% |
| Random Forest | 98.69% |
| **XGBoost** | **99.14%** |

## Web Application

- Register / login (hashed passwords)
- Dashboard with recent predictions
- Congestion prediction for a single day or the next 7 days
- Prediction history
- Dataset viewer, model details and route map pages

## Tech Stack

Python · Flask · MySQL · scikit-learn · XGBoost · pandas · NumPy · HTML/CSS (Jinja2)

## Project Structure

```
TRAFFIC CONGESTION PREDICTOR/
├── CODE/
│   ├── BACKEND/              # EDA and model training notebooks, datasets, trained models
│   └── FRONTEND/             # Flask app (app.py, templates, static, db.sql, model/, data/)
├── DOCUMENT/                 # Project reports
├── ICSEDIS IEEE conference/  # Research paper
└── PPT/                      # Final presentation
```

## Getting Started

**Prerequisites:** Python 3.9+, MySQL

```bash
git clone https://github.com/Tarun25-dev/TRAFFIC-CONGESTION-PREDICTOR.git
cd "TRAFFIC-CONGESTION-PREDICTOR/TRAFFIC CONGESTION PREDICTOR/CODE/FRONTEND"

pip install flask mysql-connector-python pandas numpy scikit-learn xgboost
```

1. Create the database: run `db.sql` in MySQL.
2. Update the `db_config` values in `app.py` (host, user, password).
3. Start the app:
   ```bash
   python app.py
   ```
4. Open `http://127.0.0.1:5000`

## Team

Department of CSE (Data Science), Santhiram Engineering College (Autonomous), Nandyal, affiliated to JNTUA.

- B. Venkata Charan Kumar
- N. Venkatesh Naik
- Kodiganti Tharun Kumar
- Shaik Nabi Rasool
- Sankala Jaswanth
- Vankam Kumaraswamy
