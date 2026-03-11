import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
import joblib
# Load dataset (CSV already download chesinadhi)
df = pd.read_csv("menstrual_cycle_dataset_with_factors.csv")

# ML features (FINAL)
features = [
    "Age",
    "BMI",
    "Stress Level",
    "Sleep Hours"
]

target = "Period Length"

df_ml = df[features + [target]]
df_ml = df_ml.apply(pd.to_numeric, errors="coerce")
df_ml = df_ml.fillna(df_ml.mean())

X = df_ml[features]
y = df_ml[target]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

model = LinearRegression()
model.fit(X_train, y_train)

joblib.dump(model, "menstrual_model.pkl")

print("✅ Model retrained with 4 features & saved")