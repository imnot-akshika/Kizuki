import pandas as pd
import sqlite3
from sklearn.preprocessing import StandardScaler
from features import build_features, add_risk_label
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, classification_report

# --- Load Raw Data ---
conn = sqlite3.connect('kizuki.db')
df = pd.read_sql_query("SELECT * FROM daily_logs ORDER BY date", conn)
conn.close()

# --- Build Features + Labels ---
df = build_features(df)
df = add_risk_label(df)

# --- Step 1: Drop NaN rows (from lag/rolling features) ---
df = df.dropna().reset_index(drop=True)

# --- Step 2: Time-based split (NO SHUFFLING) ---
split_index = int(len(df) * 0.8)
train = df.iloc[:split_index]
test = df.iloc[split_index:]

# --- Step 3: Select feature columns and label ---
feature_cols = ['sleep_hours', 'sleep_hours_lag1', 'exercise_lag1', 'day_of_week']
X_train = train[feature_cols]
y_train = train['risk_day']
X_test = test[feature_cols]
y_test = test['risk_day']

# --- Step 4: Scale — fit on train only, transform both ---
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# --- Sanity check ---
print(f"X_train: {X_train_scaled.shape}, X_test: {X_test_scaled.shape}")
print(f"Train date range: {train['date'].min()} to {train['date'].max()}")
print(f"Test date range: {test['date'].min()} to {test['date'].max()}")

# --- Class balance check (do this BEFORE trusting any metric) ---
print("\nTrain class balance:")
print(y_train.value_counts())
print("\nTest class balance:")
print(y_test.value_counts())

# --- Train baseline model ---
model = LogisticRegression()
model.fit(X_train_scaled, y_train)

# --- Predict and evaluate ---
y_pred = model.predict(X_test_scaled)

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_pred))
print("\nClassification Report:")
print(classification_report(y_test, y_pred))

# --- Your honest interpretation ---
# The model failed to correctly identify either of the 2 actual risk days in the
# test set (recall = 0.00 for class 1), and overall accuracy (50%) is worse than
# simply always predicting "no risk" (which would've scored ~67% on this test set).
# With only 6 positive examples in training and 2 in test, this isn't evidence the
# approach is flawed - it's evidence there isn't enough data yet for the model to
# learn the pattern, exactly as expected at 28 total rows. This baseline should be
# revisited once is_data_ready() returns True.

import joblib
joblib.dump(model, 'model.pkl')
joblib.dump(scaler, 'scaler.pkl')