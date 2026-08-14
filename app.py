from features import build_features, add_risk_label, is_data_ready, walk_forward_validate, find_patterns
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, classification_report
from flask import Flask, request, render_template, redirect, url_for, jsonify, Response
import pandas as pd
import sqlite3
import joblib
import csv
import io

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
            return render_template('log.html', active='log', error="Date is required.", values=request.form)

        sleep_hours = float(request.form.get('sleep_hours'))
        exercise = 1 if 'exercise' in request.form else 0

        if 'mood' in request.form:
            mood = int(request.form.get('mood'))
            if mood < 1 or mood > 5:
                return render_template('log.html', active='log', error="Mood must be between 1 and 5.", values=request.form)
        else:
            return render_template('log.html', active='log', error="Mood is required.", values=request.form)

        work_hours = float(request.form.get('work_hours'))
        reading = 1 if 'reading' in request.form else 0
        reflection = request.form.get('reflection')
        if not reflection:
            reflection = None  # Allow reflection to be optional

        conn = get_db()
        conn.execute("""
            INSERT OR REPLACE INTO daily_logs
            (date, sleep_hours, exercise, mood, work_hours, reading, reflection)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (date, sleep_hours, exercise, mood, work_hours, reading, reflection))
        conn.commit()
        conn.close()

        return redirect(url_for('dashboard'))

    return render_template('log.html', active='log')

@app.route('/dashboard')
def dashboard():
    conn = get_db()
    logs = conn.execute("SELECT * FROM daily_logs ORDER BY date").fetchall()
    conn.close()

    return render_template('dashboard.html', logs=logs, active='dashboard')

@app.route('/api/dashboard-data')
def dashboard_data():
    conn = get_db()
    df = pd.read_sql_query("SELECT * FROM daily_logs ORDER BY date", conn)
    conn.close()

    if len(df) == 0:
        return jsonify({"total_days": 0, "series": []})

    longest_streak, running = 0, 0
    for val in df['exercise']:
        running = running +1 if val == 1 else 0
        longest_streak = max(longest_streak, running)

    current_streak = 0
    for val in reversed(df['exercise'].tolist()):
        if val == 1:
            current_streak += 1
        else:
            break

    range_choice = request.args.get('range', 'all')
    df['date'] = pd.to_datetime(df['date'])

    if range_choice == 'week':
        cutoff = pd.Timestamp.now() - pd.Timedelta(days=7)
        filtered = df[df['date'] >= cutoff]
    elif range_choice == 'month':
        cutoff = pd.Timestamp.now() - pd.Timedelta(days=30)
        filtered = df[df['date'] >= cutoff]
    else:
        filtered = df

    if len(filtered) == 0:
        return jsonify({
            "total_days": 0,
            "range": range_choice,
            "current_streak": current_streak,
            "longest_streak": longest_streak,
            "series": [],
            "patterns": []
        })

    avg_mood = round(filtered['mood'].mean(), 2)
    avg_sleep = round(filtered['sleep_hours'].mean(), 2)
    best_idx = filtered['mood'].idxmax()
    best_day = {"date": filtered.loc[best_idx, 'date'].strftime('%Y-%m-%d'), "mood": int(filtered.loc[best_idx, 'mood'])}
    patterns = find_patterns(filtered)

    return jsonify({
        "total_days": len(filtered),
        "range": range_choice,
        "avg_mood": avg_mood,
        "avg_sleep": avg_sleep,
        "current_streak": current_streak,
        "longest_streak": longest_streak,
        "best_day": best_day,
        "series": filtered[['date', 'mood', 'sleep_hours', 'exercise']].assign(
            date=filtered['date'].dt.strftime('%Y-%m-%d')
        ).to_dict(orient='records'),
        "patterns": patterns
    })

@app.route('/nudge')
def nudge():
    conn = get_db()
    logs = conn.execute("SELECT * FROM daily_logs ORDER BY date").fetchall()
    conn.close()

    df = pd.DataFrame(logs, columns=logs[0].keys())
    df = build_features(df)
    df = add_risk_label(df)

    last_reflection = None
    last_reflection_date = None
    if len(df) > 0:
        latest_entry = df.iloc[-1]
        if pd.notna(latest_entry['reflection']):
            last_reflection = latest_entry['reflection']
            last_reflection_date = latest_entry['date'].strftime('%b %d')

    if not is_data_ready(df):
        return render_template('nudge.html', active='nudge', ready=False, rows_logged=len(df), min_rows=60,
                               last_reflection=last_reflection, last_reflection_date=last_reflection_date)

    model = joblib.load('model.pkl')
    scaler = joblib.load('scaler.pkl')

    feature_cols = ['sleep_hours', 'sleep_hours_lag1', 'exercise_lag1', 'day_of_week']

    latest_row = df.iloc[[-1]]
    X_today = latest_row[feature_cols]
    X_today_scaled = scaler.transform(X_today)

    prediction = model.predict(X_today_scaled)[0]

    return render_template('nudge.html', active='nudge', ready=True, risk=(prediction == 1),
                           last_reflection=last_reflection, last_reflection_date=last_reflection_date)

@app.route('/retrain')
def retrain():
    conn = get_db()
    df = pd.read_sql_query("SELECT * FROM daily_logs ORDER BY date", conn)
    conn.close()

    df = build_features(df)
    df = add_risk_label(df)
    df = df.dropna().reset_index(drop=True)

    split_index = int(len(df) * 0.8)
    train = df.iloc[:split_index]
    test = df.iloc[split_index:]

    feature_cols = ['sleep_hours', 'sleep_hours_lag1', 'exercise_lag1', 'day_of_week']
    X_train = train[feature_cols]
    y_train = train['risk_day']
    X_test = test[feature_cols]
    y_test = test['risk_day']

    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    model = LogisticRegression()
    model.fit(X_train_scaled, y_train)

    y_pred = model.predict(X_test_scaled)

    cm = confusion_matrix(y_test, y_pred, labels=[0, 1]).tolist()
    report = classification_report(y_test, y_pred, labels=[0, 1], output_dict=True, zero_division=0)
    fold_results, combined_cm = walk_forward_validate(df, feature_cols, n_splits=5)

    joblib.dump(model, 'model.pkl')
    joblib.dump(scaler, 'scaler.pkl')

    return render_template(
        'retrain.html',
        active='retrain',
        rows_used=len(df),
        train_rows=len(train),
        test_rows=len(test),
        cm=cm,
        report=report,
        fold_results=fold_results,
        combined_cm=combined_cm
    )

@app.route('/export')
def export():
    conn = get_db()
    logs = conn.execute("SELECT * FROM daily_logs ORDER BY date").fetchall()
    conn.close()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['date', 'sleep_hours', 'exercise', 'mood', 'work_hours', 'reading', 'reflection'])
    for log in logs:
        writer.writerow([log['date'], log['sleep_hours'], log['exercise'], log['mood'], log['work_hours'], log['reading'], log['reflection']])

    return Response(
        output.getvalue(),
        mimetype='text/csv',
        headers={'Content-Disposition': 'attachment; filename=kizuki_export.csv'}
    )

@app.route('/reflections')
def reflections():
    conn = get_db()
    reflections = conn.execute("SELECT date, reflection FROM daily_logs WHERE reflection IS NOT NULL ORDER BY date DESC").fetchall()
    conn.close()

    return render_template('reflections.html', active='reflections', reflections=reflections)

if __name__ == '__main__':
    app.run(debug=True)