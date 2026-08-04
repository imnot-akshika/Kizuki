import pandas as pd
import sqlite3
import matplotlib.pyplot as plt

conn = sqlite3.connect('kizuki.db')
df = pd.read_sql_query("SELECT * FROM daily_logs ORDER BY date", conn)
conn.close()

df['date'] = pd.to_datetime(df['date'])
plt.style.use('dark_background')

# --- Plot 1: mood over time ---
plt.figure()
plt.plot(df['date'], df['mood'], color="#FFAE00")
plt.title("Mood Over Time")
plt.savefig('mood_over_time.png')

# --- Plot 2: sleep vs exercise ---
plt.figure()
df.boxplot(column='sleep_hours', by='exercise', color="#FF00BF")
plt.title("Sleep Hours: Exercise vs No Exercise")
plt.savefig('sleep_vs_exercise.png')

# --- Plot 3: average mood by day of week ---
df['day_of_week'] = df['date'].dt.day_name()
df.groupby('day_of_week')['mood'].mean().plot(kind='bar', color="#00AEFF")
plt.title("Average Mood by Day of Week")
plt.savefig('mood_by_weekday.png')