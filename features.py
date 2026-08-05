import pandas as pd
import sqlite3

conn = sqlite3.connect('kizuki.db')
df = pd.read_sql_query("SELECT * FROM daily_logs ORDER BY date", conn)
conn.close()

def build_features(df):
    df = df.copy()
    df['date'] = pd.to_datetime(df['date'])
    df = df.sort_values('date').reset_index(drop=True)
    df['sleep_hours_lag1'] = df['sleep_hours'].shift(1)
    df['exercise_lag1'] = df['exercise'].shift(1)
    df['mood_roll3'] = df['mood'].rolling(window=3).mean()
    df['day_of_week'] = df['date'].dt.dayofweek
    return df

def add_risk_label(df):
    df = df.copy()
    df['risk_day'] = ((df['exercise'] == 0) & (df['mood'] <= 2)).astype(int)
    return df

def is_data_ready(df, min_rows=20):
    if len(df) < min_rows:
        return False
    return True

if __name__ == '__main__':
    result = build_features(df)
    result = add_risk_label(result)
    print(result[['date', 'exercise', 'mood', 'risk_day']].head(15))
    print(f"\nData ready for modelling? {is_data_ready(result)} ({len(result)} rows)")