import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier

def train_models(df, features, target):
    data = df[features + [target]].dropna(subset=[target]).copy()
    X, y = data[features], data[target].astype(str)
    if y.nunique() < 2:
        raise ValueError("Target must contain at least two classes.")
    numeric = X.select_dtypes(include="number").columns.tolist()
    categorical = [c for c in X.columns if c not in numeric]
    transformers = []
    if numeric:
        transformers.append(("num", Pipeline([("imputer", SimpleImputer(strategy="median")),
                                                ("scaler", StandardScaler())]), numeric))
    if categorical:
        transformers.append(("cat", Pipeline([("imputer", SimpleImputer(strategy="most_frequent")),
                                                ("onehot", OneHotEncoder(handle_unknown="ignore"))]), categorical))
    prep = ColumnTransformer(transformers)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=42, stratify=y)
    models = {
        "Logistic Regression": LogisticRegression(max_iter=1000),
        "Decision Tree": DecisionTreeClassifier(max_depth=5, random_state=42),
        "Random Forest (Ensemble)": RandomForestClassifier(n_estimators=150, random_state=42, class_weight="balanced")
    }
    rows, reports = [], {}
    for name, model in models.items():
        pipe = Pipeline([("preprocessing", prep), ("model", model)])
        pipe.fit(X_train, y_train)
        pred = pipe.predict(X_test)
        rows.append({"Model": name, "Accuracy": round(accuracy_score(y_test, pred), 3),
                     "Precision": round(precision_score(y_test, pred, average="weighted", zero_division=0), 3),
                     "Recall": round(recall_score(y_test, pred, average="weighted", zero_division=0), 3),
                     "F1-score": round(f1_score(y_test, pred, average="weighted", zero_division=0), 3)})
        reports[name] = classification_report(y_test, pred, zero_division=0)
    result = pd.DataFrame(rows).sort_values("F1-score", ascending=False)
    best = result.iloc[0]["Model"]
    return result, f"Best model by weighted F1-score: {best}\\n\\n{reports[best]}"
