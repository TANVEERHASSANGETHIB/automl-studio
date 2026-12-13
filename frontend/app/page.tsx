"use client";

import { useMemo, useRef, useState } from "react";
import {
  Activity, ArrowDownToLine, ArrowRight, BarChart3, Check, ChevronDown, CircleHelp,
  Clock3, CloudUpload, Database, FileSpreadsheet, Gauge, LayoutDashboard, LoaderCircle,
  LockKeyhole, Play, RefreshCw, ShieldCheck, Sparkles, Table2, Trash2, WandSparkles,
  BrainCircuit, Menu, X, AlertTriangle
} from "lucide-react";

type ColumnDetail = { name: string; dtype: string; kind: string; missing: number; unique: number; sample_values: (string | number | null)[] };
type Profile = { rows: number; columns: number; missing_cells: number; duplicate_rows: number; numeric_columns: number; categorical_columns: number; column_details: ColumnDetail[]; preview: Record<string, unknown>[] };
type PreviewResponse = { filename: string; profile: Profile };
type LeaderboardRow = { model_key: string; model: string; training_seconds: number; test_samples: number; [metric: string]: string | number };
type AnalysisResponse = {
  task: "classification" | "regression";
  target: string;
  selected_metric: string;
  metric_direction: "higher_is_better" | "lower_is_better";
  best_model: string;
  best_model_key: string;
  best_score: number;
  leaderboard: LeaderboardRow[];
  confusion_matrix: { labels: string[]; matrix: number[][] } | null;
  feature_importance: { feature: string; importance: number }[];
  dataset: { rows_used: number; features_used: number; train_samples: number; test_samples: number; dropped_constant_columns: string[] };
  notes: string[];
  model_errors: { model: string; reason: string }[];
};

type Task = "auto" | "classification" | "regression";

const API_URL = (process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000").replace(/\/$/, "");
const CLASSIFICATION_MODELS = [
  ["logistic_regression", "Logistic Regression", "Linear baseline"],
  ["decision_tree", "Decision Tree", "Easy to interpret"],
  ["random_forest", "Random Forest", "Ensemble of trees"],
  ["extra_trees", "Extra Trees", "Randomized trees"],
  ["knn", "K-Nearest Neighbors", "Similarity-based"],
  ["svm", "Support Vector Machine", "Margin-based"],
];
const REGRESSION_MODELS = [
  ["linear_regression", "Linear Regression", "Linear baseline"],
  ["ridge", "Ridge Regression", "Regularized linear model"],
  ["decision_tree", "Decision Tree Regressor", "Non-linear tree"],
  ["random_forest", "Random Forest Regressor", "Ensemble of trees"],
  ["extra_trees", "Extra Trees Regressor", "Randomized trees"],
  ["knn", "K-Nearest Neighbors Regressor", "Similarity-based"],
  ["svr", "Support Vector Regression", "Margin-based"],
];

function formatNumber(value: number | undefined, digits = 3) {
  if (value === undefined || !Number.isFinite(value)) return "—";
  return value.toLocaleString(undefined, { maximumFractionDigits: digits });
}
function metricLabel(metric: string) {
  const labels: Record<string, string> = {
    f1_weighted: "Weighted F1", accuracy: "Accuracy", precision_weighted: "Precision", recall_weighted: "Recall",
    r2: "R² score", mae: "Mean absolute error", rmse: "Root mean squared error",
  };
  return labels[metric] || metric.replaceAll("_", " ");
}
function getErrorMessage(payload: unknown, fallback: string) {
  if (payload && typeof payload === "object" && "detail" in payload) return String((payload as { detail: unknown }).detail);
  return fallback;
}

export default function Home() {
  const fileInput = useRef<HTMLInputElement>(null);
  const [file, setFile] = useState<File | null>(null);
  const [preview, setPreview] = useState<PreviewResponse | null>(null);
  const [target, setTarget] = useState("");
  const [task, setTask] = useState<Task>("auto");
  const [metric, setMetric] = useState("f1_weighted");
  const [selectedModels, setSelectedModels] = useState<string[]>([]);
  const [result, setResult] = useState<AnalysisResponse | null>(null);
  const [isUploading, setIsUploading] = useState(false);
  const [isTraining, setIsTraining] = useState(false);
  const [error, setError] = useState("");
  const [mobileMenu, setMobileMenu] = useState(false);
  const [isDragOver, setIsDragOver] = useState(false);

  const modelOptions = task === "regression" ? REGRESSION_MODELS : CLASSIFICATION_MODELS;
  const isBusy = isUploading || isTraining;
  const bestRows = useMemo(() => {
    if (!result) return [];
    const values = result.leaderboard.map((row) => Number(row[result.selected_metric]));
    const low = Math.min(...values);
    const high = Math.max(...values);
    const sameScore = Math.abs(high - low) < 1e-12;
    return result.leaderboard.map((row): LeaderboardRow & { bar: number } => {
      const value = Number(row[result.selected_metric]);
      const relative = sameScore ? 100 : result.metric_direction === "lower_is_better"
        ? ((high - value) / (high - low)) * 100
        : ((value - low) / (high - low)) * 100;
      return { ...row, bar: Math.max(6, relative) };
    });
  }, [result]);

  async function uploadDataset(nextFile: File) {
    setError(""); setResult(null); setPreview(null); setTarget(""); setFile(nextFile); setIsUploading(true);
    try {
      const body = new FormData(); body.append("file", nextFile);
      const response = await fetch(`${API_URL}/api/preview`, { method: "POST", body });
      const payload = await response.json();
      if (!response.ok) throw new Error(getErrorMessage(payload, "Could not inspect this dataset."));
      const data = payload as PreviewResponse;
      setPreview(data);
      setTarget(data.profile.column_details[data.profile.column_details.length - 1]?.name || "");
    } catch (err) {
      setFile(null); setError(err instanceof Error ? err.message : "Could not connect to the AutoML API. Check the backend URL.");
    } finally { setIsUploading(false); }
  }

  async function loadSample() {
    setError(""); setIsUploading(true);
    try {
      const response = await fetch(`${API_URL}/api/sample-dataset`);
      if (!response.ok) throw new Error("The sample dataset could not be loaded. Check that the backend is running.");
      const blob = await response.blob();
      const sample = new File([blob], "customer_churn_demo.csv", { type: "text/csv" });
      await uploadDataset(sample);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not load the sample dataset.");
      setIsUploading(false);
    }
  }

  async function runComparison() {
    if (!file || !target) return;
    setError(""); setIsTraining(true); setResult(null);
    try {
      const body = new FormData();
      body.append("file", file); body.append("target", target); body.append("task", task); body.append("metric", metric);
      // In auto mode, let the API choose the matching model family after inspecting the target column.
      if (task !== "auto" && selectedModels.length) body.append("models", selectedModels.join(","));
      body.append("test_size", "0.2");
      const response = await fetch(`${API_URL}/api/train`, { method: "POST", body });
      const payload = await response.json();
      if (!response.ok) throw new Error(getErrorMessage(payload, "Model training failed."));
      setResult(payload as AnalysisResponse);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not complete model training. Check your API connection.");
    } finally { setIsTraining(false); }
  }

  function updateTask(nextTask: Task) {
    setTask(nextTask); setSelectedModels([]);
    setMetric(nextTask === "regression" ? "r2" : "f1_weighted");
  }

  function toggleModel(key: string) {
    const allKeys = modelOptions.map(([modelKey]) => modelKey);
    setSelectedModels((current) => {
      if (current.length === 0) return allKeys.filter((item) => item !== key);
      const next = current.includes(key) ? current.filter((item) => item !== key) : [...current, key];
      return next.length === allKeys.length ? [] : next;
    });
  }

  function exportResults() {
    if (!result) return;
    const rows = result.leaderboard;
    const columns = Object.keys(rows[0]);
    const csv = [columns.join(","), ...rows.map((row) => columns.map((key) => {
      const value = String(row[key] ?? "");
      return `"${value.replaceAll('"', '""')}"`;
    }).join(","))].join("\n");
    const url = URL.createObjectURL(new Blob([csv], { type: "text/csv;charset=utf-8" }));
    const anchor = document.createElement("a"); anchor.href = url; anchor.download = "automl-model-comparison.csv"; anchor.click(); URL.revokeObjectURL(url);
  }

  function resetWorkspace() {
    setFile(null); setPreview(null); setResult(null); setError(""); setTarget(""); setSelectedModels([]);
    if (fileInput.current) fileInput.current.value = "";
  }

  return (
    <main className="app-shell">
      <aside className={`sidebar ${mobileMenu ? "sidebar-open" : ""}`}>
        <div className="brand-lockup"><div className="brand-icon"><BrainCircuit size={22} /></div><div><strong>AutoML<span>Studio</span></strong><small>MODEL LAB</small></div><button className="mobile-close" onClick={() => setMobileMenu(false)} aria-label="Close menu"><X size={18}/></button></div>
        <div className="workspace-chip"><div className="workspace-avatar">A</div><div><strong>Academic workspace</strong><small>Personal project</small></div><ChevronDown size={15}/></div>
        <div className="nav-label">WORKSPACE</div>
        <nav className="side-nav">
          <a className="nav-item active" href="#workspace"><LayoutDashboard size={17}/> Overview</a>
          <a className="nav-item" href="#dataset"><Database size={17}/> Dataset explorer</a>
          <a className="nav-item" href="#results"><BarChart3 size={17}/> Model comparison</a>
        </nav>
        <div className="nav-label nav-label-spaced">RESOURCES</div>
        <nav className="side-nav">
          <a className="nav-item" href="#how-it-works"><CircleHelp size={17}/> How it works</a>
          <a className="nav-item" href="https://scikit-learn.org/stable/" target="_blank" rel="noreferrer"><Sparkles size={17}/> ML documentation</a>
        </nav>
        <div className="sidebar-bottom">
          <div className="privacy-card"><div className="privacy-icon"><ShieldCheck size={17}/></div><strong>Temporary dataset processing</strong><p>CSV files are processed for the current request and are not saved as persistent experiment data.</p></div>
          <div className="sidebar-version"><span className="status-dot"/> System ready <span>v1.0</span></div>
        </div>
      </aside>

      {mobileMenu && <button className="mobile-backdrop" onClick={() => setMobileMenu(false)} aria-label="Close navigation"/>}

      <section className="main-panel" id="workspace">
        <header className="topbar">
          <button className="mobile-menu-button" onClick={() => setMobileMenu(true)} aria-label="Open menu"><Menu size={20}/></button>
          <div className="breadcrumbs"><span>Workspace</span><span className="crumb-slash">/</span><strong>Model overview</strong></div>
          <div className="topbar-right"><span className="topbar-status"><span className="status-dot"/> API workspace</span><div className="topbar-avatar">AS</div></div>
        </header>

        <div className="content-wrap">
          <div className="page-heading">
            <div><div className="eyebrow"><WandSparkles size={14}/> NO-CODE MACHINE LEARNING</div><h1>Model overview</h1><p>Turn your tabular data into a clear, side-by-side model comparison.</p></div>
            <button className="button button-quiet" onClick={resetWorkspace} disabled={isBusy}><RefreshCw size={15}/> New experiment</button>
          </div>

          {error && <div className="error-banner"><AlertTriangle size={18}/><span>{error}</span><button onClick={() => setError("")} aria-label="Dismiss error"><X size={16}/></button></div>}

          <div className="stat-grid">
            <div className="stat-card"><div className="stat-icon violet"><Database size={18}/></div><div><span>DATASET</span><strong>{preview ? formatNumber(preview.profile.rows, 0) : "—"}</strong><small>{preview ? "Rows loaded" : "Awaiting upload"}</small></div></div>
            <div className="stat-card"><div className="stat-icon blue"><Table2 size={18}/></div><div><span>FEATURES</span><strong>{preview ? formatNumber(Math.max(0, preview.profile.columns - 1), 0) : "—"}</strong><small>{preview ? "Available predictors" : "After target selection"}</small></div></div>
            <div className="stat-card"><div className="stat-icon amber"><Activity size={18}/></div><div><span>MISSING VALUES</span><strong>{preview ? formatNumber(preview.profile.missing_cells, 0) : "—"}</strong><small>{preview ? "Across all columns" : "Dataset quality check"}</small></div></div>
            <div className="stat-card"><div className="stat-icon green"><Gauge size={18}/></div><div><span>MODELS TRAINED</span><strong>{result ? result.leaderboard.length : "—"}</strong><small>{result ? "Completed successfully" : "Ready to compare"}</small></div></div>
          </div>

          <section className="section-block" id="dataset">
            <div className="section-heading"><div><div className="section-kicker">STEP 01</div><h2>Bring your dataset</h2><p>Upload a CSV file or start with the sample customer churn dataset.</p></div><button className="text-button" onClick={loadSample} disabled={isBusy}><Sparkles size={15}/> Try sample data <ArrowRight size={14}/></button></div>
            <div
              className={`upload-card ${preview ? "upload-card-loaded" : ""} ${isDragOver ? "drag-active" : ""}`}
              onDragOver={(event) => { if (!preview) { event.preventDefault(); setIsDragOver(true); } }}
              onDragLeave={() => setIsDragOver(false)}
              onDrop={(event) => { event.preventDefault(); setIsDragOver(false); const dropped = event.dataTransfer.files?.[0]; if (!preview && dropped) void uploadDataset(dropped); }}
            >
              {!preview ? <>
                <div className="upload-symbol"><CloudUpload size={26}/></div>
                <h3>{isUploading ? "Inspecting your dataset…" : "Drop your CSV file here"}</h3>
                <p>Choose a tabular dataset to inspect columns, missing values and sample records.</p>
                <button className="button button-primary" onClick={() => fileInput.current?.click()} disabled={isBusy}>{isUploading ? <LoaderCircle className="spin" size={16}/> : <FileSpreadsheet size={16}/>} Browse CSV file</button>
                <div className="upload-footnote"><span>CSV only</span><i/> <span>15 MB max</span><i/> <span>50,000 rows max</span></div>
              </> : <>
                <div className="file-loaded-icon"><FileSpreadsheet size={22}/></div>
                <div className="loaded-file-info"><strong>{preview.filename}</strong><span>{formatNumber(preview.profile.rows, 0)} rows · {preview.profile.columns} columns · {(file?.size || 0) / 1024 < 1024 ? `${((file?.size || 0) / 1024).toFixed(1)} KB` : `${((file?.size || 0) / (1024 * 1024)).toFixed(2)} MB`}</span></div>
                <div className="file-ready"><Check size={14}/> Ready</div>
                <button className="icon-button" onClick={resetWorkspace} aria-label="Remove dataset"><Trash2 size={17}/></button>
              </>}
              <input ref={fileInput} type="file" accept=".csv,text/csv" hidden onChange={(event) => { const picked = event.target.files?.[0]; if (picked) void uploadDataset(picked); }}/>
            </div>
            {preview && <div className="dataset-preview-card">
              <div className="preview-header"><div><strong>Dataset preview</strong><span>First 8 records from your uploaded file</span></div><div className="preview-pills"><span>{preview.profile.numeric_columns} numeric</span><span>{preview.profile.categorical_columns} categorical</span></div></div>
              <div className="table-scroll"><table className="data-table"><thead><tr>{preview.profile.column_details.map((column) => <th key={column.name}>{column.name}<small>{column.kind}</small></th>)}</tr></thead><tbody>{preview.profile.preview.map((row, index) => <tr key={index}>{preview.profile.column_details.map((column) => <td key={column.name}>{row[column.name] === null || row[column.name] === undefined ? <span className="missing-cell">Missing</span> : String(row[column.name])}</td>)}</tr>)}</tbody></table></div>
            </div>}
          </section>

          {preview && <section className="section-block setup-block">
            <div className="section-heading"><div><div className="section-kicker">STEP 02</div><h2>Configure your experiment</h2><p>Choose what to predict and how model performance should be compared.</p></div></div>
            <div className="config-grid">
              <div className="config-card"><label htmlFor="target-select">Target column <span className="required-mark">*</span></label><p>The value your model should learn to predict.</p><div className="select-wrap"><select id="target-select" value={target} onChange={(event) => setTarget(event.target.value)}>{preview.profile.column_details.map((column) => <option key={column.name} value={column.name}>{column.name} · {column.kind}</option>)}</select><ChevronDown size={16}/></div><div className="field-tip"><CircleHelp size={13}/> Usually the column you want to predict.</div></div>
              <div className="config-card"><label htmlFor="task-select">Prediction task</label><p>Let AutoML detect the task, or choose it yourself.</p><div className="select-wrap"><select id="task-select" value={task} onChange={(event) => updateTask(event.target.value as Task)}><option value="auto">Auto-detect task</option><option value="classification">Classification</option><option value="regression">Regression</option></select><ChevronDown size={16}/></div><div className="field-tip"><CircleHelp size={13}/> Classification predicts categories; regression predicts numbers.</div></div>
              <div className="config-card"><label htmlFor="metric-select">Ranking metric</label><p>Used to rank models in the final leaderboard.</p><div className="select-wrap"><select id="metric-select" value={metric} onChange={(event) => setMetric(event.target.value)}>{(task === "regression" ? [["r2", "R² score"], ["rmse", "RMSE (lower is better)"], ["mae", "MAE (lower is better)"]] : [["f1_weighted", "Weighted F1-score"], ["accuracy", "Accuracy"], ["precision_weighted", "Weighted precision"], ["recall_weighted", "Weighted recall"]]).map(([value, label]) => <option key={value} value={value}>{label}</option>)}</select><ChevronDown size={16}/></div><div className="field-tip"><CircleHelp size={13}/> Choose a metric that matches your prediction goal.</div></div>
            </div>
            <div className="models-card">
              <div className="models-header"><div><strong>Algorithms to compare</strong><span>{task === "auto" ? "Auto-detect will select the matching model family." : `${selectedModels.length || "All"} of ${modelOptions.length} models selected`}</span></div>{task !== "auto" && <button className="text-button small" onClick={() => setSelectedModels([])}>Select all</button>}</div>
              {task === "auto" ? <div className="auto-model-note"><Sparkles size={16}/> AutoML will choose classification or regression algorithms after checking the selected target column.</div> : <div className="model-option-grid">{modelOptions.map(([key, name, description]) => <label key={key} className={`model-option ${selectedModels.length === 0 || selectedModels.includes(key) ? "model-option-active" : ""}`}><input type="checkbox" checked={selectedModels.length === 0 || selectedModels.includes(key)} onChange={() => toggleModel(key)}/><span className="custom-check"><Check size={12}/></span><span className="model-option-copy"><strong>{name}</strong><small>{description}</small></span></label>)}</div>}
            </div>
            <div className="run-row"><div className="run-explainer"><LockKeyhole size={15}/><span>Preprocessing is fitted on training data to reduce data leakage.</span></div><button className="button button-primary run-button" onClick={runComparison} disabled={!file || !target || isBusy}>{isTraining ? <><LoaderCircle className="spin" size={17}/> Training models…</> : <><Play size={16} fill="currentColor"/> Run model comparison</>}</button></div>
          </section>}

          {isTraining && <div className="training-panel"><div className="training-icon"><BrainCircuit size={23}/></div><div><strong>Training and evaluating your models</strong><span>Each model is being fitted and tested on the same data split. Larger datasets can take a little longer.</span><div className="training-progress"><span/></div></div><div className="training-label">IN PROGRESS</div></div>}

          {result && <section className="section-block results-block" id="results">
            <div className="section-heading result-heading"><div><div className="section-kicker">STEP 03 · RESULTS</div><h2>Model comparison</h2><p>{result.task === "classification" ? "Classification" : "Regression"} results for target <strong>{result.target}</strong>, ranked by {metricLabel(result.selected_metric)}.</p></div><button className="button button-secondary" onClick={exportResults}><ArrowDownToLine size={16}/> Export CSV</button></div>
            <div className="winner-card"><div className="winner-badge"><Sparkles size={14}/> TOP PERFORMER</div><div className="winner-content"><div className="winner-icon"><Gauge size={23}/></div><div className="winner-copy"><span>Best performing model</span><strong>{result.best_model}</strong><small>Based on {metricLabel(result.selected_metric)} on the held-out test set</small></div><div className="winner-score"><span>{metricLabel(result.selected_metric)}</span><strong>{formatNumber(result.best_score, 4)}</strong></div></div></div>
            <div className="results-grid">
              <div className="result-card leaderboard-card"><div className="card-title-row"><div><h3>Performance leaderboard</h3><p>Higher rank means a better {metricLabel(result.selected_metric)} score.</p></div><span className="count-pill">{result.leaderboard.length} models</span></div><div className="table-scroll"><table className="leaderboard-table"><thead><tr><th>#</th><th>Model</th><th>{metricLabel(result.selected_metric)}</th><th>Train time</th></tr></thead><tbody>{bestRows.map((row, index) => <tr key={row.model_key}><td><span className={`rank-number ${index === 0 ? "rank-first" : ""}`}>{String(index + 1).padStart(2, "0")}</span></td><td><div className="table-model-name">{row.model}{index === 0 && <span className="best-mini">BEST</span>}</div></td><td><div className="metric-cell"><strong>{formatNumber(Number(row[result.selected_metric]), 4)}</strong><div className="metric-track"><span style={{ width: `${Math.min(100, row.bar)}%` }}/></div></div></td><td className="time-cell"><Clock3 size={13}/>{formatNumber(Number(row.training_seconds), 2)}s</td></tr>)}</tbody></table></div><div className="table-footnote">All models use the same {Math.round(result.dataset.test_samples / (result.dataset.train_samples + result.dataset.test_samples) * 100)}% test partition.</div></div>
              <div className="result-card insight-card"><div className="card-title-row"><div><h3>Experiment summary</h3><p>Dataset and evaluation details.</p></div><div className="summary-icon"><Activity size={17}/></div></div><div className="summary-list"><div><span>Task type</span><strong className="capitalize">{result.task}</strong></div><div><span>Target column</span><strong>{result.target}</strong></div><div><span>Rows evaluated</span><strong>{formatNumber(result.dataset.rows_used, 0)}</strong></div><div><span>Training samples</span><strong>{formatNumber(result.dataset.train_samples, 0)}</strong></div><div><span>Test samples</span><strong>{formatNumber(result.dataset.test_samples, 0)}</strong></div><div><span>Input features</span><strong>{formatNumber(result.dataset.features_used, 0)}</strong></div></div><div className="summary-note"><ShieldCheck size={15}/><span>Preprocessing was trained separately inside each model pipeline.</span></div></div>
            </div>
            <div className="results-grid lower-results">
              {result.confusion_matrix && <div className="result-card"><div className="card-title-row"><div><h3>Confusion matrix</h3><p>Correct and incorrect predictions for the top model.</p></div></div><div className="matrix-wrap"><table className="matrix-table"><thead><tr><th>Actual ↓ / Predicted →</th>{result.confusion_matrix.labels.map((label) => <th key={label}>{label}</th>)}</tr></thead><tbody>{result.confusion_matrix.matrix.map((row, index) => <tr key={index}><th>{result.confusion_matrix!.labels[index]}</th>{row.map((value, cellIndex) => <td key={cellIndex} className={index === cellIndex ? "matrix-correct" : "matrix-other"}>{value}</td>)}</tr>)}</tbody></table></div><div className="matrix-caption">Rows represent actual classes. Columns represent predicted classes.</div></div>}
              <div className="result-card feature-card"><div className="card-title-row"><div><h3>Top feature signals</h3><p>Model-derived feature importance for the top model.</p></div></div>{result.feature_importance.length ? <div className="feature-list">{result.feature_importance.slice(0, 8).map((item, index) => { const peak = result.feature_importance[0]?.importance || 1; return <div className="feature-row" key={item.feature}><div><span>{item.feature}</span><strong>{formatNumber(item.importance, 3)}</strong></div><div className="feature-track"><span style={{ width: `${Math.max(3, item.importance / peak * 100)}%` }}/></div></div>; })}</div> : <div className="empty-insight"><CircleHelp size={19}/><span>This model does not expose built-in coefficients or tree importance. Feature interpretation is not available for this selection.</span></div>}</div>
            </div>
            {result.model_errors.length > 0 && <div className="warning-note"><AlertTriangle size={16}/><span>{result.model_errors.length} selected model(s) could not be trained. The successful models are shown above.</span></div>}
            <div className="method-note"><div className="method-note-icon"><CircleHelp size={17}/></div><div><strong>How to read these results</strong><ul>{result.notes.map((note, index) => <li key={index}>{note}</li>)}</ul></div></div>
          </section>}

          {!preview && <section className="how-section" id="how-it-works"><div className="section-kicker">SIMPLE WORKFLOW</div><h2>From raw data to model insights</h2><div className="how-grid"><div><span className="how-step">01</span><div className="how-icon"><CloudUpload size={19}/></div><strong>Upload data</strong><p>Start with a CSV file. AutoML profiles the columns and highlights data quality.</p></div><div><span className="how-step">02</span><div className="how-icon"><WandSparkles size={19}/></div><strong>Configure models</strong><p>Select a target, prediction task and the evaluation metric that matters.</p></div><div><span className="how-step">03</span><div className="how-icon"><BarChart3 size={19}/></div><strong>Compare results</strong><p>Review a leaderboard, evaluation charts and signals from the best model.</p></div></div></section>}

          <footer className="footer"><span>AutoML Studio <span className="footer-dot">·</span> Academic project prototype</span><span>Built with Python & scikit-learn</span></footer>
        </div>
      </section>
    </main>
  );
}
