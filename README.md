# AutoML Studio

**AutoML Studio** is a browser-based tool for inspecting tabular CSV datasets and comparing classical supervised machine-learning algorithms without writing Python code. It is designed as an academic project prototype and research demonstration.

## Live demo

- **Web app:** https://automl-studio-steel.vercel.app
- **API:** https://automl-studio-api-zo7k.onrender.com (interactive docs at `/docs`)

The API runs on Render's free tier and sleeps when idle, so the first request after a pause can take 30-60 seconds.

## What it does

1. Upload a CSV dataset and inspect its shape, data types, missing values, duplicates and sample records.
2. Select a target column and choose automatic task detection, classification or regression.
3. Apply consistent preprocessing: median imputation and scaling for numeric inputs, most-frequent imputation and one-hot encoding for categorical inputs.
4. Train multiple scikit-learn models on the same train/test split.
5. Compare model metrics in a ranked leaderboard, inspect a confusion matrix for classification, inspect supported feature signals and export the results as CSV.

### Supported models

**Classification:** Logistic Regression, Decision Tree, Random Forest, Extra Trees, K-Nearest Neighbors and Support Vector Machine.

**Regression:** Linear Regression, Ridge Regression, Decision Tree Regressor, Random Forest Regressor, Extra Trees Regressor, K-Nearest Neighbors Regressor and Support Vector Regression.

### Evaluation metrics

- Classification: accuracy, weighted precision, weighted recall and weighted F1-score.
- Regression: R², mean absolute error (MAE) and root mean squared error (RMSE).

## Architecture

- `frontend/`: Next.js + TypeScript interface, intended for Vercel.
- `backend/`: FastAPI + pandas + scikit-learn API, deployable as a separate Python web service.
- `render.yaml`: Render Blueprint for the backend.

A separate backend is used so model training is not coupled to the frontend deployment. Configure the frontend's `NEXT_PUBLIC_API_URL` to the deployed API URL and configure the backend's `FRONTEND_ORIGIN` to the Vercel site origin.

## Run locally

### 1. Start the API

```bash
cd backend
python -m venv .venv

# Windows PowerShell
.venv\\Scripts\\Activate.ps1

# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

The API documentation is available at `http://localhost:8000/docs`.

### 2. Start the frontend

In a second terminal:

```bash
cd frontend
npm install
```

Create `frontend/.env.local`:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

Then run:

```bash
npm run dev
```

Open `http://localhost:3000`.

## Deployment

### Backend

1. Push the repository to GitHub.
2. Create a new Render Web Service from the repository, or use the included `render.yaml` Blueprint.
3. Set the root directory to `backend` if creating the service manually.
4. Use build command `pip install -r requirements.txt`.
5. Use start command `uvicorn app.main:app --host 0.0.0.0 --port $PORT`.
6. Set `FRONTEND_ORIGIN` to the exact Vercel site origin (for example, `https://your-project.vercel.app`).
7. Confirm the `/health` endpoint responds with `status: ok`.

### Frontend on Vercel

1. Import the GitHub repository into Vercel.
2. Set **Root Directory** to `frontend`.
3. Set the environment variable `NEXT_PUBLIC_API_URL` to the deployed backend URL.
4. Deploy the project.

## Data and evaluation notes

- Uploaded datasets are handled within the request and are not saved as persistent application or experiment data. The web framework may temporarily spool multipart uploads while handling a request; the application does not retain them as user files.
- Current limits: 15 MB, 50,000 rows and 100 columns.
- The default evaluation uses a fixed 80/20 holdout split with random seed 42. Classification attempts stratified splitting.
- Each model has its own preprocessing pipeline. Preprocessors are fitted only on the training partition to reduce data leakage.
- The leaderboard is a single holdout comparison, not a guarantee of future performance. For research evaluation, repeat experiments across multiple datasets and/or use cross-validation.
- The current prototype does not include user accounts, database persistence, asynchronous job queues or model deployment for predictions.

## Academic deliverables included

- `docs/AutoML_Research_Proposal_Black_White.pdf`: black-and-white research proposal. Complete the student identity fields before submission.
- `docs/narration_scripts.md`: separate approximately three-minute scripts and a walkthrough sequence for the research overview and working demo videos. Audio/video production will use the TTS endpoint supplied by the project owner.

## Academic scope

This software is intended to support a study of usability and comparative evaluation for classical supervised learning workflows. It should not be represented as a novel AutoML algorithm: the project contribution is the integration of dataset profiling, transparent preprocessing, algorithm benchmarking and result presentation into a lightweight browser-based workflow.

## License

Educational project. Add the license required by your course or institution before public release.
