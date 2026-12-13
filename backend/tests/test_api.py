from pathlib import Path

from fastapi.testclient import TestClient

from app.main import SAMPLE_PATH, app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_sample_dataset_can_be_previewed():
    with Path(SAMPLE_PATH).open("rb") as dataset:
        response = client.post(
            "/api/preview",
            files={"file": ("sample.csv", dataset, "text/csv")},
        )
    assert response.status_code == 200
    assert response.json()["profile"]["rows"] == 500
    assert "churn" in [item["name"] for item in response.json()["profile"]["column_details"]]


def test_classification_training_returns_leaderboard():
    with Path(SAMPLE_PATH).open("rb") as dataset:
        response = client.post(
            "/api/train",
            data={"target": "churn", "task": "classification", "metric": "f1_weighted"},
            files={"file": ("sample.csv", dataset, "text/csv")},
        )
    assert response.status_code == 200
    payload = response.json()
    assert payload["task"] == "classification"
    assert len(payload["leaderboard"]) >= 2
    assert payload["best_model"]


def test_non_csv_upload_is_rejected():
    response = client.post(
        "/api/preview",
        files={"file": ("dataset.xlsx", b"not a spreadsheet", "application/octet-stream")},
    )
    assert response.status_code == 415


def test_regression_training_returns_regression_metrics():
    import csv
    import io

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["size", "rooms", "price"])
    for index in range(60):
        size = 500 + index * 25
        rooms = 1 + (index % 5)
        price = 25000 + size * 140 + rooms * 5000 + (index % 7) * 350
        writer.writerow([size, rooms, price])

    response = client.post(
        "/api/train",
        data={"target": "price", "task": "regression", "metric": "r2"},
        files={"file": ("housing.csv", output.getvalue().encode("utf-8"), "text/csv")},
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["task"] == "regression"
    assert len(payload["leaderboard"]) >= 2
    assert {"r2", "mae", "rmse"}.issubset(payload["leaderboard"][0].keys())
    assert payload["best_model"]
