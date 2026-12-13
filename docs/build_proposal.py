from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle,
    KeepTogether, HRFlowable, ListFlowable, ListItem
)
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from reportlab.lib.colors import HexColor
from pathlib import Path

OUT = Path(__file__).resolve().parent / "automl_research_proposal_draft.pdf"
PAGE_W, PAGE_H = A4
NAVY = HexColor("#1D2440")
PURPLE = HexColor("#6553D2")
LAVENDER = HexColor("#F1EEFF")
PALE = HexColor("#F6F7FB")
TEXT = HexColor("#252A3F")
MUTED = HexColor("#6D7286")
BORDER = HexColor("#E4E6EF")
GREEN = HexColor("#1A936F")

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="CoverKicker", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=9, leading=13, textColor=PURPLE, spaceAfter=10, tracking=1.6))
styles.add(ParagraphStyle(name="CoverTitle", parent=styles["Title"], fontName="Helvetica-Bold", fontSize=29, leading=35, textColor=NAVY, alignment=TA_LEFT, spaceAfter=12))
styles.add(ParagraphStyle(name="CoverSub", parent=styles["Normal"], fontName="Helvetica", fontSize=12, leading=18, textColor=MUTED, spaceAfter=22))
styles.add(ParagraphStyle(name="H1x", parent=styles["Heading1"], fontName="Helvetica-Bold", fontSize=17, leading=22, textColor=NAVY, spaceBefore=7, spaceAfter=10, keepWithNext=True))
styles.add(ParagraphStyle(name="H2x", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=11.5, leading=15, textColor=PURPLE, spaceBefore=9, spaceAfter=5, keepWithNext=True))
styles.add(ParagraphStyle(name="Bodyx", parent=styles["BodyText"], fontName="Helvetica", fontSize=9.2, leading=14.2, textColor=TEXT, alignment=TA_JUSTIFY, spaceAfter=7))
styles.add(ParagraphStyle(name="BodySmall", parent=styles["BodyText"], fontName="Helvetica", fontSize=8.2, leading=12, textColor=TEXT, spaceAfter=4))
styles.add(ParagraphStyle(name="SmallMuted", parent=styles["BodyText"], fontName="Helvetica", fontSize=8, leading=11, textColor=MUTED, spaceAfter=3))
styles.add(ParagraphStyle(name="TableHead", parent=styles["BodyText"], fontName="Helvetica-Bold", fontSize=7.8, leading=10, textColor=colors.white, spaceAfter=0))
styles.add(ParagraphStyle(name="TableCell", parent=styles["BodyText"], fontName="Helvetica", fontSize=7.5, leading=10.3, textColor=TEXT, spaceAfter=0))
styles.add(ParagraphStyle(name="TableCellBold", parent=styles["BodyText"], fontName="Helvetica-Bold", fontSize=7.5, leading=10.3, textColor=NAVY, spaceAfter=0))
styles.add(ParagraphStyle(name="Callout", parent=styles["BodyText"], fontName="Helvetica", fontSize=9, leading=13.5, textColor=NAVY, spaceAfter=0))
styles.add(ParagraphStyle(name="Reference", parent=styles["BodyText"], fontName="Helvetica", fontSize=7.7, leading=11, leftIndent=14, firstLineIndent=-14, textColor=TEXT, spaceAfter=6, wordWrap="CJK"))
styles.add(ParagraphStyle(name="CenterSmall", parent=styles["BodyText"], fontName="Helvetica", fontSize=8, leading=11, alignment=TA_CENTER, textColor=MUTED))


def P(text, style="Bodyx"):
    return Paragraph(text, styles[style])


def bullet(text):
    return ListItem(P(text, "Bodyx"), leftIndent=13)


def make_table(data, widths, header=True, row_heights=None):
    converted=[]
    for ri, row in enumerate(data):
        converted.append([P(str(cell), "TableHead" if header and ri==0 else "TableCell") for cell in row])
    t=Table(converted, colWidths=widths, rowHeights=row_heights, repeatRows=1 if header else 0, hAlign="LEFT")
    commands=[
        ("VALIGN", (0,0), (-1,-1), "TOP"),
        ("LEFTPADDING", (0,0), (-1,-1), 7),
        ("RIGHTPADDING", (0,0), (-1,-1), 7),
        ("TOPPADDING", (0,0), (-1,-1), 7),
        ("BOTTOMPADDING", (0,0), (-1,-1), 7),
        ("LINEBELOW", (0,0), (-1,-1), 0.4, BORDER),
    ]
    if header:
        commands += [("BACKGROUND", (0,0), (-1,0), NAVY), ("LINEBELOW", (0,0), (-1,0), 0, NAVY)]
        for i in range(1,len(data)):
            if i % 2 == 0:
                commands.append(("BACKGROUND", (0,i), (-1,i), PALE))
    t.setStyle(TableStyle(commands))
    return t


def on_page(canvas, doc):
    canvas.saveState()
    if doc.page > 1:
        canvas.setStrokeColor(BORDER)
        canvas.setLineWidth(0.5)
        canvas.line(19*mm, PAGE_H-15*mm, PAGE_W-19*mm, PAGE_H-15*mm)
        canvas.setFont("Helvetica-Bold", 7.5)
        canvas.setFillColor(PURPLE)
        canvas.drawString(19*mm, PAGE_H-11.7*mm, "AUTOML STUDIO")
        canvas.setFont("Helvetica", 7.5)
        canvas.setFillColor(MUTED)
        canvas.drawRightString(PAGE_W-19*mm, PAGE_H-11.7*mm, "RESEARCH PROPOSAL")
        canvas.setStrokeColor(BORDER)
        canvas.line(19*mm, 15*mm, PAGE_W-19*mm, 15*mm)
        canvas.setFont("Helvetica", 7.5)
        canvas.setFillColor(MUTED)
        canvas.drawString(19*mm, 10.5*mm, "Draft for academic review - December 2026")
        canvas.drawRightString(PAGE_W-19*mm, 10.5*mm, f"Page {doc.page}")
    canvas.restoreState()


doc = SimpleDocTemplate(
    str(OUT), pagesize=A4,
    rightMargin=19*mm, leftMargin=19*mm,
    topMargin=22*mm, bottomMargin=22*mm,
    title="AutoML Studio - Research Proposal",
    author="Student Name - to be completed",
    subject="Design and evaluation of a web-based AutoML platform",
)
story=[]

# Cover
story += [Spacer(1, 18*mm), P("RESEARCH IDEA  /  PROJECT PROPOSAL", "CoverKicker"),
          P("AutoML Studio", "CoverTitle"),
          P("Design and Development of a Lightweight Web-Based AutoML Platform for Transparent Comparison of Supervised Learning Algorithms", "CoverSub"),
          HRFlowable(width="100%", thickness=2, color=PURPLE, spaceBefore=2, spaceAfter=18)]
meta_data=[
    [P("PREPARED BY", "SmallMuted"), P("STUDENT DETAILS", "SmallMuted")],
    [P("Student name", "TableCellBold"), P("[Enter first and last name]", "TableCell")],
    [P("Roll number", "TableCellBold"), P("[Enter roll number]", "TableCell")],
    [P("Course / program", "TableCellBold"), P("[Enter course and program]", "TableCell")],
    [P("Institution", "TableCellBold"), P("[Enter institution name]", "TableCell")],
    [P("Submission month", "TableCellBold"), P("December 2026", "TableCell")],
]
mt=Table(meta_data, colWidths=[43*mm, 112*mm], hAlign="LEFT")
mt.setStyle(TableStyle([
    ("BACKGROUND", (0,0), (-1,0), LAVENDER),
    ("BACKGROUND", (0,1), (0,-1), PALE),
    ("BOX", (0,0), (-1,-1), 0.6, BORDER),
    ("INNERGRID", (0,0), (-1,-1), 0.35, BORDER),
    ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
    ("LEFTPADDING", (0,0), (-1,-1), 10), ("RIGHTPADDING", (0,0), (-1,-1), 10),
    ("TOPPADDING", (0,0), (-1,-1), 9), ("BOTTOMPADDING", (0,0), (-1,-1), 9),
]))
story += [mt, Spacer(1, 18*mm)]
callout=Table([[P("<b>PROJECT SUMMARY</b><br/>A user uploads a tabular CSV file, selects the value to predict, and receives a consistent comparison of classical machine-learning models. The platform profiles data, applies training-safe preprocessing, ranks candidate models with task-appropriate metrics and presents interpretable evaluation summaries.", "Callout")]], colWidths=[155*mm])
callout.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,-1),LAVENDER),("BOX",(0,0),(-1,-1),0.7,HexColor("#DDD7FF")),("LEFTPADDING",(0,0),(-1,-1),13),("RIGHTPADDING",(0,0),(-1,-1),13),("TOPPADDING",(0,0),(-1,-1),12),("BOTTOMPADDING",(0,0),(-1,-1),12)]))
story += [callout, Spacer(1, 16*mm), P("Prepared as a combined research and implementation project. The research proposal and the working website will share the same scope and evaluation methodology.", "SmallMuted"), PageBreak()]

# Abstract and problem
story += [P("Abstract", "H1x"),
P("Automated machine learning (AutoML) seeks to reduce the manual effort involved in preparing data, choosing algorithms and evaluating predictive models. This proposal presents AutoML Studio, a lightweight browser-based platform for comparing classical supervised machine-learning models on user-uploaded tabular datasets. The proposed system will accept CSV files, profile columns and missing values, allow a user to select a target column, apply consistent preprocessing, train multiple classification or regression algorithms, and display a ranked performance leaderboard with supporting evaluation summaries. A Next.js frontend will be deployed on Vercel, while a Python FastAPI service will execute the data-processing and scikit-learn pipelines. The research will use public benchmark datasets representing classification and regression tasks, with an 80/20 holdout protocol and task-appropriate metrics. The project does not aim to invent a new AutoML search algorithm; its contribution is an accessible and transparent educational workflow that makes model comparisons understandable to users who may not be comfortable writing code.", "Bodyx"),
P("Keywords: Automated machine learning, AutoML, supervised learning, model comparison, classification, regression, scikit-learn, web application.", "BodySmall"),
P("1. Background and Context", "H1x"),
P("Machine-learning performance depends on more than choosing an estimator. A practical workflow also involves understanding the dataset, selecting the prediction target, handling missing values, encoding categorical features, scaling numeric features, splitting data correctly and selecting evaluation measures. These decisions can be difficult for learners who understand basic machine-learning concepts but have limited programming experience. As a result, students may spend substantial time building repetitive preprocessing and evaluation code before they can compare algorithms.", "Bodyx"),
P("AutoML addresses part of this challenge by automating design choices in a machine-learning pipeline. Existing systems demonstrate that algorithm selection, preprocessing selection and hyperparameter optimization can be performed systematically [1, 2]. This proposal focuses on a smaller, demonstrable scope: an educational platform that compares familiar supervised-learning models and exposes the evaluation results rather than hiding the process behind a single prediction score.", "Bodyx"),
P("2. Problem Statement", "H1x"),
P("Users who want to experiment with tabular machine learning often need to write separate code for data inspection, preprocessing, model training and evaluation. This makes it harder for beginners to conduct a consistent comparison of algorithms such as Logistic Regression, Decision Trees and Random Forests. Manual workflows can also introduce inconsistent preprocessing or data leakage if transformations are fitted before the training and test data are separated. A lightweight web-based tool is therefore proposed to standardize these steps and display model performance in a way that is easier to inspect.", "Bodyx"),
P("The central problem addressed by this study is: <b>How can a browser-based platform simplify and standardize the process of comparing classical supervised-learning algorithms on user-provided tabular datasets while keeping the evaluation process transparent?</b>", "Bodyx"),
P("3. Aim and Objectives", "H1x"),
ListFlowable([
    bullet("Design and implement a web application that accepts CSV datasets and produces an initial data-quality profile."),
    bullet("Implement automatic or user-selected classification and regression workflows with appropriate preprocessing."),
    bullet("Integrate a set of classical supervised-learning algorithms and compare them using a consistent train/test split."),
    bullet("Present performance metrics, a ranked leaderboard, a classification confusion matrix, supported feature-importance signals and downloadable results."),
    bullet("Evaluate functional correctness and compare model performance on public tabular benchmark datasets."),
], bulletType="bullet", leftIndent=15, bulletFontName="Helvetica", bulletFontSize=6, spaceAfter=5),]
story += [P("4. Research Questions", "H1x"),
P("RQ1. How can a lightweight web platform automate the main steps required to prepare and compare classical supervised-learning models on tabular CSV data?", "Bodyx"),
P("RQ2. How do selected classification and regression algorithms compare when evaluated with consistent preprocessing and task-appropriate metrics across different public datasets?", "Bodyx"),
P("RQ3. Can a compact visual leaderboard and supporting evaluation summaries make model comparison easier to inspect for users with introductory machine-learning knowledge?", "Bodyx"),
P("5. Scope and Delimitations", "H1x"),
P("The initial version will focus on structured tabular CSV data and supervised classification and regression. It will not cover image, audio, text, time-series or unsupervised-learning pipelines. The first release will use established scikit-learn estimators with fixed baseline settings rather than extensive automated hyperparameter search. The platform is an educational prototype, not a production decision system, and its output must not be used as the sole basis for medical, financial or other high-impact decisions.", "Bodyx"), PageBreak()]

# Literature review and gap
story += [P("6. Literature Review", "H1x"),
P("6.1 AutoML and pipeline automation", "H2x"),
P("Hutter, Kotthoff and Vanschoren describe AutoML as a collection of methods and systems intended to automate parts of the machine-learning development process. Their edited volume covers hyperparameter optimization, meta-learning, neural architecture search and implemented AutoML systems, showing that automated model construction is a broad research area rather than a single algorithm [3]. Baratchi et al. review the development of AutoML and identify three recurring components: the search space of possible pipeline decisions, the search strategy used to explore those decisions, and the performance-estimation method used to compare candidate pipelines [2]. These components provide a useful framework for defining the scope of this project.", "Bodyx"),
P("6.2 Established AutoML systems", "H2x"),
P("Feurer et al. introduce auto-sklearn, a system that combines algorithm selection, feature and data preprocessing choices, Bayesian optimization, meta-learning and ensemble construction [1]. Their work demonstrates that an AutoML system can search a large set of model and preprocessing configurations within a computational budget. AutoML Studio is intentionally narrower: rather than exploring a large search space, it will provide a curated set of well-known baseline estimators and make their comparative results visible. This distinction makes the proposed system more suitable for an academic demonstration of the modelling workflow.", "Bodyx"),
P("6.3 Machine-learning implementation foundations", "H2x"),
P("Pedregosa et al. present scikit-learn as a consistent Python library containing estimators, preprocessing utilities, model-selection tools and evaluation methods for supervised and unsupervised learning [4]. Its estimator and pipeline abstractions support the proposed architecture: each candidate model can be combined with the same data-preparation steps, trained on a training partition and evaluated on held-out examples. The platform will use these established components rather than reimplementing statistical algorithms.", "Bodyx"),
P("6.4 Benchmark data for evaluation", "H2x"),
P("The UCI Machine Learning Repository provides public datasets with documented characteristics and task definitions. The Breast Cancer Wisconsin (Diagnostic) dataset contains 569 instances and 30 real-valued features for a classification task [5]. The Bank Marketing dataset contains 45,211 instances with categorical and integer features for predicting term-deposit subscription [6]. The Wine Quality - White dataset contains 4,898 instances and can be used for a numeric quality-score regression task [7]. These datasets provide variation in dataset size, feature type and prediction task.", "Bodyx"),
P("7. Research Gap and Proposed Contribution", "H1x"),
P("The literature shows that AutoML systems already automate model and pipeline selection, so it would be inaccurate to claim that an automated model-comparison platform does not exist. The narrower gap addressed here is a course-scale, browser-based implementation that prioritizes a transparent comparison of familiar classical algorithms on a user's own CSV file. The proposed interface will expose the selected target, task type, preprocessing approach, ranking metric and per-model results. It will also distinguish the best score from a general claim that a model is universally best.", "Bodyx"),
P("The project contribution is therefore an integrated educational artifact and its evaluation: (1) an upload-to-comparison workflow, (2) consistent train-only preprocessing across candidate pipelines, (3) side-by-side classification and regression metrics, and (4) visual summaries that allow users to inspect the comparison. The work is an implementation and evaluation study, not a new learning algorithm or a claim of state-of-the-art predictive performance.", "Bodyx"),
PageBreak()]

# methodology
story += [P("8. Proposed Methodology", "H1x"),
P("8.1 Research approach", "H2x"),
P("The study will follow an applied system-development and quantitative evaluation approach. The software artifact will be designed, implemented and tested, after which its model-comparison workflow will be evaluated on documented public datasets. Functional testing will assess whether the application correctly handles valid and invalid inputs, while benchmark experiments will compare candidate estimators using consistent data partitions and metrics.", "Bodyx"),
P("8.2 System architecture", "H2x")]
arch_data=[
    ["Layer", "Technology", "Responsibility"],
    ["Frontend", "Next.js and TypeScript; hosted on Vercel", "Dataset upload, configuration, data preview, leaderboard and visual summaries."],
    ["API backend", "Python and FastAPI; hosted as a separate web service", "Validate CSV uploads, profile data, coordinate training and return JSON results."],
    ["ML engine", "pandas, NumPy and scikit-learn", "Preprocessing pipelines, model fitting, prediction and metric calculation."],
    ["Data handling", "Request-scoped upload processing", "Do not retain user CSV files as project data; return results to the current browser session."],
]
story += [make_table(arch_data, [27*mm, 53*mm, 75*mm]), Spacer(1, 6),
P("The frontend and training API will be deployed independently. This separates the user interface from the Python computation environment and allows the backend dependencies and resource settings to be managed without coupling them to the frontend deployment.", "Bodyx"),
P("8.3 Dataset selection and preparation", "H2x"),
P("Three public datasets will be used for the initial benchmark. They have been selected to cover small and medium-sized tabular data, classification and regression, and numeric as well as mixed feature types. Before experimentation, the target column and task type will be verified, duplicate records and missing values will be profiled, and any dataset-specific identifier or leakage-prone column will be reviewed before inclusion.", "Bodyx")]
data_rows=[
    ["Dataset", "Task", "Approx. scale", "Purpose"],
    ["Breast Cancer Wisconsin (Diagnostic) [5]", "Classification", "569 rows; 30 features", "Small numeric binary-classification benchmark."],
    ["Bank Marketing [6]", "Classification", "45,211 rows; 16 input features", "Larger mixed-type classification benchmark."],
    ["Wine Quality - White [7]", "Regression", "4,898 rows; 11 input features", "Numeric target regression benchmark."],
]
story += [make_table(data_rows, [48*mm, 25*mm, 38*mm, 44*mm]), Spacer(1, 6),
P("The application will accept CSV format. The initial implementation limit is 15 MB, 50,000 rows and 100 columns so that experiments remain suitable for a lightweight hosted demonstration. The Bank Marketing dataset is within the row limit; larger datasets will require sampling or a later expansion of the service.", "Bodyx"),
P("8.4 Preprocessing and data splitting", "H2x"),
P("After a target column is chosen, rows with missing target values will be excluded from that experiment. Input columns that are entirely empty or constant will be removed. Numeric input columns will use median imputation followed by standard scaling. Categorical columns will use most-frequent imputation followed by one-hot encoding with unknown categories handled safely. Each transformation will be placed inside a scikit-learn Pipeline and fitted only on the training partition. This reduces the risk of data leakage from the test set into preprocessing.", "Bodyx"),
P("The default evaluation will use an 80/20 train/test split with a fixed random seed. Classification will use stratified splitting where class frequencies permit it. The same partition will be used for every candidate model within a single comparison, so the leaderboard compares models on the same held-out records. A separate repeat-run analysis using multiple fixed seeds can be performed during final benchmarking to assess sensitivity to a single split.", "Bodyx"),
P("8.5 Candidate algorithms", "H2x"),
P("For classification, the system will compare Logistic Regression, Decision Tree, Random Forest, Extra Trees, K-Nearest Neighbors and Support Vector Machine. For regression, it will compare Linear Regression, Ridge Regression, Decision Tree Regressor, Random Forest Regressor, Extra Trees Regressor, K-Nearest Neighbors Regressor and Support Vector Regression. The selected task will determine which model family is available. Users may select a subset or allow the platform to run the full supported family.", "Bodyx")]

# methodology continued and expected results
story += [P("8. Proposed Methodology (continued)", "H1x"),
P("8.6 Evaluation metrics", "H2x")]
metric_rows=[
    ["Task", "Metric", "Interpretation"],
    ["Classification", "Accuracy", "Proportion of all held-out predictions that are correct."],
    ["Classification", "Weighted precision", "Precision averaged across classes using class support as weights."],
    ["Classification", "Weighted recall", "Recall averaged across classes using class support as weights."],
    ["Classification", "Weighted F1-score", "Weighted harmonic mean of precision and recall; used as the default ranking metric."],
    ["Regression", "R2 score", "Proportion of target variance explained by the model relative to a mean baseline."],
    ["Regression", "MAE", "Average absolute prediction error in the target's units."],
    ["Regression", "RMSE", "Square root of average squared error; penalizes larger errors more strongly."],
]
story += [make_table(metric_rows, [27*mm, 39*mm, 89*mm]), Spacer(1, 6),
P("The leaderboard will sort models according to a user-selected metric. Higher values are preferred for accuracy, precision, recall, weighted F1 and R2. Lower values are preferred for MAE and RMSE. The displayed winner will be described as the best model for the selected dataset, target, split and metric only; it will not be presented as universally superior.", "Bodyx"),
P("8.7 Result presentation", "H2x"),
P("The results page will show the ranked model table, selected metric, model training time and dataset split sizes. For classification, the top-ranked model will include a confusion matrix. Where the estimator exposes native feature importance or coefficients, the platform will display a ranked feature-signal view. This view is model-dependent and will be labelled as a feature-importance signal, not a causal explanation. The user will be able to export the leaderboard as a CSV file.", "Bodyx"),
P("8.8 Testing and evaluation plan", "H2x"),
ListFlowable([
    bullet("API tests: verify health status, valid CSV profiling, successful classification training and rejection of unsupported file formats."),
    bullet("Frontend tests: verify file selection, dataset preview, target selection, task configuration, model selection, comparison results and CSV export."),
    bullet("Data-quality tests: include missing feature values, missing target values, constant columns, duplicate column names and invalid target selections."),
    bullet("Benchmark experiments: execute the same comparison protocol on the three selected public datasets and record performance metrics and runtime."),
    bullet("Repeatability check: rerun the benchmark with additional fixed random seeds and summarize metric variation where time and compute resources permit."),
], bulletType="bullet", leftIndent=15, bulletFontName="Helvetica", bulletFontSize=6, spaceAfter=5),
P("The current software prototype implements the upload, preprocessing, training, metric, leaderboard and export workflow. The repeat-seed benchmark and any formal user study are planned evaluation activities and will be reported only after they are actually completed.", "Bodyx"),
P("9. Expected Outcomes", "H1x"),
ListFlowable([
    bullet("A working web application that accepts tabular CSV data and profiles its structure."),
    bullet("A reusable backend that trains and evaluates classification and regression estimators with consistent preprocessing."),
    bullet("A visual model leaderboard and downloadable comparison results."),
    bullet("A documented comparison of classical algorithms across multiple public tabular datasets."),
    bullet("A public source-code repository, deployment instructions and a short demonstration video."),
], bulletType="bullet", leftIndent=15, bulletFontName="Helvetica", bulletFontSize=6, spaceAfter=5),
P("10. Limitations, Ethics and Risk Management", "H1x"),
P("The first version is limited to tabular CSV data and baseline model settings. It does not perform broad hyperparameter optimization, cross-validation within the web interface, user authentication, persistent experiment history or automated model deployment. A single holdout score can be sensitive to the selected split, so repeated evaluation is recommended before drawing strong conclusions. Feature-importance measures may be unavailable for some estimators and should not be interpreted as causal explanations. Users should avoid uploading personal, confidential or regulated data to the academic demo. The platform is for education and experimentation and is not a substitute for expert validation in high-impact domains.", "Bodyx"),
P("11. Indicative Work Plan", "H1x")]
plan_rows=[
    ["Stage", "Activities", "Output"],
    ["1", "Finalize literature review, scope, research questions and benchmark plan.", "Approved proposal and evaluation design."],
    ["2", "Complete backend API, preprocessing pipelines and model evaluation.", "Working training API and tests."],
    ["3", "Complete dashboard, dataset preview, leaderboard and export.", "Integrated web application."],
    ["4", "Run benchmark experiments, correct issues and deploy services.", "Public demo and recorded results."],
    ["5", "Prepare research narration and final walkthrough video.", "Three-minute video for submission."],
]
story += [make_table(plan_rows, [17*mm, 88*mm, 50*mm]), Spacer(1, 12)]

# References
story += [P("References", "H1x"),
P("[1] Feurer, M., Klein, A., Eggensperger, K., Springenberg, J. T., Blum, M., &amp; Hutter, F. (2015). Efficient and Robust Automated Machine Learning. <i>Advances in Neural Information Processing Systems 28</i>. https://papers.neurips.cc/paper_files/paper/2015/hash/11d0e6287202fced83f79975ec59a3a6-Abstract.html", "Reference"),
P("[2] Baratchi, M., Wang, C., Limmer, S., van Rijn, J. N., Hoos, H., Bäck, T., &amp; Olhofer, M. (2024). Automated machine learning: past, present and future. <i>Artificial Intelligence Review, 57</i>, Article 122. https://doi.org/10.1007/s10462-024-10726-1", "Reference"),
P("[3] Hutter, F., Kotthoff, L., &amp; Vanschoren, J. (Eds.). (2019). <i>Automated Machine Learning: Methods, Systems, Challenges.</i> Springer. https://doi.org/10.1007/978-3-030-05318-5", "Reference"),
P("[4] Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., Blondel, M., Prettenhofer, P., Weiss, R., Dubourg, V., Vanderplas, J., Passos, A., Cournapeau, D., Brucher, M., Perrot, M., &amp; Duchesnay, E. (2011). Scikit-learn: Machine Learning in Python. <i>Journal of Machine Learning Research, 12</i>, 2825-2830. https://jmlr.org/papers/v12/pedregosa11a.html", "Reference"),
P("[5] Wolberg, W., Street, N., &amp; Mangasarian, O. (1995). Breast Cancer Wisconsin (Diagnostic) [Dataset]. UCI Machine Learning Repository, Dataset 17. https://doi.org/10.24432/C5DW2B", "Reference"),
P("[6] Moro, S., Rita, P., &amp; Cortez, P. (2014). Bank Marketing [Dataset]. UCI Machine Learning Repository, Dataset 222. https://doi.org/10.24432/C5K306", "Reference"),
P("[7] Cortez, P., Cerdeira, A., Almeida, F., Matos, T., &amp; Reis, J. (2009). Wine Quality [Dataset], White subset. UCI Machine Learning Repository, Dataset 186. https://doi.org/10.24432/C56S3T", "Reference"),
Spacer(1, 12),
HRFlowable(width="100%", thickness=0.7, color=BORDER, spaceBefore=4, spaceAfter=10),
P("Submission note", "H2x"),
P("This is a proposal draft with student identity fields intentionally left blank. Before final submission, replace the identity placeholders, confirm the course-specific formatting requirements and ensure the final experiments and deployed features match the statements in the document. The video narration will be prepared separately after the TTS endpoint and final deployment URL are available.", "Bodyx"),
]

doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
print(OUT)
