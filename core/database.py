import sqlite3
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "demo.db"

def get_conn():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(DB_PATH)

def init_db():
    with get_conn() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS students (
            student_id TEXT PRIMARY KEY, student_name TEXT NOT NULL, department TEXT,
            level INTEGER, cgpa REAL, attendance_rate REAL, study_hours REAL,
            failed_courses INTEGER, absences INTEGER, credits_completed INTEGER,
            academic_risk TEXT)""")
        conn.execute("""CREATE TABLE IF NOT EXISTS courses (
            course_id TEXT PRIMARY KEY, course_name TEXT, department TEXT,
            credit_hours INTEGER, level INTEGER, prerequisite TEXT)""")
        conn.execute("""CREATE TABLE IF NOT EXISTS enrollments (
            id INTEGER PRIMARY KEY AUTOINCREMENT, student_id TEXT, course_id TEXT,
            grade REAL, status TEXT)""")
        conn.execute("""CREATE TABLE IF NOT EXISTS documents (
            id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT, category TEXT,
            academic_year TEXT, description TEXT, original_name TEXT,
            stored_path TEXT, uploaded_at TEXT)""")

def load_students():
    with get_conn() as conn:
        return pd.read_sql_query("SELECT * FROM students", conn)

def load_courses():
    with get_conn() as conn:
        return pd.read_sql_query("SELECT * FROM courses", conn)

def load_enrollments():
    with get_conn() as conn:
        return pd.read_sql_query("SELECT * FROM enrollments", conn)

def add_student(student_id, student_name, department, level, cgpa):
    with get_conn() as conn:
        conn.execute("""INSERT INTO students
        (student_id, student_name, department, level, cgpa, attendance_rate, study_hours,
         failed_courses, absences, credits_completed, academic_risk)
        VALUES (?, ?, ?, ?, ?, 85, 10, 0, 3, 30, ?)""",
        (student_id, student_name, department, level, cgpa, "At Risk" if cgpa < 2 else "Low Risk"))
