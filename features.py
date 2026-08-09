from sklearn.model_selection import TimeSeriesSplit
from sklearn.metrics import confusion_matrix
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
import numpy as np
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

def walk_forward_validate(df, feature_cols, n_splits=5):
    """Runs TimeSeriesSplit cross-validation and returns per-fold + combined
    confusion matrices. Diagnostic only — does not train the model used in production."""
    X = df[feature_cols]
    y = df['risk_day']

    tscv = TimeSeriesSplit(n_splits=n_splits)
    fold_results = []

    for fold, (train_idx, test_idx) in enumerate(tscv.split(X), start=1):
        X_train, X_test = X.iloc[train_idx], X.iloc[test_idx]
        y_train, y_test = y.iloc[train_idx], y.iloc[test_idx]

        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)

        model = LogisticRegression()
        model.fit(X_train_scaled, y_train)
        y_pred = model.predict(X_test_scaled)

        cm = confusion_matrix(y_test, y_pred, labels=[0, 1])
        fold_results.append({
            "fold": fold,
            "train_rows": len(train_idx),
            "test_rows": len(test_idx),
            "cm": cm.tolist()
        })

    combined_cm = np.sum([np.array(f["cm"]) for f in fold_results], axis=0).tolist()
    return fold_results, combined_cm

if __name__ == '__main__':
    result = build_features(df)
    result = add_risk_label(result)
    print(result[['date', 'exercise', 'mood', 'risk_day']].head(15))
    print(f"\nData ready for modelling? {is_data_ready(result)} ({len(result)} rows)")