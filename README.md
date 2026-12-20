# Smart Quality Assurance & Academic Advising System

A Streamlit demo application for:
- Student academic records and CGPA overview
- Course recommendations based on completed prerequisites
- Quality-assurance document archive
- Course association-rule mining with Apriori
- Machine-learning comparison (Logistic Regression, Decision Tree, Random Forest)
- Dynamic CSV/Excel exploration, cleaning, visualization, and export

## 1. Requirements
- Python 3.10 or newer
- Windows, macOS, or Linux

## 2. Setup (Windows)
Open CMD or PowerShell inside the project folder:

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

## 3. Setup (macOS/Linux)
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

The application creates `data/demo.db` and synthetic student/course/enrollment data automatically on first run.

## 4. Main pages
1. Dashboard
2. Student Records
3. Academic Advisor
4. Quality Assurance Archive
5. Data Mining
6. ML Analysis
7. Dataset Explorer

## 5. Important notes
- The included records are synthetic demo data, not real student records.
- The course catalog and prerequisites are illustrative. Replace them with the approved college bylaws before using the advisor for official guidance.
- Academic-risk labels and model scores are for demonstration only.
- Do not upload identifiable or confidential college documents without authorization.
- The dynamic Dataset Explorer supports CSV and Excel files, previews, statistics, missing-value inspection, duplicate removal, cleaning, charts, correlation analysis, and CSV export.

## 6. Project structure
```text
smart_quality_assurance/
├── app.py
├── requirements.txt
├── README.md
├── core/
│   ├── database.py
│   ├── data.py
│   ├── advisor.py
│   ├── mining.py
│   ├── ml.py
│   ├── qa.py
│   └── analytics.py
├── data/
├── uploads/
└── reports/
```

## 7. Reset demo database
Stop Streamlit, delete `data/demo.db`, then run the app again. It will regenerate the demo data.
