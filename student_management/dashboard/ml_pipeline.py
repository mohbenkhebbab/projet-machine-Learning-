"""
Utility functions for training and persisting ML models on the
StudentPerformanceFactors dataset. Shared between standalone scripts
and Django views so we only maintain the logic once.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Tuple

import joblib
import numpy as np
import pandas as pd
from matplotlib import pyplot as plt
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.linear_model import Lasso, LinearRegression, LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    mean_squared_error,
    r2_score,
    recall_score,
)
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, PolynomialFeatures, StandardScaler
from sklearn.svm import SVC, SVR
from sklearn.tree import DecisionTreeClassifier

try:
    import xgboost as xgb
except ModuleNotFoundError:  # pragma: no cover - optional dependency
    xgb = None

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATASET_PATH = PROJECT_ROOT / "StudentPerformanceFactors (4).csv"
OUTPUT_ROOT = PROJECT_ROOT / "StudentPerformanceFactors_artifacts"
MODEL_DIR = OUTPUT_ROOT / "models"
PLOTS_DIR = OUTPUT_ROOT / "plots"
RESULTS_JSON_PATH = OUTPUT_ROOT / "results.json"

OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)
MODEL_DIR.mkdir(parents=True, exist_ok=True)
PLOTS_DIR.mkdir(parents=True, exist_ok=True)

PASS_THRESHOLD = 70


def _slugify(name: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9]+", "_", name.strip().lower())
    return slug.strip("_")


def _load_dataset(path: Path = DATASET_PATH) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(
            f"Dataset introuvable à {path}. Vérifiez le nom du fichier."
        )
    if path.suffix.lower() in {".xlsx", ".xls"}:
        df = pd.read_excel(path)
    else:
        df = pd.read_csv(path)
    return df


def _prepare_dataframe(df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.Series, pd.Series]:
    df = df.copy()
    df = df.dropna(subset=["Exam_Score"])

    # Clean column names
    df.columns = [col.strip() for col in df.columns]

    y_reg = df["Exam_Score"].astype(float)
    y_classification = (y_reg >= PASS_THRESHOLD).astype(int)

    feature_df = df.drop(columns=["Exam_Score"])
    categorical_cols = feature_df.select_dtypes(include=["object"]).columns.tolist()

    # Pipeline to keep dummies consistent across training runs
    encoder = OneHotEncoder(drop="first", handle_unknown="ignore", sparse=False)
    numeric_cols = feature_df.columns.difference(categorical_cols)

    preprocessor = ColumnTransformer(
        transformers=[
            ("categorical", encoder, categorical_cols),
            ("numeric", "passthrough", numeric_cols),
        ]
    )

    transformed = preprocessor.fit_transform(feature_df)
    feature_names = (
        preprocessor.named_transformers_["categorical"]
        .get_feature_names_out(categorical_cols)
        .tolist()
        + list(numeric_cols)
    )
    feature_matrix = pd.DataFrame(transformed, columns=feature_names)

    return feature_matrix, y_reg, y_classification


def _build_regression_models() -> Dict[str, Pipeline]:
    base_scaler = StandardScaler()
    models = {
        "Linear Regression": Pipeline(
            [("scaler", base_scaler), ("model", LinearRegression())]
        ),
        "Polynomial Regression (d=2)": Pipeline(
            [
                ("scaler", base_scaler),
                ("poly", PolynomialFeatures(degree=2, include_bias=False)),
                ("model", LinearRegression()),
            ]
        ),
        "Lasso Regression": Pipeline(
            [("scaler", base_scaler), ("model", Lasso(alpha=0.1, max_iter=5000))]
        ),
        "Random Forest Regressor": RandomForestRegressor(
            n_estimators=300, max_depth=12, random_state=42
        ),
        "XGBoost Regressor": xgb.XGBRegressor(
            n_estimators=200, learning_rate=0.05, max_depth=6, subsample=0.9
        )
        if xgb
        else None,
        "SVR (RBF)": Pipeline(
            [
                ("scaler", base_scaler),
                ("model", SVR(kernel="rbf", C=10, gamma="scale")),
            ]
        ),
    }
    return {k: v for k, v in models.items() if v is not None}


def _build_classification_models() -> Dict[str, Pipeline]:
    base_scaler = StandardScaler()
    models = {
        "Logistic Regression": Pipeline(
            [
                ("scaler", base_scaler),
                ("model", LogisticRegression(max_iter=2000)),
            ]
        ),
        "KNN": Pipeline(
            [("scaler", base_scaler), ("model", KNeighborsClassifier(n_neighbors=7))]
        ),
        "Decision Tree": DecisionTreeClassifier(max_depth=12, random_state=42),
        "Random Forest": RandomForestClassifier(
            n_estimators=300, max_depth=12, random_state=42
        ),
        "XGBoost Classifier": xgb.XGBClassifier(
            n_estimators=200, learning_rate=0.05, max_depth=6, subsample=0.9
        )
        if xgb
        else None,
        "SVM (RBF)": Pipeline(
            [
                ("scaler", base_scaler),
                ("model", SVC(kernel="rbf", probability=True)),
            ]
        ),
    }
    return {k: v for k, v in models.items() if v is not None}


@dataclass
class TrainingResult:
    regression_metrics: Dict[str, Dict[str, float]]
    classification_metrics: Dict[str, Dict[str, float]]
    best_regression: Optional[str]
    best_classification: Optional[str]
    train_ratio: float
    dataset_overview: Dict[str, float]
    artifacts: Dict[str, str]


def run_full_analysis(
    train_ratio: float = 0.8,
    selected_regressors: Optional[Iterable[str]] = None,
    selected_classifiers: Optional[Iterable[str]] = None,
) -> TrainingResult:
    df = _load_dataset()
    X, y_reg, y_clf = _prepare_dataframe(df)

    train_ratio = max(0.5, min(train_ratio, 0.9))
    test_size = 1 - train_ratio

    X_train_reg, X_test_reg, y_train_reg, y_test_reg = train_test_split(
        X, y_reg, test_size=test_size, random_state=42
    )
    X_train_clf, X_test_clf, y_train_clf, y_test_clf = train_test_split(
        X, y_clf, test_size=test_size, random_state=42
    )

    regression_models = _build_regression_models()
    classification_models = _build_classification_models()

    if selected_regressors:
        regression_models = {
            k: v for k, v in regression_models.items() if k in selected_regressors
        }
    if selected_classifiers:
        classification_models = {
            k: v for k, v in classification_models.items() if k in selected_classifiers
        }

    regression_metrics: Dict[str, Dict[str, float]] = {}
    classification_metrics: Dict[str, Dict[str, float]] = {}
    artifacts: Dict[str, str] = {}

    # Train regressors
    for name, model in regression_models.items():
        model.fit(X_train_reg, y_train_reg)
        preds = model.predict(X_test_reg)
        rmse = float(mean_squared_error(y_test_reg, preds, squared=False))
        rse = float(rmse / (np.std(y_test_reg) or 1))
        r2 = float(r2_score(y_test_reg, preds))
        regression_metrics[name] = {"RMSE": rmse, "RSE": rse, "R2": r2}

        model_path = MODEL_DIR / f"{_slugify(name)}.pkl"
        joblib.dump(model, model_path)
        artifacts[f"model_{_slugify(name)}"] = str(model_path)

    # Train classifiers
    for name, model in classification_models.items():
        model.fit(X_train_clf, y_train_clf)
        preds = model.predict(X_test_clf)
        accuracy = float(accuracy_score(y_test_clf, preds))
        recall = float(recall_score(y_test_clf, preds))
        f1 = float(f1_score(y_test_clf, preds))
        classification_metrics[name] = {
            "Accuracy": accuracy,
            "Recall": recall,
            "F1": f1,
        }
        model_path = MODEL_DIR / f"{_slugify(name)}.pkl"
        joblib.dump(model, model_path)
        artifacts[f"model_{_slugify(name)}"] = str(model_path)

    best_regression = (
        min(regression_metrics, key=lambda m: regression_metrics[m]["RMSE"])
        if regression_metrics
        else None
    )
    best_classification = (
        max(classification_metrics, key=lambda m: classification_metrics[m]["Accuracy"])
        if classification_metrics
        else None
    )

    dataset_overview = {
        "rows": int(len(df)),
        "features": int(X.shape[1]),
        "train_ratio": train_ratio,
        "test_ratio": round(1 - train_ratio, 2),
    }

    _save_plots(regression_metrics, classification_metrics)
    _persist_results(
        regression_metrics,
        classification_metrics,
        best_regression,
        best_classification,
        dataset_overview,
        artifacts,
    )

    return TrainingResult(
        regression_metrics=regression_metrics,
        classification_metrics=classification_metrics,
        best_regression=best_regression,
        best_classification=best_classification,
        train_ratio=train_ratio,
        dataset_overview=dataset_overview,
        artifacts=artifacts,
    )


def _save_plots(
    regression_metrics: Dict[str, Dict[str, float]],
    classification_metrics: Dict[str, Dict[str, float]],
) -> None:
    if regression_metrics:
        labels = list(regression_metrics.keys())
        rmse_values = [regression_metrics[label]["RMSE"] for label in labels]
        plt.figure(figsize=(10, 4))
        plt.bar(labels, rmse_values, color="#4e79a7")
        plt.xticks(rotation=45, ha="right")
        plt.ylabel("RMSE")
        plt.title("Comparaison des régressions")
        plt.tight_layout()
        plt.savefig(PLOTS_DIR / "regression_rmse.png")
        plt.close()

    if classification_metrics:
        labels = list(classification_metrics.keys())
        accuracy_values = [classification_metrics[label]["Accuracy"] for label in labels]
        plt.figure(figsize=(10, 4))
        plt.bar(labels, accuracy_values, color="#f28e2c")
        plt.xticks(rotation=45, ha="right")
        plt.ylabel("Accuracy")
        plt.title("Comparaison des classifications")
        plt.tight_layout()
        plt.savefig(PLOTS_DIR / "classification_accuracy.png")
        plt.close()


def _persist_results(
    regression_metrics: Dict[str, Dict[str, float]],
    classification_metrics: Dict[str, Dict[str, float]],
    best_regression: Optional[str],
    best_classification: Optional[str],
    dataset_overview: Dict[str, float],
    artifacts: Dict[str, str],
) -> None:
    data = {
        "regression": regression_metrics,
        "classification": classification_metrics,
        "best_models": {
            "regression": best_regression,
            "classification": best_classification,
        },
        "dataset": dataset_overview,
        "artifacts": artifacts,
    }
    RESULTS_JSON_PATH.write_text(json.dumps(data, indent=2))


def load_results_snapshot() -> Dict:
    if RESULTS_JSON_PATH.exists():
        with open(RESULTS_JSON_PATH, "r", encoding="utf-8") as handle:
            return json.load(handle)
    return {
        "regression": {},
        "classification": {},
        "best_models": {},
        "dataset": {},
        "artifacts": {},
    }


def available_regressors() -> List[str]:
    return list(_build_regression_models().keys())


def available_classifiers() -> List[str]:
    return list(_build_classification_models().keys())


