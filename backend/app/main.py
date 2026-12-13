"""AutoML Studio API.

Uploaded datasets are handled within the request and are not persisted as
application data. The service is intended for small-to-medium educational
tabular datasets.
"""

from __future__ import annotations

import io
import os
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import ExtraTreesClassifier, ExtraTreesRegressor, RandomForestClassifier, RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression, LogisticRegression, Ridge
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    mean_absolute_error,
    mean_squared_error,
    precision_score,
    r2_score,
    recall_score,
)
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier, KNeighborsRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.svm import SVC, SVR
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor

APP_VERSION = "1.0.0"
MAX_FILE_BYTES = 15 * 1024 * 1024
MAX_ROWS = 50_000
MAX_COLUMNS = 100
SAMPLE_PATH = Path(__file__).resolve().parent.parent / "sample_data" / "customer_churn_demo.csv"

app = FastAPI(
    title="AutoML Studio API",
    description="Upload a tabular CSV and compare supervised machine-learning models.",
    version=APP_VERSION,
)

allowed_origins = [
    origin.strip()
    for origin in os.getenv("FRONTEND_ORIGIN", "http://localhost:3000").split(",")
    if origin.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type"],
)

CLASSIFICATION_MODELS = {
    "logistic_regression": "Logistic Regression",
    "decision_tree": "Decision Tree",
    "random_forest": "Random Forest",
    "extra_trees": "Extra Trees",
    "knn": "K-Nearest Neighbors",
    "svm": "Support Vector Machine",
}
REGRESSION_MODELS = {
    "linear_regression": "Linear Regression",
    "ridge": "Ridge Regression",
    "decision_tree": "Decision Tree Regressor",
    "random_forest": "Random Forest Regressor",
    "extra_trees": "Extra Trees Regressor",
    "knn": "K-Nearest Neighbors Regressor",
    "svr": "Support Vector Regression",
}


async def _read_upload_bytes(file: UploadFile) -> bytes:
    """Read an upload in bounded chunks so oversized files are rejected early."""
    chunks: list[bytes] = []
    total = 0
    while chunk := await file.read(1024 * 1024):
        total += len(chunk)
        if total > MAX_FILE_BYTES:
            raise HTTPException(status_code=413, detail="File is too large. The current limit is 15 MB.")
        chunks.append(chunk)
    return b"".join(chunks)


def _read_csv_bytes(data: bytes, filename: str | None = None) -> pd.DataFrame:
    if not data:
        raise HTTPException(status_code=400, detail="The uploaded file is empty.")
    if len(data) > MAX_FILE_BYTES:
        raise HTTPException(status_code=413, detail="File is too large. The current limit is 15 MB.")
    if filename and Path(filename).suffix.lower() != ".csv":
        raise HTTPException(status_code=415, detail="Please upload a CSV file (.csv).")
    try:
        frame = pd.read_csv(io.BytesIO(data), low_memory=False)
    except UnicodeDecodeError:
        try:
            frame = pd.read_csv(io.BytesIO(data), encoding="latin-1", low_memory=False)
        except Exception as exc:  # noqa: BLE001
            raise HTTPException(status_code=400, detail=f"Could not read this CSV: {exc}") from exc
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=400, detail=f"Could not read this CSV: {exc}") from exc
    if frame.empty:
        raise HTTPException(status_code=400, detail="The CSV has column headers but no data rows.")
    if len(frame) > MAX_ROWS:
        raise HTTPException(status_code=413, detail=f"This demo is limited to {MAX_ROWS:,} rows per dataset.")
    if len(frame.columns) > MAX_COLUMNS:
        raise HTTPException(status_code=413, detail=f"This demo is limited to {MAX_COLUMNS} columns per dataset.")
    frame.columns = [str(column).strip() for column in frame.columns]
    if frame.columns.duplicated().any():
        raise HTTPException(status_code=400, detail="Column names must be unique after trimming spaces. Please rename duplicate columns.")
    if any(not column for column in frame.columns):
        raise HTTPException(status_code=400, detail="Every column must have a name.")
    return frame


def _json_value(value: Any) -> Any:
    if value is None:
        return None
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating, float)):
        return float(value) if np.isfinite(value) else None
    if isinstance(value, (np.bool_, bool)):
        return bool(value)
    if pd.isna(value):
        return None
    return str(value) if not isinstance(value, (str, int)) else value


def _profile(frame: pd.DataFrame) -> dict[str, Any]:
    column_details = []
    for name in frame.columns:
        series = frame[name]
        numeric = pd.api.types.is_numeric_dtype(series)
        column_details.append(
            {
                "name": name,
                "dtype": str(series.dtype),
                "kind": "numeric" if numeric else "categorical",
                "missing": int(series.isna().sum()),
                "unique": int(series.nunique(dropna=True)),
                "sample_values": [_json_value(v) for v in series.dropna().head(3).tolist()],
            }
        )
    preview = [
        {str(key): _json_value(value) for key, value in row.items()}
        for row in frame.head(8).to_dict(orient="records")
    ]
    return {
        "rows": int(len(frame)),
        "columns": int(len(frame.columns)),
        "missing_cells": int(frame.isna().sum().sum()),
        "duplicate_rows": int(frame.duplicated().sum()),
        "numeric_columns": int(sum(item["kind"] == "numeric" for item in column_details)),
        "categorical_columns": int(sum(item["kind"] == "categorical" for item in column_details)),
        "column_details": column_details,
        "preview": preview,
    }


def _infer_task(target: pd.Series) -> str:
    if pd.api.types.is_numeric_dtype(target) and target.nunique(dropna=True) > 15:
        return "regression"
    return "classification"


def _make_preprocessor(x: pd.DataFrame) -> ColumnTransformer:
    numeric_columns = x.select_dtypes(include=[np.number, "bool"]).columns.tolist()
    categorical_columns = [column for column in x.columns if column not in numeric_columns]

    numeric_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
    )
    categorical_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("onehot", OneHotEncoder(handle_unknown="ignore", min_frequency=2, max_categories=100)),
        ]
    )
    transformers = []
    if numeric_columns:
        transformers.append(("numeric", numeric_pipeline, numeric_columns))
    if categorical_columns:
        transformers.append(("categorical", categorical_pipeline, categorical_columns))
    if not transformers:
        raise HTTPException(status_code=400, detail="No usable input columns remain after selecting the target.")
    return ColumnTransformer(transformers=transformers, remainder="drop")


def _classification_estimators() -> dict[str, Any]:
    return {
        "logistic_regression": LogisticRegression(max_iter=2000, class_weight="balanced"),
        "decision_tree": DecisionTreeClassifier(random_state=42, class_weight="balanced"),
        "random_forest": RandomForestClassifier(n_estimators=150, random_state=42, n_jobs=-1, class_weight="balanced"),
        "extra_trees": ExtraTreesClassifier(n_estimators=150, random_state=42, n_jobs=-1, class_weight="balanced"),
        "knn": KNeighborsClassifier(n_neighbors=5, weights="distance"),
        "svm": SVC(C=1.0, kernel="linear", class_weight="balanced"),
    }


def _regression_estimators() -> dict[str, Any]:
    return {
        "linear_regression": LinearRegression(),
        "ridge": Ridge(alpha=1.0),
        "decision_tree": DecisionTreeRegressor(random_state=42),
        "random_forest": RandomForestRegressor(n_estimators=150, random_state=42, n_jobs=-1),
        "extra_trees": ExtraTreesRegressor(n_estimators=150, random_state=42, n_jobs=-1),
        "knn": KNeighborsRegressor(n_neighbors=5, weights="distance"),
        "svr": SVR(C=1.0, kernel="linear"),
    }


def _feature_importance(pipeline: Pipeline, limit: int = 12) -> list[dict[str, Any]]:
    model = pipeline.named_steps["model"]
    preprocessor = pipeline.named_steps["preprocessor"]
    try:
        names = preprocessor.get_feature_names_out()
    except Exception:  # noqa: BLE001
        return []

    values = getattr(model, "feature_importances_", None)
    if values is None and hasattr(model, "coef_"):
        coefficients = np.asarray(model.coef_)
        values = np.mean(np.abs(coefficients), axis=0) if coefficients.ndim > 1 else np.abs(coefficients)
    if values is None or len(values) != len(names):
        return []

    ordered = sorted(zip(names, values), key=lambda pair: float(pair[1]), reverse=True)[:limit]
    return [{"feature": str(name).replace("numeric__", "").replace("categorical__", ""), "importance": float(value)} for name, value in ordered]


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "automl-studio-api", "version": APP_VERSION}


@app.post("/api/preview")
async def preview_dataset(file: UploadFile = File(...)) -> dict[str, Any]:
    contents = await _read_upload_bytes(file)
    frame = _read_csv_bytes(contents, file.filename)
    return {"filename": file.filename or "dataset.csv", "profile": _profile(frame)}


@app.get("/api/sample-dataset")
def sample_dataset() -> FileResponse:
    if not SAMPLE_PATH.exists():
        raise HTTPException(status_code=404, detail="The sample dataset is not available.")
    return FileResponse(SAMPLE_PATH, media_type="text/csv", filename="customer_churn_demo.csv")


@app.post("/api/train")
async def train_models(
    file: UploadFile = File(...),
    target: str = Form(...),
    task: str = Form("auto"),
    metric: str = Form("f1_weighted"),
    models: str = Form(""),
    test_size: float = Form(0.2),
) -> dict[str, Any]:
    contents = await _read_upload_bytes(file)
    frame = _read_csv_bytes(contents, file.filename)
    if target not in frame.columns:
        raise HTTPException(status_code=400, detail="The selected target column was not found in the dataset.")
    if not 0.15 <= test_size <= 0.35:
        raise HTTPException(status_code=400, detail="Test size must be between 0.15 and 0.35.")

    frame = frame.dropna(subset=[target]).copy()
    if len(frame) < 12:
        raise HTTPException(status_code=400, detail="At least 12 rows with a non-missing target are required.")

    y = frame[target]
    x = frame.drop(columns=[target]).dropna(axis=1, how="all")
    constant_columns = [column for column in x.columns if x[column].nunique(dropna=True) <= 1]
    if constant_columns:
        x = x.drop(columns=constant_columns)
    if x.empty:
        raise HTTPException(status_code=400, detail="No useful input columns remain after removing the target and constant columns.")

    requested_task = task.lower().strip()
    if requested_task not in {"auto", "classification", "regression"}:
        raise HTTPException(status_code=400, detail="Task must be auto, classification or regression.")
    resolved_task = _infer_task(y) if requested_task == "auto" else requested_task

    if resolved_task == "classification":
        y = y.astype(str)
        class_counts = y.value_counts()
        if len(class_counts) < 2:
            raise HTTPException(status_code=400, detail="Classification needs at least two target classes.")
        if len(class_counts) > 30:
            raise HTTPException(status_code=400, detail="This version supports up to 30 target classes for classification.")
        if class_counts.min() < 2:
            raise HTTPException(status_code=400, detail="Every target class needs at least two rows. Add more examples or choose a different target.")
        estimators = _classification_estimators()
        allowed = CLASSIFICATION_MODELS
        if metric not in {"accuracy", "precision_weighted", "recall_weighted", "f1_weighted"}:
            metric = "f1_weighted"
        stratify = y
    else:
        if not pd.api.types.is_numeric_dtype(y):
            raise HTTPException(status_code=400, detail="Regression requires a numeric target column. Choose classification or another target.")
        y = pd.to_numeric(y, errors="coerce")
        valid_target = y.notna()
        x, y = x.loc[valid_target], y.loc[valid_target]
        if len(y) < 12:
            raise HTTPException(status_code=400, detail="Not enough rows remain after removing missing regression targets.")
        estimators = _regression_estimators()
        allowed = REGRESSION_MODELS
        if metric not in {"r2", "mae", "rmse"}:
            metric = "r2"
        stratify = None

    selected = [item.strip() for item in models.split(",") if item.strip()]
    if selected:
        unknown = set(selected) - set(estimators)
        if unknown:
            raise HTTPException(status_code=400, detail=f"Unsupported model selection: {', '.join(sorted(unknown))}.")
    else:
        selected = list(estimators.keys())

    try:
        x_train, x_test, y_train, y_test = train_test_split(
            x,
            y,
            test_size=test_size,
            random_state=42,
            stratify=stratify,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=f"Could not create a reliable train/test split: {exc}") from exc

    rows: list[dict[str, Any]] = []
    best_pipeline: Pipeline | None = None
    best_model_key: str | None = None
    best_score: float | None = None
    best_confusion: dict[str, Any] | None = None
    errors: list[dict[str, str]] = []

    for model_key in selected:
        estimator = estimators[model_key]
        pipeline = Pipeline(
            steps=[
                ("preprocessor", _make_preprocessor(x_train)),
                ("model", estimator),
            ]
        )
        started = time.perf_counter()
        try:
            pipeline.fit(x_train, y_train)
            predictions = pipeline.predict(x_test)
            elapsed = time.perf_counter() - started
            result: dict[str, Any] = {
                "model_key": model_key,
                "model": allowed[model_key],
                "training_seconds": round(elapsed, 3),
                "test_samples": int(len(y_test)),
            }
            if resolved_task == "classification":
                result.update(
                    {
                        "accuracy": float(accuracy_score(y_test, predictions)),
                        "precision_weighted": float(precision_score(y_test, predictions, average="weighted", zero_division=0)),
                        "recall_weighted": float(recall_score(y_test, predictions, average="weighted", zero_division=0)),
                        "f1_weighted": float(f1_score(y_test, predictions, average="weighted", zero_division=0)),
                    }
                )
                cm_labels = sorted(pd.Series(y).astype(str).unique().tolist())
                matrix = confusion_matrix(y_test, predictions, labels=cm_labels)
                confusion = {"labels": cm_labels, "matrix": matrix.astype(int).tolist()}
            else:
                rmse = float(np.sqrt(mean_squared_error(y_test, predictions)))
                result.update(
                    {
                        "r2": float(r2_score(y_test, predictions)),
                        "mae": float(mean_absolute_error(y_test, predictions)),
                        "rmse": rmse,
                    }
                )
                confusion = None

            score = float(result[metric])
            rows.append(result)
            better = best_score is None or (score < best_score if metric in {"rmse", "mae"} else score > best_score)
            if better:
                best_score = score
                best_pipeline = pipeline
                best_model_key = model_key
                best_confusion = confusion
        except Exception as exc:  # noqa: BLE001
            errors.append({"model": allowed[model_key], "reason": str(exc)[:240]})

    if not rows or best_pipeline is None or best_model_key is None:
        message = errors[0]["reason"] if errors else "No selected models could be trained."
        raise HTTPException(status_code=422, detail=f"Model training failed: {message}")

    rows.sort(key=lambda item: item[metric], reverse=metric not in {"rmse", "mae"})
    profile = _profile(frame)
    return {
        "task": resolved_task,
        "target": target,
        "selected_metric": metric,
        "metric_direction": "lower_is_better" if metric in {"rmse", "mae"} else "higher_is_better",
        "best_model": allowed[best_model_key],
        "best_model_key": best_model_key,
        "best_score": best_score,
        "leaderboard": rows,
        "confusion_matrix": best_confusion,
        "feature_importance": _feature_importance(best_pipeline),
        "dataset": {
            "rows_used": int(len(frame)),
            "features_used": int(x.shape[1]),
            "train_samples": int(len(x_train)),
            "test_samples": int(len(x_test)),
            "dropped_constant_columns": constant_columns,
        },
        "notes": [
            "All selected algorithms used the same train/test split (80/20 by default).",
            "Imputation, encoding and scaling were fitted inside each model pipeline using training data only.",
            "Results are a single holdout evaluation; they can vary with a different dataset or split.",
        ],
        "model_errors": errors,
    }
