from features import build_features, add_risk_label, is_data_ready
from flask import Flask, request, render_template
import pandas as pd
import sqlite3
import joblib

app = Flask(__name__)

def get_db():
    conn = sqlite3.connect('kizuki.db')
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/log', methods=['GET', 'POST'])
def log():
    if request.method == 'POST':
        date = request.form.get('date')
        if not date:
            return "error, date is required"
        sleep_hours = float(request.form.get('sleep_hours'))
        exercise = 1 if 'exercise' in request.form else 0
        if 'mood' in request.form:
            mood = int(request.form.get('mood'))
            if mood < 1 or mood > 5:
                return "error, mood must be between 1 and 5"
        else:
            return "error. Mood not given"
        work_hours = float(request.form.get('work_hours'))
        reading = 1 if 'reading' in request.form else 0

        # everything below here used to be a separate block outside the function
        # now it's indented inside "if request.method == 'POST':"
        # and uses the REAL variables parsed above, not fake ones
        conn = get_db()
        conn.execute("""
            INSERT OR REPLACE INTO daily_logs
            (date, sleep_hours, exercise, mood, work_hours, reading)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (date, sleep_hours, exercise, mood, work_hours, reading))
        conn.commit()
        conn.close()

        return "logged!"

    return render_template('log.html')

@app.route('/dashboard')
def dashboard():
    conn = get_db()
    logs = conn.execute("SELECT * FROM daily_logs ORDER BY date").fetchall()
    conn.close()

    total_days = len(logs)
    if len(logs) == 0:
        avg_mood = None
        avg_sleep = None
    else:
        moods = [log['mood'] for log in logs]
        avg_mood = sum(moods)/ len(moods)
        sleep = [log['sleep_hours'] for log in logs]
        avg_sleep = sum(sleep)/ len(sleep)

    return render_template('dashboard.html', logs=logs, total_days=total_days, avg_mood=avg_mood, avg_sleep=avg_sleep)

@app.route('/nudge')
def nudge():
    conn = get_db()
    logs = conn.execute("SELECT * FROM daily_logs ORDER BY date").fetchall()
    conn.close()

    df = pd.DataFrame(logs, columns=logs[0].keys())
    df = build_features(df)
    df = add_risk_label(df)

    if not is_data_ready(df):
        return f"Not enough data to make a prediction yet ({len(df)}/60 days logged)."

    model = joblib.load('model.pkl')
    scaler = joblib.load('scaler.pkl')

    feature_cols = ['sleep_hours', 'sleep_hours_lag1', 'exercise_lag1', 'day_of_week']

    latest_row = df.iloc[[-1]]
    X_today = latest_row[feature_cols]

    X_today_scaled = scaler.transform(X_today)

    prediction = model.predict(X_today_scaled)[0]

    return render_template('nudge.html', ready=True, risk=(prediction == 1))


if __name__ == '__main__':
    app.run(debug=True)