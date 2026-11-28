"""SQLite version of the Student Scholarship Eligibility Database.

Same tables, sample data, views and queries as scholarship_project.sql, so the
Streamlit dashboard runs with nothing to install. The PL/SQL procedure is
mirrored by assign_eligibility() below (SQLite has no PL/SQL).
"""
import sqlite3
from pathlib import Path

import pandas as pd

DB_PATH = Path(__file__).with_name("scholarship.db")

SCHEMA = """
CREATE TABLE student (
  student_id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT UNIQUE, phone TEXT,
  department TEXT, category TEXT CHECK (category IN ('GEN','OBC','SC','ST','EWS')),
  family_income INTEGER NOT NULL
);
CREATE TABLE academic_record (
  record_id INTEGER PRIMARY KEY, student_id INTEGER NOT NULL REFERENCES student(student_id),
  semester INTEGER NOT NULL, cgpa REAL CHECK (cgpa BETWEEN 0 AND 10),
  attendance_pct REAL CHECK (attendance_pct BETWEEN 0 AND 100), backlogs INTEGER DEFAULT 0,
  UNIQUE (student_id, semester)
);
CREATE TABLE scholarship (
  scholarship_id INTEGER PRIMARY KEY, name TEXT NOT NULL, provider TEXT,
  amount INTEGER NOT NULL, last_date TEXT
);
CREATE TABLE eligibility_criteria (
  criteria_id INTEGER PRIMARY KEY,
  scholarship_id INTEGER NOT NULL UNIQUE REFERENCES scholarship(scholarship_id),
  min_cgpa REAL NOT NULL, max_income INTEGER NOT NULL, min_attendance REAL NOT NULL,
  max_backlogs INTEGER NOT NULL, allowed_category TEXT DEFAULT 'ALL'
);
CREATE TABLE application (
  application_id INTEGER PRIMARY KEY,
  student_id INTEGER NOT NULL REFERENCES student(student_id),
  scholarship_id INTEGER NOT NULL REFERENCES scholarship(scholarship_id),
  apply_date TEXT DEFAULT (date('now')),
  status TEXT DEFAULT 'PENDING' CHECK (status IN ('PENDING','ELIGIBLE','NOT ELIGIBLE')),
  UNIQUE (student_id, scholarship_id)
);

CREATE VIEW v_latest_academic AS
SELECT a.record_id, a.student_id, a.semester, a.cgpa, a.attendance_pct, a.backlogs
FROM academic_record a
WHERE a.semester = (SELECT MAX(r.semester) FROM academic_record r WHERE r.student_id = a.student_id);

CREATE VIEW v_scholarship_applications AS
SELECT sc.scholarship_id, sc.name AS scholarship, s.student_id, s.name AS student,
       s.department, s.category, a.cgpa, s.family_income, ap.apply_date, ap.status
FROM application ap
JOIN scholarship sc ON sc.scholarship_id = ap.scholarship_id
JOIN student s ON s.student_id = ap.student_id
JOIN v_latest_academic a ON a.student_id = s.student_id;

CREATE VIEW v_scholarship_summary AS
SELECT sc.scholarship_id, sc.name AS scholarship,
       COUNT(ap.application_id) AS total,
       SUM(CASE WHEN ap.status = 'ELIGIBLE' THEN 1 ELSE 0 END) AS eligible,
       SUM(CASE WHEN ap.status = 'NOT ELIGIBLE' THEN 1 ELSE 0 END) AS not_eligible,
       SUM(CASE WHEN ap.status = 'PENDING' THEN 1 ELSE 0 END) AS pending
FROM scholarship sc LEFT JOIN application ap ON ap.scholarship_id = sc.scholarship_id
GROUP BY sc.scholarship_id, sc.name;
"""

STUDENTS = [
    (1, "Rahul Das", "rahul@gift.edu", "9000000001", "CSE", "GEN", 450000),
    (2, "Priya Nayak", "priya@gift.edu", "9000000002", "CSE", "OBC", 220000),
    (3, "Amit Sahu", "amit@gift.edu", "9000000003", "ECE", "SC", 180000),
    (4, "Sneha Patra", "sneha@gift.edu", "9000000004", "CSE", "GEN", 750000),
    (5, "Ravi Behera", "ravi@gift.edu", "9000000005", "ME", "ST", 150000),
    (6, "Anita Mishra", "anita@gift.edu", "9000000006", "EEE", "OBC", 300000),
    (7, "Kiran Panda", "kiran@gift.edu", "9000000007", "CSE", "EWS", 200000),
    (8, "Suman Jena", "suman@gift.edu", "9000000008", "CIVIL", "GEN", 500000),
    (9, "Deepa Rout", "deepa@gift.edu", "9000000009", "ECE", "SC", 120000),
    (10, "Manoj Swain", "manoj@gift.edu", "9000000010", "ME", "OBC", 260000),
]
ACADEMIC = [
    (1, 1, 4, 8.2, 88, 0), (2, 1, 5, 8.5, 90, 0), (3, 2, 4, 7.1, 80, 0),
    (4, 2, 5, 7.4, 82, 0), (5, 3, 5, 6.8, 76, 1), (6, 4, 5, 9.1, 95, 0),
    (7, 5, 5, 7.0, 80, 0), (8, 6, 5, 7.9, 85, 0), (9, 7, 5, 8.8, 92, 0),
    (10, 8, 5, 5.9, 70, 2), (11, 9, 5, 8.0, 89, 0), (12, 10, 4, 7.6, 82, 0),
    (13, 10, 5, 7.2, 78, 1),
]
SCHOLARSHIPS = [
    (1, "Merit Excellence Scholarship", "State Government", 50000, "2026-12-31"),
    (2, "Post Matric SC Scholarship", "Central Government", 40000, "2026-12-20"),
    (3, "Need Based Financial Aid", "University Trust", 30000, "2026-12-15"),
    (4, "OBC Merit-cum-Means Scholarship", "State Government", 35000, "2026-12-25"),
]
CRITERIA = [
    (1, 1, 8.0, 800000, 85, 0, "ALL"), (2, 2, 6.0, 250000, 75, 2, "SC"),
    (3, 3, 6.5, 300000, 75, 1, "ALL"), (4, 4, 7.0, 300000, 80, 1, "OBC"),
]
APPLICATIONS = [
    (1, 1, 1, "2026-11-05"), (2, 1, 3, "2026-11-05"), (3, 2, 3, "2026-11-06"),
    (4, 2, 4, "2026-11-06"), (5, 3, 2, "2026-11-07"), (6, 4, 1, "2026-11-07"),
    (7, 5, 1, "2026-11-08"), (8, 6, 4, "2026-11-08"), (9, 7, 3, "2026-11-09"),
    (10, 7, 1, "2026-11-09"), (11, 8, 3, "2026-11-10"), (12, 9, 2, "2026-11-10"),
    (13, 5, 3, "2026-11-11"), (14, 6, 3, "2026-11-11"),
]

# Same queries as section 4 of scholarship_project.sql
QUERIES = {
    "Q1. Students with CGPA above the average (nested subquery)": """
SELECT name, department
FROM   student
WHERE  student_id IN (SELECT student_id
                      FROM   v_latest_academic
                      WHERE  cgpa > (SELECT AVG(cgpa) FROM v_latest_academic))""",
    "Q2. Eligible student / scholarship pairs (EXISTS)": """
SELECT s.name AS student, sc.name AS scholarship
FROM   student s
JOIN   v_latest_academic a ON a.student_id = s.student_id
CROSS JOIN scholarship sc
WHERE  EXISTS (SELECT 1
               FROM   eligibility_criteria e
               WHERE  e.scholarship_id = sc.scholarship_id
               AND    a.cgpa            >= e.min_cgpa
               AND    s.family_income   <= e.max_income
               AND    a.attendance_pct  >= e.min_attendance
               AND    a.backlogs        <= e.max_backlogs
               AND   (e.allowed_category = 'ALL' OR e.allowed_category = s.category))
ORDER BY s.name, sc.name""",
    "Q3. Applications per scholarship (aggregates)": """
SELECT sc.name AS scholarship,
       COUNT(ap.application_id)    AS total_applications,
       ROUND(AVG(a.cgpa), 2)       AS avg_cgpa,
       ROUND(AVG(s.family_income)) AS avg_income
FROM   scholarship sc
LEFT JOIN application ap      ON ap.scholarship_id = sc.scholarship_id
LEFT JOIN student s           ON s.student_id      = ap.student_id
LEFT JOIN v_latest_academic a ON a.student_id      = s.student_id
GROUP BY sc.name
ORDER BY total_applications DESC""",
    "Q4. Scholarship with the most applications (nested + HAVING)": """
SELECT sc.name AS scholarship, COUNT(*) AS total
FROM   application ap
JOIN   scholarship sc ON sc.scholarship_id = ap.scholarship_id
GROUP BY sc.name
HAVING COUNT(*) = (SELECT MAX(cnt)
                   FROM  (SELECT COUNT(*) AS cnt
                          FROM   application
                          GROUP BY scholarship_id))""",
    "Q5. Students who have not applied (NOT IN)": """
SELECT student_id, name, department
FROM   student
WHERE  student_id NOT IN (SELECT student_id FROM application)""",
    "Q6. Departments with average CGPA above overall average": """
SELECT s.department, COUNT(*) AS students, ROUND(AVG(a.cgpa), 2) AS avg_cgpa
FROM   student s
JOIN   v_latest_academic a ON a.student_id = s.student_id
GROUP BY s.department
HAVING AVG(a.cgpa) > (SELECT AVG(cgpa) FROM v_latest_academic)""",
    "Q7. Topper of each department (correlated subquery)": """
SELECT s.department, s.name, a.cgpa
FROM   student s
JOIN   v_latest_academic a ON a.student_id = s.student_id
WHERE  a.cgpa = (SELECT MAX(a2.cgpa)
                 FROM   student s2
                 JOIN   v_latest_academic a2 ON a2.student_id = s2.student_id
                 WHERE  s2.department = s.department)
ORDER BY s.department""",
}


def connect(path=DB_PATH):
    """Open the database, creating and filling it on first use."""
    conn = sqlite3.connect(path, check_same_thread=False)
    conn.execute("PRAGMA foreign_keys = ON")
    exists = conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name='student'"
    ).fetchone()
    if not exists:
        conn.executescript(SCHEMA)
        conn.executemany("INSERT INTO student VALUES (?,?,?,?,?,?,?)", STUDENTS)
        conn.executemany("INSERT INTO academic_record VALUES (?,?,?,?,?,?)", ACADEMIC)
        conn.executemany("INSERT INTO scholarship VALUES (?,?,?,?,?)", SCHOLARSHIPS)
        conn.executemany("INSERT INTO eligibility_criteria VALUES (?,?,?,?,?,?,?)", CRITERIA)
        conn.executemany(
            "INSERT INTO application (application_id, student_id, scholarship_id, apply_date)"
            " VALUES (?,?,?,?)", APPLICATIONS)
        conn.commit()
    return conn


def run(conn, sql, params=()):
    return pd.read_sql_query(sql, conn, params=params)


def assign_eligibility(conn):
    """Python/SQL equivalent of the PL/SQL procedure: decide every PENDING application."""
    conn.execute("""
        UPDATE application SET status = CASE WHEN EXISTS (
            SELECT 1
            FROM student s
            JOIN v_latest_academic a      ON a.student_id = s.student_id
            JOIN eligibility_criteria e   ON e.scholarship_id = application.scholarship_id
            WHERE s.student_id = application.student_id
              AND a.cgpa           >= e.min_cgpa
              AND s.family_income  <= e.max_income
              AND a.attendance_pct >= e.min_attendance
              AND a.backlogs       <= e.max_backlogs
              AND (e.allowed_category = 'ALL' OR e.allowed_category = s.category))
          THEN 'ELIGIBLE' ELSE 'NOT ELIGIBLE' END
        WHERE status = 'PENDING'""")
    conn.commit()


def verdict(conn, application_id):
    """Rule-based verdict (ELIGIBLE / NOT ELIGIBLE) for ONE application, without saving it."""
    return conn.execute("""
        SELECT CASE WHEN EXISTS (
            SELECT 1
            FROM student s
            JOIN v_latest_academic a      ON a.student_id = s.student_id
            JOIN eligibility_criteria e   ON e.scholarship_id = ap.scholarship_id
            WHERE s.student_id = ap.student_id
              AND a.cgpa           >= e.min_cgpa
              AND s.family_income  <= e.max_income
              AND a.attendance_pct >= e.min_attendance
              AND a.backlogs       <= e.max_backlogs
              AND (e.allowed_category = 'ALL' OR e.allowed_category = s.category))
          THEN 'ELIGIBLE' ELSE 'NOT ELIGIBLE' END
        FROM application ap WHERE ap.application_id = ?""", (application_id,)).fetchone()[0]


def set_status(conn, application_id, status):
    conn.execute("UPDATE application SET status = ? WHERE application_id = ?", (status, application_id))
    conn.commit()


def reset_status(conn):
    conn.execute("UPDATE application SET status = 'PENDING'")
    conn.commit()


def apply_for(conn, student_id, scholarship_id, apply_date=None):
    """Insert a new PENDING application. Returns False if the pair already exists."""
    nxt = conn.execute("SELECT COALESCE(MAX(application_id), 0) + 1 FROM application").fetchone()[0]
    try:
        if apply_date:
            conn.execute("INSERT INTO application (application_id, student_id, scholarship_id, apply_date)"
                         " VALUES (?,?,?,?)", (nxt, int(student_id), int(scholarship_id), apply_date))
        else:
            conn.execute("INSERT INTO application (application_id, student_id, scholarship_id) VALUES (?,?,?)",
                         (nxt, int(student_id), int(scholarship_id)))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False


# ------------------------------------------------------------ approval desk
def conditions(conn, student_id, scholarship_id):
    """Compare one student with one scheme. Returns (table, all_conditions_met)."""
    s = run(conn, """SELECT s.category, s.family_income, a.cgpa, a.attendance_pct, a.backlogs
                     FROM student s JOIN v_latest_academic a ON a.student_id = s.student_id
                     WHERE s.student_id = ?""", (int(student_id),)).iloc[0]
    e = run(conn, "SELECT * FROM eligibility_criteria WHERE scholarship_id = ?",
            (int(scholarship_id),)).iloc[0]
    rows = [
        ("CGPA", f"{s.cgpa:g}", f">= {e.min_cgpa:g}", bool(s.cgpa >= e.min_cgpa)),
        ("Family income", f"{int(s.family_income):,}", f"<= {int(e.max_income):,}",
         bool(s.family_income <= e.max_income)),
        ("Attendance %", f"{s.attendance_pct:g}", f">= {e.min_attendance:g}",
         bool(s.attendance_pct >= e.min_attendance)),
        ("Backlogs", f"{int(s.backlogs)}", f"<= {int(e.max_backlogs)}",
         bool(s.backlogs <= e.max_backlogs)),
        ("Category", str(s.category), str(e.allowed_category),
         bool(e.allowed_category == "ALL" or e.allowed_category == s.category)),
    ]
    df = pd.DataFrame(rows, columns=["Condition", "Student value", "Required", "Met"])
    return df, bool(df["Met"].all())


def pending(conn):
    """PENDING applications with everything the reviewer needs."""
    return run(conn, """
        SELECT ap.application_id, ap.apply_date, s.student_id, s.name AS student,
               s.department, s.category, s.family_income, a.cgpa, a.attendance_pct,
               a.backlogs, sc.scholarship_id, sc.name AS scholarship, sc.amount
        FROM application ap
        JOIN student s            ON s.student_id = ap.student_id
        JOIN v_latest_academic a  ON a.student_id = s.student_id
        JOIN scholarship sc       ON sc.scholarship_id = ap.scholarship_id
        WHERE ap.status = 'PENDING'
        ORDER BY ap.application_id""")


def decide(conn, application_id, decision):
    """Approve or reject ONE application (mirrors the PL/SQL procedure decide_application).
    Returns (ok, message). Approval is refused when the conditions are not met."""
    row = conn.execute("SELECT student_id, scholarship_id FROM application WHERE application_id = ?",
                       (int(application_id),)).fetchone()
    if row is None:
        return False, "Application not found."
    if decision == "APPROVE":
        _, ok = conditions(conn, row[0], row[1])
        if not ok:
            return False, "Conditions not met - cannot approve."
        new_status = "ELIGIBLE"
    elif decision == "REJECT":
        new_status = "NOT ELIGIBLE"
    else:
        return False, "Decision must be APPROVE or REJECT."
    conn.execute("UPDATE application SET status = ? WHERE application_id = ?",
                 (new_status, int(application_id)))
    conn.commit()
    return True, new_status


def set_pending(conn, application_id):
    conn.execute("UPDATE application SET status = 'PENDING' WHERE application_id = ?",
                 (int(application_id),))
    conn.commit()


# --------------------------------------------- add / edit / delete (CRUD)
def _next(conn, table, col):
    return conn.execute(f"SELECT COALESCE(MAX({col}), 0) + 1 FROM {table}").fetchone()[0]


def update_application(conn, application_id, student_id, scholarship_id, apply_date):
    """Edit an application. If the student or scheme changes, the status goes back to PENDING."""
    old = conn.execute("SELECT student_id, scholarship_id FROM application WHERE application_id = ?",
                       (int(application_id),)).fetchone()
    if old is None:
        return False, "Application not found."
    changed = (old[0], old[1]) != (int(student_id), int(scholarship_id))
    try:
        with conn:
            if changed:
                conn.execute("UPDATE application SET student_id = ?, scholarship_id = ?, apply_date = ?, "
                             "status = 'PENDING' WHERE application_id = ?",
                             (int(student_id), int(scholarship_id), apply_date, int(application_id)))
            else:
                conn.execute("UPDATE application SET apply_date = ? WHERE application_id = ?",
                             (apply_date, int(application_id)))
    except sqlite3.IntegrityError:
        return False, "That student has already applied for that scholarship."
    return True, ("Application updated and moved back to PENDING for review." if changed
                  else "Application date updated.")


def delete_application(conn, application_id):
    with conn:
        conn.execute("DELETE FROM application WHERE application_id = ?", (int(application_id),))


def _latest(conn, student_id):
    return conn.execute("""SELECT s.category, s.family_income, a.semester, a.cgpa, a.attendance_pct, a.backlogs
                           FROM student s JOIN v_latest_academic a ON a.student_id = s.student_id
                           WHERE s.student_id = ?""", (int(student_id),)).fetchone()


def add_student(conn, name, email, phone, department, category, income,
                semester, cgpa, attendance, backlogs):
    """Add a student with a first academic record. Raises sqlite3.IntegrityError on a duplicate email."""
    sid = _next(conn, "student", "student_id")
    with conn:
        conn.execute("INSERT INTO student VALUES (?,?,?,?,?,?,?)",
                     (sid, name, email or None, phone or None, department or None, category, int(income)))
        conn.execute("INSERT INTO academic_record VALUES (?,?,?,?,?,?)",
                     (_next(conn, "academic_record", "record_id"), sid, int(semester),
                      float(cgpa), float(attendance), int(backlogs)))
    return sid


def update_student(conn, student_id, name, email, phone, department, category, income,
                   semester, cgpa, attendance, backlogs):
    """Edit a student and the academic record of the given semester (created if missing).
    If anything that affects eligibility changed, decided applications return to PENDING.
    Returns how many applications were sent back for review. Raises sqlite3.IntegrityError on a duplicate email."""
    before = _latest(conn, student_id)
    with conn:
        conn.execute("""UPDATE student SET name = ?, email = ?, phone = ?, department = ?,
                        category = ?, family_income = ? WHERE student_id = ?""",
                     (name, email or None, phone or None, department or None, category,
                      int(income), int(student_id)))
        rec = conn.execute("SELECT record_id FROM academic_record WHERE student_id = ? AND semester = ?",
                           (int(student_id), int(semester))).fetchone()
        if rec:
            conn.execute("UPDATE academic_record SET cgpa = ?, attendance_pct = ?, backlogs = ? "
                         "WHERE record_id = ?", (float(cgpa), float(attendance), int(backlogs), rec[0]))
        else:
            conn.execute("INSERT INTO academic_record VALUES (?,?,?,?,?,?)",
                         (_next(conn, "academic_record", "record_id"), int(student_id), int(semester),
                          float(cgpa), float(attendance), int(backlogs)))
    reset = 0
    if before != _latest(conn, student_id):
        reset = conn.execute("UPDATE application SET status = 'PENDING' "
                             "WHERE student_id = ? AND status <> 'PENDING'", (int(student_id),)).rowcount
        conn.commit()
    return reset


def delete_student(conn, student_id):
    """Delete a student with their applications and academic records. Returns applications removed."""
    with conn:
        n = conn.execute("DELETE FROM application WHERE student_id = ?", (int(student_id),)).rowcount
        conn.execute("DELETE FROM academic_record WHERE student_id = ?", (int(student_id),))
        conn.execute("DELETE FROM student WHERE student_id = ?", (int(student_id),))
    return n
