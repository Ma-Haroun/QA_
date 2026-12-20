import pandas as pd

def get_student_summary(student_id, students, enrollments, courses):
    match = students[students.student_id == student_id]
    if match.empty:
        return None
    s = match.iloc[0]
    history = enrollments[(enrollments.student_id == student_id) & (enrollments.status == "Completed")]
    return {"cgpa": float(s.cgpa), "completed": int(len(history)),
            "status": "At Risk" if s.academic_risk == "At Risk" else "Good Standing"}

def recommend_courses(student_id, students, enrollments, courses):
    match = students[students.student_id == student_id]
    if match.empty:
        return pd.DataFrame()
    s = match.iloc[0]
    completed = set(enrollments[(enrollments.student_id == student_id) &
                                (enrollments.status == "Completed")].course_id)
    attempted = set(enrollments[enrollments.student_id == student_id].course_id)
    recs = []
    for _, course in courses.iterrows():
        if course.course_id in completed or course.course_id in attempted:
            continue
        prereq = str(course.prerequisite).strip()
        if prereq and prereq not in completed:
            continue
        expected = min(100, max(50, float(s.cgpa) * 22 + 10))
        projected = (float(s.cgpa) * max(1, int(s.credits_completed)) +
                     (expected / 25) * int(course.credit_hours)) / (max(1, int(s.credits_completed)) + int(course.credit_hours))
        recs.append({"Course ID": course.course_id, "Course": course.course_name,
                     "Credits": int(course.credit_hours), "Prerequisite": prereq or "None",
                     "Estimated grade": round(expected, 1), "Estimated projected GPA": round(min(4, projected), 2)})
    return pd.DataFrame(recs).sort_values(["Estimated projected GPA", "Credits"], ascending=[False, False]) if recs else pd.DataFrame()
