import streamlit as st
import pandas as pd
from core.database import init_db, load_students, load_courses, load_enrollments
from core.data import create_demo_data
from core.advisor import get_student_summary, recommend_courses
from core.mining import get_course_rules
from core.ml import train_models
from core.qa import save_document, list_documents, get_document_path
from core.analytics import dataset_overview, clean_dataset, make_chart
from pathlib import Path

st.set_page_config(page_title="Smart QA & Academic Advisor", page_icon="🎓", layout="wide")

BASE_DIR = Path(__file__).parent
init_db()
if load_students().empty:
    create_demo_data()

st.sidebar.title("🎓 Smart QA")
st.sidebar.caption("Quality Assurance & Academic Advising")
page = st.sidebar.radio("Navigation", [
    "Dashboard", "Student Records", "Academic Advisor",
    "Quality Assurance Archive", "Data Mining", "ML Analysis",
    "Dataset Explorer"
])
st.sidebar.divider()
st.sidebar.caption("Demo data • SQLite • Streamlit")

students = load_students()
courses = load_courses()
enrollments = load_enrollments()

if page == "Dashboard":
    st.title("Smart Quality Assurance & Academic Advising")
    st.write("A demo platform for academic performance analysis, course advising, and quality-document archiving.")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Students", f"{len(students):,}")
    c2.metric("Courses", f"{len(courses):,}")
    c3.metric("Enrollments", f"{len(enrollments):,}")
    c4.metric("Documents", f"{len(list_documents()):,}")
    if not students.empty:
        st.subheader("Academic overview")
        a, b = st.columns(2)
        with a:
            st.plotly_chart(make_chart(students, "department", "count", "Students by Department"), use_container_width=True)
        with b:
            st.plotly_chart(make_chart(students, "cgpa", "histogram", "CGPA Distribution"), use_container_width=True)
        st.subheader("Student performance snapshot")
        st.dataframe(students[["student_id", "student_name", "department", "level", "cgpa", "academic_risk"]].head(12), use_container_width=True)
    st.info("All displayed records are synthetic demo data. Do not upload identifiable student records without college approval.")

elif page == "Student Records":
    st.title("Student Records")
    st.caption("Browse the synthetic student records and academic indicators.")
    if not students.empty:
        dept = st.selectbox("Filter by department", ["All"] + sorted(students.department.unique().tolist()))
        view = students if dept == "All" else students[students.department == dept]
        st.dataframe(view, use_container_width=True)
        st.download_button("Download student records CSV", view.to_csv(index=False).encode("utf-8"), "student_records.csv", "text/csv")
    with st.expander("Add a demo student"):
        with st.form("add_student"):
            sid = st.text_input("Student ID")
            name = st.text_input("Student name")
            department = st.selectbox("Department", ["Computer Science", "Information Systems", "Information Technology"])
            level = st.selectbox("Level", [1, 2, 3, 4])
            cgpa = st.number_input("CGPA", 0.0, 4.0, 2.5, 0.01)
            submitted = st.form_submit_button("Save student")
            if submitted:
                from core.database import add_student
                if not sid.strip() or not name.strip():
                    st.error("Student ID and name are required.")
                else:
                    try:
                        add_student(sid.strip(), name.strip(), department, int(level), float(cgpa))
                        st.success("Student added. Refresh the page to see the new record.")
                    except Exception as e:
                        st.error(f"Could not save student: {e}")

elif page == "Academic Advisor":
    st.title("Academic Advisor")
    st.write("Select a student to review their academic standing and receive eligible course recommendations.")
    if students.empty:
        st.warning("No student records available.")
    else:
        selected = st.selectbox("Student", students.student_id.tolist(),
                                format_func=lambda x: f"{x} — {students.loc[students.student_id == x, 'student_name'].iloc[0]}")
        summary = get_student_summary(selected, students, enrollments, courses)
        if summary:
            c1, c2, c3 = st.columns(3)
            c1.metric("Current CGPA", f"{summary['cgpa']:.2f} / 4.00")
            c2.metric("Completed courses", summary["completed"])
            c3.metric("Academic status", summary["status"])
            st.subheader("Eligible course recommendations")
            recs = recommend_courses(selected, students, enrollments, courses)
            if recs.empty:
                st.success("No eligible courses remain in the demo course catalog.")
            else:
                st.dataframe(recs, use_container_width=True, hide_index=True)
                st.caption("Expected grades are illustrative estimates based on the student's current CGPA, not guaranteed outcomes.")
                st.download_button("Download recommendations", recs.to_csv(index=False).encode("utf-8"),
                                   f"{selected}_recommendations.csv", "text/csv")
            with st.expander("Completed course history"):
                history = enrollments[(enrollments.student_id == selected) & (enrollments.status == "Completed")]
                st.dataframe(history.merge(courses[["course_id", "course_name", "credit_hours"]], on="course_id", how="left"),
                             use_container_width=True)

elif page == "Quality Assurance Archive":
    st.title("Quality Assurance Document Archive")
    st.write("Upload, describe, search, and download quality-assurance documents.")
    uploaded = st.file_uploader("Upload a document", type=["pdf", "docx", "doc", "xlsx", "xls", "csv", "txt", "png", "jpg", "jpeg"])
    col1, col2 = st.columns(2)
    with col1:
        doc_title = st.text_input("Document title")
        category = st.selectbox("Category", ["Course Specification", "Course Report", "Program Report", "Survey", "Meeting Minutes", "Other"])
    with col2:
        academic_year = st.text_input("Academic year", "2026/2027")
        description = st.text_input("Description")
    if st.button("Save document", disabled=uploaded is None):
        if not doc_title.strip():
            st.error("Enter a document title.")
        else:
            save_document(uploaded, doc_title.strip(), category, academic_year.strip(), description.strip())
            st.success("Document uploaded and archived.")
            st.rerun()
    st.subheader("Archived documents")
    docs = list_documents()
    query = st.text_input("Search title, category, or academic year")
    if query:
        docs = docs[docs.astype(str).apply(lambda col: col.str.contains(query, case=False, na=False)).any(axis=1)]
    if docs.empty:
        st.info("No documents found.")
    else:
        st.dataframe(docs.drop(columns=["stored_path"], errors="ignore"), use_container_width=True, hide_index=True)
        for _, row in docs.iterrows():
            path = get_document_path(row["stored_path"])
            if path.exists():
                with open(path, "rb") as f:
                    st.download_button(f"Download: {row['title']}", f.read(), row["original_name"], key=f"doc_{row['id']}")

elif page == "Data Mining":
    st.title("Student Performance Pattern Mining")
    st.write("Discover course combinations that frequently occur in students' completed-course histories.")
    rules = get_course_rules(enrollments, courses)
    if rules.empty:
        st.warning("Not enough completed course transactions to generate association rules.")
    else:
        st.caption("Apriori association rules. Support = frequency of a course combination; confidence = likelihood of the consequent given the antecedent.")
        st.dataframe(rules, use_container_width=True, hide_index=True)
        st.download_button("Download association rules", rules.to_csv(index=False).encode("utf-8"),
                           "course_association_rules.csv", "text/csv")

elif page == "ML Analysis":
    st.title("Machine Learning Analysis")
    st.write("Train classification models to identify students who may need academic support.")
    if students.empty:
        st.warning("No student data available.")
    else:
        target = "academic_risk"
        features = ["attendance_rate", "study_hours", "failed_courses", "absences", "credits_completed"]
        if students[target].nunique() < 2:
            st.warning("The demo dataset needs both risk classes to train a classifier.")
        else:
            if st.button("Train and compare models", type="primary"):
                with st.spinner("Training models..."):
                    results, details = train_models(students, features, target)
                st.session_state["ml_results"] = results
                st.session_state["ml_details"] = details
            if "ml_results" in st.session_state:
                st.subheader("Model comparison")
                st.dataframe(st.session_state["ml_results"], use_container_width=True, hide_index=True)
                st.bar_chart(st.session_state["ml_results"].set_index("Model")["Accuracy"])
                st.subheader("Best model details")
                st.write(st.session_state["ml_details"])
            st.info("The target label is generated for demonstration. Model metrics are educational and should not be used for real student decisions.")

elif page == "Dataset Explorer":
    st.title("Dynamic Dataset Explorer")
    st.write("Upload a CSV or Excel dataset. General exploration and cleaning tools work with different column names.")
    file = st.file_uploader("Choose CSV or Excel", type=["csv", "xlsx", "xls"], key="dataset_upload")
    if file is not None:
        try:
            df = pd.read_csv(file) if file.name.lower().endswith(".csv") else pd.read_excel(file)
            st.session_state["uploaded_df"] = df
        except Exception as e:
            st.error(f"Could not read dataset: {e}")
    if "uploaded_df" in st.session_state:
        df = st.session_state["uploaded_df"].copy()
        st.subheader("Dataset overview")
        overview = dataset_overview(df)
        a, b, c = st.columns(3)
        a.metric("Rows", overview["rows"])
        b.metric("Columns", overview["columns"])
        c.metric("Duplicate rows", overview["duplicates"])
        st.write("Column types")
        st.dataframe(pd.DataFrame({"Column": df.columns, "Data type": df.dtypes.astype(str).values}), use_container_width=True)
        st.write("Preview")
        st.dataframe(df.head(20), use_container_width=True)
        st.write("Descriptive statistics")
        st.dataframe(df.describe(include="all").transpose(), use_container_width=True)
        st.subheader("Data quality")
        missing = df.isna().sum().rename("Missing values").to_frame()
        st.dataframe(missing, use_container_width=True)
        st.subheader("Cleaning")
        missing_strategy = st.selectbox("Missing-value strategy", ["Keep", "Drop rows with missing values", "Fill numeric with median / categorical with mode"])
        remove_duplicates = st.checkbox("Remove duplicate rows", value=True)
        if st.button("Apply cleaning"):
            cleaned = clean_dataset(df, missing_strategy, remove_duplicates)
            st.session_state["cleaned_df"] = cleaned
            st.success(f"Cleaning complete: {len(df)} → {len(cleaned)} rows.")
        if "cleaned_df" in st.session_state:
            cleaned = st.session_state["cleaned_df"]
            st.dataframe(cleaned.head(20), use_container_width=True)
            st.download_button("Download cleaned CSV", cleaned.to_csv(index=False).encode("utf-8"), "cleaned_dataset.csv", "text/csv")
        st.subheader("Visualization")
        numeric = df.select_dtypes(include="number").columns.tolist()
        categorical = df.select_dtypes(exclude="number").columns.tolist()
        chart_col = st.selectbox("Column for chart", list(df.columns))
        chart_type = st.selectbox("Chart type", ["Histogram", "Bar chart", "Box plot"])
        if st.button("Generate chart"):
            try:
                st.plotly_chart(make_chart(df, chart_col, chart_type.lower(), f"{chart_type}: {chart_col}"), use_container_width=True)
            except Exception as e:
                st.error(f"Chart could not be generated: {e}")
        if len(numeric) >= 2:
            st.subheader("Correlation")
            st.dataframe(df[numeric].corr(), use_container_width=True)
            st.plotly_chart(__import__("plotly.express", fromlist=["imshow"]).imshow(df[numeric].corr(), text_auto=True, title="Correlation heatmap"), use_container_width=True)
