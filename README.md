Student Scholarship Eligibility System

A database-driven Student Scholarship Eligibility System built with Python, Streamlit, SQLite, Altair, and Pandas. Designed as a DBMS project demonstrating Third Normal Form (3NF) schema design, database views, nested subqueries, aggregate analytics, and a rule-based approval workflow.

✨ Key Features

📊 Executive Dashboard: Interactive Altair charts displaying application status breakdowns, applications per scholarship, CGPA vs. family income bubble plots, and average CGPA across departments.

✅ Approval Desk: Step-by-step application review queue with live eligibility rule checks (CGPA, Family Income, Attendance %, Backlogs, and Category), decision undo, and bulk rule-based auto-evaluation.

📋 Scholarship-Wise Applications: Filterable table backed by database views (v_scholarship_applications) to inspect applications by scheme and status.

🛠️ Manage Data (CRUD): Add, update, and delete students, academic semester records, and scholarship applications—automatically resetting affected decided applications to PENDING when eligibility criteria change.

🔍 Eligibility Checker: Instant single-student vs. single-scholarship rule verification with pass/fail indicators.

🧮 SQL Queries Explorer: Built-in runner showcasing nested subqueries and aggregate SQL queries with live output tables.

📐 ER Diagram & 3NF Documentation: Embedded Graphviz Entity-Relationship diagram and step-by-step normalization breakdown up to 3NF.

🗄️ Database Schema (3NF)

The relational database is normalized to Third Normal Form (3NF) to eliminate repeating groups, partial dependencies, and transitive dependencies:

STUDENT: Core student profile (student_id, name, email, phone, department, category, family_income).

ACADEMIC_RECORD: Semester-wise performance (record_id, student_id, semester, cgpa, attendance_pct, backlogs).

SCHOLARSHIP: Scholarship scheme details (scholarship_id, name, provider, amount, last_date).

ELIGIBILITY_CRITERIA: Rules per scheme (criteria_id, scholarship_id, min_cgpa, max_income, min_attendance, max_backlogs, allowed_category).

APPLICATION: Resolves the many-to-many relationship between students and scholarships (application_id, student_id, scholarship_id, apply_date, status).

🚀 Getting Started

Prerequisites

Python 3.9 or higher

Graphviz (optional, for rendering the ER diagram locally if needed by your environment)

Installation

Clone the repository:

git clone https://github.com/pratyushmaharna/scholarship-eligibility-Project.git
cd "scholarship-eligibility-Project"


Install the required Python packages:

pip install streamlit pandas altair


Run the Streamlit application:

streamlit run app.py


Open the local URL shown in your terminal (typically http://localhost:8501) in your browser.

📁 Project Structure

scholarship-eligibility-Project/
├── app.py          # Main Streamlit dashboard & UI tabs
├── db.py           # SQLite connection, views, queries, and eligibility logic
└── README.md       # Project documentation


👤 Author

Pratyush Maharna — @pratyushmaharna
