import sqlite3
import random
from datetime import date, timedelta

conn = sqlite3.connect('kizuki.db')

start_date = date(2026, 6, 1)
num_days = 30

for i in range(num_days):
    current_date = start_date + timedelta(days=i)
    date_str = current_date.strftime('%Y-%m-%d')

    # --- fill these in with randomized-but-plausible values ---
    sleep_hours = round(random.uniform(4.5, 9.0), 1)
    exercise = random.choice([0, 1])
    mood = random.randint(1, 5)
    work_hours = round(random.uniform(0, 10), 1)
    reading = random.choice([0, 1])

    conn.execute("""
        INSERT OR REPLACE INTO daily_logs
        (date, sleep_hours, exercise, mood, work_hours, reading)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (date_str, sleep_hours, exercise, mood, work_hours, reading))

conn.commit()
conn.close()
print(f"Seeded {num_days} days of data.")