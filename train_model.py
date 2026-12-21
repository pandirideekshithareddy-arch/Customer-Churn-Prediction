
import pandas as pd
import os
import joblib

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

# 1. Load dataset
data = pd.read_csv("dataset/Telco-Customer-Churn.csv")

print("Dataset loaded successfully!")
print(data.head())

# 2. Remove customer ID
data.drop("customerID", axis=1, inplace=True)

# 3. Convert TotalCharges into numeric
data["TotalCharges"] = pd.to_numeric(
    data["TotalCharges"], errors="coerce"
)

# 4. Remove missing values
data.dropna(inplace=True)

# 5. Convert categorical data into numbers
data = pd.get_dummies(data, drop_first=True)

# 6. Separate input and output
X = data.drop("Churn_Yes", axis=1)
y = data["Churn_Yes"]

# 7. Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# 8. Train model
model = RandomForestClassifier(
    n_estimators=100,
    random_state=42,
    class_weight="balanced"
)

model.fit(X_train, y_train)

# 9. Test model
predictions = model.predict(X_test)

print("\nModel Training Completed!")
print("Accuracy:", round(accuracy_score(y_test, predictions) * 100, 2), "%")
print("\nClassification Report:")
print(classification_report(y_test, predictions))
print("\nConfusion Matrix:")
print(confusion_matrix(y_test, predictions))

# 10. Save model
os.makedirs("models", exist_ok=True)

joblib.dump(model, "models/churn_model.pkl")
joblib.dump(list(X.columns), "models/feature_columns.pkl")

print("\nModel saved successfully!")
