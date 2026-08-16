import pandas as pd
import sqlite3
from features import build_features, add_risk_label, is_data_ready, find_patterns, prepare_training_data, walk_forward_validate

conn = sqlite3.connect('kizuki.db')
df = pd.read_sql_query("SELECT * FROM daily_logs ORDER BY date", conn)
conn.close()

df = prepare_training_data(df)

print(f"Total rows after dropna: {len(df)}")

split_index = int(len(df) * 0.8)
train = df.iloc[:split_index]
test = df.iloc[split_index:]

print(f"Train rows: {len(train)}, Test rows: {len(test)}")
print("\nTrain risk_day counts:")
print(train['risk_day'].value_counts())
print("\nTest risk_day counts:")
print(test['risk_day'].value_counts())