# AutoML Studio API

FastAPI service for CSV profiling and supervised model benchmarking. Uploaded datasets are handled as request data; the API does not persist user uploads to a database or project storage. The web framework may use temporary request buffering while handling uploads.

## Run locally

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Open `http://localhost:8000/docs` for the interactive API documentation.

## Limits

- CSV only, maximum 15 MB, 50,000 rows and 100 columns.
- Supervised classification and regression.
- Holdout evaluation with a fixed random seed for a fair comparison.
- No user dataset persistence or account system in this academic prototype.

## Environment

`FRONTEND_ORIGIN` is a comma-separated list of allowed frontend origins. For local development it defaults to `http://localhost:3000`.
