import numpy as np
import pandas as pd
from .database import get_conn, load_students

def create_demo_data(n_students=300, seed=42):
    rng = np.random.default_rng(seed)
    departments = ["Computer Science", "Information Systems", "Information Technology"]
    courses = [
        ("CS101", "Introduction to Programming", "Computer Science", 3, 1, ""),
        ("CS102", "Programming II", "Computer Science", 3, 1, "CS101"),
        ("CS201", "Data Structures", "Computer Science", 3, 2, "CS102"),
        ("CS202", "Database Systems", "Computer Science", 3, 2, "CS102"),
        ("CS301", "Data Mining", "Computer Science", 3, 3, "CS201"),
        ("CS302", "Machine Learning", "Computer Science", 3, 3, "CS201"),
        ("IS101", "Information Systems", "Information Systems", 3, 1, ""),
        ("IS201", "Systems Analysis", "Information Systems", 3, 2, "IS101"),
        ("IS301", "Business Intelligence", "Information Systems", 3, 3, "IS201"),
        ("IT101", "Computer Fundamentals", "Information Technology", 3, 1, ""),
        ("IT201", "Computer Networks", "Information Technology", 3, 2, "IT101"),
        ("IT301", "Cyber Security", "Information Technology", 3, 3, "IT201"),
    ]
    with get_conn() as conn:
        count = conn.execute("SELECT COUNT(*) FROM students").fetchone()[0]
        if count:
            return
        pd.DataFrame(courses, columns=["course_id","course_name","department","credit_hours","level","prerequisite"]).to_sql("courses", conn, if_exists="append", index=False)
        rows, enrollments = [], []
        for i in range(1, n_students + 1):
            sid = f"S{i:04d}"
            dept = departments[(i-1) % 3]
            level = int(rng.integers(1, 5))
            attendance = float(np.clip(rng.normal(82, 12), 40, 100))
            study = float(np.clip(rng.normal(11, 4), 1, 25))
            failed = int(np.clip(rng.poisson(0.8 + (80-attendance)/30), 0, 6))
            absences = int(np.clip((100-attendance)*0.55 + rng.normal(0, 2), 0, 35))
            credits = int(rng.integers(15, 105))
            cgpa = float(np.clip(1.1 + attendance/100*1.7 + study/25*0.8 - failed*0.13 + rng.normal(0, .25), 0.5, 4))
            risk = "At Risk" if (attendance < 65 or failed >= 3 or cgpa < 2.0) else "Low Risk"
            rows.append((sid, f"Student {i:03d}", dept, level, round(cgpa,2), round(attendance,1),
                         round(study,1), failed, absences, credits, risk))
            eligible = [c for c in courses if c[2] == dept or c[2] == "Computer Science"]
            num = min(len(eligible), int(rng.integers(2, min(7, len(eligible))+1)))
            chosen = rng.choice(len(eligible), size=num, replace=False)
            completed_ids = set()
            for idx in chosen:
                c = eligible[int(idx)]
                grade = float(np.clip(cgpa*22 + rng.normal(8, 12), 0, 100))
                status = "Completed" if grade >= 50 else "Failed"
                enrollments.append((sid, c[0], round(grade,1), status))
                if status == "Completed":
                    completed_ids.add(c[0])
        conn.executemany("""INSERT INTO students VALUES (?,?,?,?,?,?,?,?,?,?,?)""", rows)
        conn.executemany("INSERT INTO enrollments (student_id, course_id, grade, status) VALUES (?,?,?,?)", enrollments)
