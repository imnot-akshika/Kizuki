import pandas as pd
import sqlite3
import numpy as np
from sklearn.model_selection import TimeSeriesSplit
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, classification_report
from features import build_features, add_risk_label

conn = sqlite3.connect('kizuki.db')
df = pd.read_sql_query("SELECT * FROM daily_logs ORDER BY date", conn)
conn.close()

df = build_features(df)
df = add_risk_label(df)
df = df.dropna().reset_index(drop=True)

feature_cols = ['sleep_hours', 'sleep_hours_lag1', 'exercise_lag1', 'day_of_week']
X = df[feature_cols]
y = df['risk_day']

tscv = TimeSeriesSplit(n_splits=5)
all_cms = []

for fold, (train_idx, test_idx) in enumerate(tscv.split(X), start=1):
    X_train, X_test = X.iloc[train_idx], X.iloc[test_idx]
    y_train, y_test = y.iloc[train_idx], y.iloc[test_idx]

    # scale — same fit/transform discipline as train_model.py
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    # train + predict — same pattern as Day 8
    model = LogisticRegression()
    model.fit(X_train_scaled, y_train)
    y_pred = model.predict(X_test_scaled)

    cm = confusion_matrix(y_test, y_pred, labels=[0, 1])
    all_cms.append(cm)
    print(f"Fold {fold}: train={len(train_idx)} rows, test={len(test_idx)} rows")
    print(cm)
    print()

# combine all folds into one matrix — element-wise sum
combined_cm = np.sum(all_cms, axis=0)
print("Combined across all folds:")
print(combined_cm)