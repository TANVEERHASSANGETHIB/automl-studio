# AutoML Studio - 3-minute video narration scripts

These scripts are prepared for the two assignment videos. They are written for a clear, measured voice at approximately 120-130 words per minute. The exact final timing should be checked after synthesis through the supplied TTS endpoint.

## Video 1 - Research idea and methodology (approximately 3 minutes)

**0:00-0:25 | Introduction**

Hello. My research project is titled "Design and Development of a Lightweight Web-Based AutoML Platform for Transparent Comparison of Supervised Learning Algorithms." The project proposes AutoML Studio, a browser-based application that helps users compare machine-learning models on their own tabular datasets without writing Python code.

**0:25-0:55 | Problem statement**

Building a machine-learning experiment involves more than selecting an algorithm. Users must inspect their data, choose a target column, handle missing values, encode categories, scale numeric features, split the data and select suitable evaluation metrics. Beginners often need to write repetitive code for each of these steps. This can slow down learning and can also lead to unfair comparisons when models are evaluated using inconsistent preprocessing or data splits.

**0:55-1:25 | Existing work and research gap**

Automated machine learning already exists. Research systems such as auto-sklearn automate parts of algorithm and preprocessing selection, and recent surveys describe a broad range of AutoML methods. Therefore, this project does not claim to invent AutoML or to be the first automated model-comparison tool. The narrower research gap is the need for a lightweight educational web workflow that makes the process and comparison results easy to inspect, especially for users learning supervised machine learning.

**1:25-2:20 | Proposed methodology**

The proposed platform will accept CSV files and create a dataset profile showing rows, columns, data types, missing values and sample records. The user will select a prediction target and choose classification, regression or automatic task detection. The backend will apply numeric imputation and scaling, as well as categorical imputation and one-hot encoding. These transformations will be fitted inside each model pipeline using training data only. Candidate classifiers include Logistic Regression, Decision Trees, Random Forest, Extra Trees, K-Nearest Neighbors and Support Vector Machines. Regression candidates include Linear Regression, Ridge, tree-based regressors, K-Nearest Neighbors and Support Vector Regression. Models will share the same holdout split and will be compared with metrics appropriate to the task, including weighted F1, accuracy, R-squared, MAE and RMSE.

**2:20-3:00 | Expected contribution and conclusion**

The results will be presented in a ranked leaderboard with a confusion matrix for classification, available feature-importance signals and downloadable results. The application will be deployed as a Next.js frontend on Vercel and a separate Python FastAPI machine-learning service. Its contribution is an integrated, transparent and accessible learning tool, evaluated using public tabular datasets. Thank you.

## Video 2 - Working product demonstration (approximately 3 minutes)

**0:00-0:20 | Introduction**

Welcome to AutoML Studio, a web-based platform for automatically comparing supervised machine-learning models. In this demonstration, I will upload a dataset, inspect it, configure an experiment, train several models and review the results.

**0:20-0:55 | Upload and inspect a dataset**

I am starting with the sample customer-churn dataset. The platform reads the CSV and displays the number of rows and columns, the numeric and categorical features, missing values and duplicate records. It also provides a preview of the first records, so the user can understand the dataset before training any model. A user can also upload a CSV file using the upload area.

**0:55-1:25 | Configure the experiment**

Next, I select the target column, which is the value that the models should predict. The task can be detected automatically, or I can explicitly select classification or regression. For this customer-churn example, I will use classification and rank models using weighted F1-score. I can compare the full model family or choose a smaller group of algorithms.

**1:25-2:05 | Run model comparison**

I will now run the experiment. AutoML Studio applies the same train-and-test split to every selected model. Numeric and categorical preprocessing is fitted within each model pipeline using the training data, which helps prevent information from the test set leaking into training. The system trains Logistic Regression, Decision Tree, Random Forest, Extra Trees, K-Nearest Neighbors and Support Vector Machine models, then calculates the evaluation metrics.

**2:05-2:45 | Explain the results**

The leaderboard ranks the successful models using the selected metric. The top-performing model is identified for this dataset and this test split, not as a universally best algorithm. The experiment summary shows how many records and features were used. For classification, the confusion matrix shows correct and incorrect predictions by class. Where supported, the feature panel displays model-derived feature signals. These values are useful for inspection, but they are not proof of causation.

**2:45-3:00 | Export and close**

Finally, I can export the model comparison as a CSV file for further analysis. AutoML Studio makes the process of exploring and comparing classical machine-learning models easier to follow. Thank you for watching.

## Suggested on-screen sequence for Video 2

1. Landing dashboard before upload.
2. Click **Try sample data** or upload `customer_churn_demo.csv`.
3. Show dataset statistics and preview table.
4. Select `churn` as the target and classification as the task.
5. Keep all classification models selected and run comparison.
6. Show the leaderboard, top model, confusion matrix and feature signals.
7. Click **Export CSV**.
8. Optionally repeat the workflow using a numeric-target dataset with Regression selected, to show the second task family.

## Final voice integration checklist

- Use the user's supplied TTS endpoint; do not use ElevenLabs.
- Match the final audio duration to approximately 2:55-3:05.
- Use a calm, clear academic presentation voice and natural pauses at section transitions.
- Keep interface labels visible during the matching narration.
- Export each finished video as MP4, 1080p, with narration mixed clearly above background music (or use no music for an academic submission).
