import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.preprocessing import StandardScaler
from datetime import datetime, timedelta

# Generate synthetic data
def generate_synthetic_data(num_samples=1000):
    data = {
        'amount': np.random.uniform(10, 200, num_samples),
        'transaction_time': [datetime.now() - timedelta(days=np.random.randint(0, 30)) for _ in range(num_samples)],
        'merchant_id': np.random.randint(1000, 1010, num_samples),
        'location_lat': np.random.uniform(34, 42, num_samples),
        'location_lon': np.random.uniform(-118, -74, num_samples),
        'is_fraud': np.random.choice([0, 1], num_samples, p=[0.95, 0.05]) # 5% fraud rate
    }
    return pd.DataFrame(data)

# Preprocess the data
def preprocess_data(df):
    df['transaction_hour'] = df['transaction_time'].apply(lambda x: x.hour)
    df['transaction_day'] = df['transaction_time'].apply(lambda x: x.dayofweek)
    df = df.drop('transaction_time', axis=1)
    return df

# Train the model
def train_model(df):
    X = df.drop('is_fraud', axis=1)
    y = df['is_fraud']
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    scaler = StandardScaler()
    X_train = scaler.fit_transform(X_train)
    X_test = scaler.transform(X_test)

    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    print("Classification Report:\n", classification_report(y_test, y_pred))
    print("Confusion Matrix:\n", confusion_matrix(y_test, y_pred))

    return model, scaler

# Score a new transaction
def score_transaction(model, scaler, transaction_data):
    # transaction_data should be a dictionary with the same keys as the training data (except 'is_fraud')
    transaction_df = pd.DataFrame([transaction_data])
    transaction_df['transaction_hour'] = transaction_df['transaction_time'].apply(lambda x: x.hour)
    transaction_df['transaction_day'] = transaction_df['transaction_time'].apply(lambda x: x.dayofweek)
    transaction_df = transaction_df.drop('transaction_time', axis=1)

    scaled_transaction = scaler.transform(transaction_df)
    fraud_probability = model.predict_proba(scaled_transaction)[0, 1] # Probability of being fraud
    return fraud_probability

# Main execution
if __name__ == "__main__":
    # Generate and preprocess data
    data = generate_synthetic_data()
    processed_data = preprocess_data(data)

    # Train the model
    model, scaler = train_model(processed_data)

    # Example new transaction
    new_transaction = {
        'amount': 150,
        'transaction_time': datetime.now(),
        'merchant_id': 1005,
        'location_lat': 37.7749,
        'location_lon': -122.4194
    }

    # Score the new transaction
    fraud_score = score_transaction(model, scaler, new_transaction)
    print(f"Fraud Score: {fraud_score:.4f}")