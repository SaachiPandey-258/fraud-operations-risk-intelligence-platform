import pandas as pd
import sqlite3
import joblib

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report
from sklearn.metrics import confusion_matrix
from sklearn.metrics import accuracy_score

print("Loading dataset...")

df = pd.read_csv("data/transactions.csv")
print(df["isFraud"].value_counts())

print("Dataset Shape:", df.shape)

# --------------------------------
# SQL DATABASE
# --------------------------------

print("Creating SQL database...")

conn = sqlite3.connect("fraud.db")

df.to_sql(
    "transactions",
    conn,
    if_exists="replace",
    index=False
)

# --------------------------------
# FEATURE ENGINEERING
# --------------------------------

df["sender_diff"] = (
    df["oldbalanceOrg"]
    - df["newbalanceOrig"]
)

df["receiver_diff"] = (
    df["newbalanceDest"]
    - df["oldbalanceDest"]
)

# --------------------------------
# REMOVE UNUSED COLUMNS
# --------------------------------

df.drop(
    columns=[
        "nameOrig",
        "nameDest",
        "isFlaggedFraud"
    ],
    inplace=True
)

# --------------------------------
# ONE HOT ENCODING
# --------------------------------

df = pd.get_dummies(
    df,
    columns=["type"]
)

# --------------------------------
# IMPORTANT
# SAMPLE FOR TRAINING
# --------------------------------

print("Creating training sample...")

fraud = df[df["isFraud"] == 1]

normal = df[df["isFraud"] == 0].sample(
    n=50000,
    random_state=42
)

sample_df = pd.concat(
    [fraud, normal]
)

print("Sample Shape:", sample_df.shape)

# --------------------------------
# FEATURES
# --------------------------------

X = sample_df.drop(
    "isFraud",
    axis=1
)

y = sample_df["isFraud"]

# --------------------------------
# TRAIN TEST SPLIT
# --------------------------------

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42
)

# --------------------------------
# MODEL
# --------------------------------

print("Training model...")

model = RandomForestClassifier(
    n_estimators=100,
    random_state=42,
    n_jobs=-1
)

model.fit(
    X_train,
    y_train
)

# --------------------------------
# EVALUATION
# --------------------------------

pred = model.predict(X_test)

print("\nAccuracy")
print(
    accuracy_score(
        y_test,
        pred
    )
)

print("\nClassification Report")
print(
    classification_report(
        y_test,
        pred
    )
)

print("\nConfusion Matrix")
print(
    confusion_matrix(
        y_test,
        pred
    )
)

# --------------------------------
# SAVE MODEL
# --------------------------------

joblib.dump(
    model,
    "models/fraud_model.pkl"
)

joblib.dump(
    list(X.columns),
    "models/columns.pkl"
)

print("Model Saved Successfully")