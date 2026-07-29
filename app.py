from flask import Flask, request, render_template
import sqlite3

app = Flask(__name__)

def get_db():
    conn = sqlite3.connect('kizuki.db')
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/log', methods=['GET', 'POST'])
def log():
    if request.method == 'POST':
        date = request.form.get('date')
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

app.run()