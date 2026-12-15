-- This works in both MySQL and MariaDB
CREATE DATABASE IF NOT EXISTS traffic_prediction;
USE traffic_prediction;

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(100) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS predictions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    weekday INT,
    is_weekend BOOLEAN,
    is_peak_morning BOOLEAN,
    is_peak_evening BOOLEAN,
    is_lunch_hour BOOLEAN,
    is_night BOOLEAN,
    is_business_hours BOOLEAN,
    is_holiday BOOLEAN,
    temperature FLOAT,
    humidity FLOAT,
    rainfall FLOAT,
    wind_speed FLOAT,
    pressure FLOAT,
    visibility FLOAT,
    is_local_event BOOLEAN,
    is_festival_week BOOLEAN,
    holiday_description VARCHAR(255),
    combined_event_label VARCHAR(255),
    prediction_result ENUM('LOW', 'MEDIUM', 'HIGH') NOT NULL,
    prediction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);