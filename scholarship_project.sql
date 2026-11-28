/* =====================================================================
   PROJECT : Student Scholarship Eligibility Database
   SUBJECT : DBMS            DATABASE : Oracle (SQL + PL/SQL)

   HOW TO RUN
   - Oracle Live SQL / SQL Developer: run the script section by section
     (each numbered section below). In SQL Developer use "Run Script" (F5).
   - Blocks that end with a line containing only "/" are PL/SQL blocks.

   ---------------------------------------------------------------------
   ER DIAGRAM (entities, keys, relationships)
   ---------------------------------------------------------------------
   STUDENT (PK student_id)
       1 ---- M  ACADEMIC_RECORD (PK record_id, FK student_id)
       1 ---- M  APPLICATION     (PK application_id, FK student_id)
   SCHOLARSHIP (PK scholarship_id)
       1 ---- 1  ELIGIBILITY_CRITERIA (PK criteria_id, FK scholarship_id)
       1 ---- M  APPLICATION     (FK scholarship_id)
   STUDENT M ---- N SCHOLARSHIP is resolved by APPLICATION.

   ---------------------------------------------------------------------
   NORMALIZATION (up to 3NF)
   ---------------------------------------------------------------------
   Unnormalized: (student_id, name, dept, category, income, semester, cgpa,
     attendance, backlogs, scholarship_name, provider, amount, min_cgpa,
     max_income, ..., apply_date, status)
   1NF : atomic values only, repeating groups (many semesters / many
         applications per student) moved to separate rows.
   2NF : remove partial dependencies.
         name, dept, category, income depend only on student_id   -> STUDENT
         cgpa, attendance, backlogs depend on (student_id, sem)   -> ACADEMIC_RECORD
         scholarship_name, provider, amount depend on scholarship -> SCHOLARSHIP
   3NF : remove transitive dependencies.
         min_cgpa, max_income, ... are rules of the scholarship, not of an
         application                                              -> ELIGIBILITY_CRITERIA
         status, apply_date depend on the (student, scholarship) pair
                                                                  -> APPLICATION
   Every non-key attribute now depends on the key, the whole key and
   nothing but the key  =>  3NF.
   ===================================================================== */


/* ---------------------------------------------------------------------
   0. CLEAN-UP (optional: only when you want to re-run from scratch)
   --------------------------------------------------------------------- */
BEGIN
  FOR t IN (SELECT table_name FROM user_tables
            WHERE table_name IN ('APPLICATION','ELIGIBILITY_CRITERIA',
                                 'ACADEMIC_RECORD','SCHOLARSHIP','STUDENT')) LOOP
    EXECUTE IMMEDIATE 'DROP TABLE ' || t.table_name || ' CASCADE CONSTRAINTS';
  END LOOP;
  BEGIN
    EXECUTE IMMEDIATE 'DROP SEQUENCE application_seq';
  EXCEPTION
    WHEN OTHERS THEN NULL;
  END;
END;
/


/* ---------------------------------------------------------------------
   1. CREATE TABLES (3NF)
   --------------------------------------------------------------------- */
CREATE TABLE student (
  student_id     NUMBER        PRIMARY KEY,
  name           VARCHAR2(60)  NOT NULL,
  email          VARCHAR2(80)  UNIQUE,
  phone          VARCHAR2(15),
  department     VARCHAR2(30),
  category       VARCHAR2(10)  CHECK (category IN ('GEN','OBC','SC','ST','EWS')),
  family_income  NUMBER(10)    NOT NULL
);

CREATE TABLE academic_record (
  record_id      NUMBER        PRIMARY KEY,
  student_id     NUMBER        NOT NULL REFERENCES student(student_id),
  semester       NUMBER(2)     NOT NULL,
  cgpa           NUMBER(4,2)   CHECK (cgpa BETWEEN 0 AND 10),
  attendance_pct NUMBER(5,2)   CHECK (attendance_pct BETWEEN 0 AND 100),
  backlogs       NUMBER(2)     DEFAULT 0,
  UNIQUE (student_id, semester)
);

CREATE TABLE scholarship (
  scholarship_id NUMBER        PRIMARY KEY,
  name           VARCHAR2(80)  NOT NULL,
  provider       VARCHAR2(60),
  amount         NUMBER(10)    NOT NULL,
  last_date      DATE
);

CREATE TABLE eligibility_criteria (
  criteria_id      NUMBER       PRIMARY KEY,
  scholarship_id   NUMBER       NOT NULL UNIQUE REFERENCES scholarship(scholarship_id),
  min_cgpa         NUMBER(4,2)  NOT NULL,
  max_income       NUMBER(10)   NOT NULL,
  min_attendance   NUMBER(5,2)  NOT NULL,
  max_backlogs     NUMBER(2)    NOT NULL,
  allowed_category VARCHAR2(10) DEFAULT 'ALL'   -- 'ALL' or one category
);

CREATE TABLE application (
  application_id NUMBER        PRIMARY KEY,
  student_id     NUMBER        NOT NULL REFERENCES student(student_id),
  scholarship_id NUMBER        NOT NULL REFERENCES scholarship(scholarship_id),
  apply_date     DATE          DEFAULT SYSDATE,
  status         VARCHAR2(15)  DEFAULT 'PENDING'
                 CHECK (status IN ('PENDING','ELIGIBLE','NOT ELIGIBLE')),
  UNIQUE (student_id, scholarship_id)
);


/* ---------------------------------------------------------------------
   2. SAMPLE DATA
   --------------------------------------------------------------------- */
-- Students
INSERT INTO student VALUES (1,  'Rahul Das',    'rahul@gift.edu',  '9000000001', 'CSE',   'GEN', 450000);
INSERT INTO student VALUES (2,  'Priya Nayak',  'priya@gift.edu',  '9000000002', 'CSE',   'OBC', 220000);
INSERT INTO student VALUES (3,  'Amit Sahu',    'amit@gift.edu',   '9000000003', 'ECE',   'SC',  180000);
INSERT INTO student VALUES (4,  'Sneha Patra',  'sneha@gift.edu',  '9000000004', 'CSE',   'GEN', 750000);
INSERT INTO student VALUES (5,  'Ravi Behera',  'ravi@gift.edu',   '9000000005', 'ME',    'ST',  150000);
INSERT INTO student VALUES (6,  'Anita Mishra', 'anita@gift.edu',  '9000000006', 'EEE',   'OBC', 300000);
INSERT INTO student VALUES (7,  'Kiran Panda',  'kiran@gift.edu',  '9000000007', 'CSE',   'EWS', 200000);
INSERT INTO student VALUES (8,  'Suman Jena',   'suman@gift.edu',  '9000000008', 'CIVIL', 'GEN', 500000);
INSERT INTO student VALUES (9,  'Deepa Rout',   'deepa@gift.edu',  '9000000009', 'ECE',   'SC',  120000);
INSERT INTO student VALUES (10, 'Manoj Swain',  'manoj@gift.edu',  '9000000010', 'ME',    'OBC', 260000);

-- Academic records (record_id, student_id, semester, cgpa, attendance, backlogs)
INSERT INTO academic_record VALUES (1,  1, 4, 8.20, 88, 0);
INSERT INTO academic_record VALUES (2,  1, 5, 8.50, 90, 0);
INSERT INTO academic_record VALUES (3,  2, 4, 7.10, 80, 0);
INSERT INTO academic_record VALUES (4,  2, 5, 7.40, 82, 0);
INSERT INTO academic_record VALUES (5,  3, 5, 6.80, 76, 1);
INSERT INTO academic_record VALUES (6,  4, 5, 9.10, 95, 0);
INSERT INTO academic_record VALUES (7,  5, 5, 7.00, 80, 0);
INSERT INTO academic_record VALUES (8,  6, 5, 7.90, 85, 0);
INSERT INTO academic_record VALUES (9,  7, 5, 8.80, 92, 0);
INSERT INTO academic_record VALUES (10, 8, 5, 5.90, 70, 2);
INSERT INTO academic_record VALUES (11, 9, 5, 8.00, 89, 0);
INSERT INTO academic_record VALUES (12, 10, 4, 7.60, 82, 0);
INSERT INTO academic_record VALUES (13, 10, 5, 7.20, 78, 1);

-- Scholarship schemes
INSERT INTO scholarship VALUES (1, 'Merit Excellence Scholarship', 'State Government', 50000, DATE '2026-12-31');
INSERT INTO scholarship VALUES (2, 'Post Matric SC Scholarship',   'Central Government', 40000, DATE '2026-12-20');
INSERT INTO scholarship VALUES (3, 'Need Based Financial Aid',     'University Trust',   30000, DATE '2026-12-15');
INSERT INTO scholarship VALUES (4, 'OBC Merit-cum-Means Scholarship', 'State Government', 35000, DATE '2026-12-25');

-- Eligibility conditions (criteria_id, scholarship_id, min_cgpa, max_income, min_attendance, max_backlogs, category)
INSERT INTO eligibility_criteria VALUES (1, 1, 8.00, 800000, 85, 0, 'ALL');
INSERT INTO eligibility_criteria VALUES (2, 2, 6.00, 250000, 75, 2, 'SC');
INSERT INTO eligibility_criteria VALUES (3, 3, 6.50, 300000, 75, 1, 'ALL');
INSERT INTO eligibility_criteria VALUES (4, 4, 7.00, 300000, 80, 1, 'OBC');

-- Applications (all start as PENDING; the PL/SQL procedure decides the status)
INSERT INTO application VALUES (1,  1, 1, DATE '2026-11-05', 'PENDING');
INSERT INTO application VALUES (2,  1, 3, DATE '2026-11-05', 'PENDING');
INSERT INTO application VALUES (3,  2, 3, DATE '2026-11-06', 'PENDING');
INSERT INTO application VALUES (4,  2, 4, DATE '2026-11-06', 'PENDING');
INSERT INTO application VALUES (5,  3, 2, DATE '2026-11-07', 'PENDING');
INSERT INTO application VALUES (6,  4, 1, DATE '2026-11-07', 'PENDING');
INSERT INTO application VALUES (7,  5, 1, DATE '2026-11-08', 'PENDING');
INSERT INTO application VALUES (8,  6, 4, DATE '2026-11-08', 'PENDING');
INSERT INTO application VALUES (9,  7, 3, DATE '2026-11-09', 'PENDING');
INSERT INTO application VALUES (10, 7, 1, DATE '2026-11-09', 'PENDING');
INSERT INTO application VALUES (11, 8, 3, DATE '2026-11-10', 'PENDING');
INSERT INTO application VALUES (12, 9, 2, DATE '2026-11-10', 'PENDING');
INSERT INTO application VALUES (13, 5, 3, DATE '2026-11-11', 'PENDING');
INSERT INTO application VALUES (14, 6, 3, DATE '2026-11-11', 'PENDING');
COMMIT;


/* ---------------------------------------------------------------------
   3. VIEWS
   --------------------------------------------------------------------- */
-- 3.1 latest semester record of every student (used by the other objects)
CREATE OR REPLACE VIEW v_latest_academic AS
SELECT a.record_id, a.student_id, a.semester, a.cgpa, a.attendance_pct, a.backlogs
FROM   academic_record a
WHERE  a.semester = (SELECT MAX(r.semester)
                     FROM   academic_record r
                     WHERE  r.student_id = a.student_id);

-- 3.2 scholarship-wise applications (one row per application)
CREATE OR REPLACE VIEW v_scholarship_applications AS
SELECT sc.scholarship_id, sc.name AS scholarship, s.student_id, s.name AS student,
       s.department, s.category, a.cgpa, s.family_income, ap.apply_date, ap.status
FROM   application ap
JOIN   scholarship sc        ON sc.scholarship_id = ap.scholarship_id
JOIN   student s             ON s.student_id      = ap.student_id
JOIN   v_latest_academic a   ON a.student_id      = s.student_id;

-- 3.3 scholarship-wise summary (counts by status)
CREATE OR REPLACE VIEW v_scholarship_summary AS
SELECT sc.scholarship_id, sc.name AS scholarship,
       COUNT(ap.application_id)                                   AS total,
       SUM(CASE WHEN ap.status = 'ELIGIBLE'     THEN 1 ELSE 0 END) AS eligible,
       SUM(CASE WHEN ap.status = 'NOT ELIGIBLE' THEN 1 ELSE 0 END) AS not_eligible,
       SUM(CASE WHEN ap.status = 'PENDING'      THEN 1 ELSE 0 END) AS pending
FROM   scholarship sc
LEFT JOIN application ap ON ap.scholarship_id = sc.scholarship_id
GROUP BY sc.scholarship_id, sc.name;

-- Use the views
SELECT * FROM v_scholarship_applications ORDER BY scholarship_id, student_id;
SELECT * FROM v_scholarship_summary;


/* ---------------------------------------------------------------------
   4. SQL QUERIES (nested subqueries + aggregate functions)
   --------------------------------------------------------------------- */
-- Q1. Students whose CGPA is above the average CGPA (nested subquery)
SELECT name, department
FROM   student
WHERE  student_id IN (SELECT student_id
                      FROM   v_latest_academic
                      WHERE  cgpa > (SELECT AVG(cgpa) FROM v_latest_academic));

-- Q2. Eligible student / scholarship pairs from the stored criteria (EXISTS)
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
ORDER BY s.name, sc.name;

-- Q3. Applications per scholarship with average CGPA and income (aggregates)
SELECT sc.name AS scholarship,
       COUNT(ap.application_id)      AS total_applications,
       ROUND(AVG(a.cgpa), 2)         AS avg_cgpa,
       ROUND(AVG(s.family_income))   AS avg_income
FROM   scholarship sc
LEFT JOIN application ap       ON ap.scholarship_id = sc.scholarship_id
LEFT JOIN student s            ON s.student_id      = ap.student_id
LEFT JOIN v_latest_academic a  ON a.student_id      = s.student_id
GROUP BY sc.name
ORDER BY total_applications DESC;

-- Q4. Scholarship(s) with the maximum number of applications (nested + HAVING)
SELECT sc.name AS scholarship, COUNT(*) AS total
FROM   application ap
JOIN   scholarship sc ON sc.scholarship_id = ap.scholarship_id
GROUP BY sc.name
HAVING COUNT(*) = (SELECT MAX(cnt)
                   FROM  (SELECT COUNT(*) AS cnt
                          FROM   application
                          GROUP BY scholarship_id));

-- Q5. Students who have not applied for any scholarship (NOT IN)
SELECT student_id, name, department
FROM   student
WHERE  student_id NOT IN (SELECT student_id FROM application);

-- Q6. Departments whose average CGPA is above the overall average
SELECT s.department, COUNT(*) AS students, ROUND(AVG(a.cgpa), 2) AS avg_cgpa
FROM   student s
JOIN   v_latest_academic a ON a.student_id = s.student_id
GROUP BY s.department
HAVING AVG(a.cgpa) > (SELECT AVG(cgpa) FROM v_latest_academic);

-- Q7. Topper of each department (correlated subquery)
SELECT s.department, s.name, a.cgpa
FROM   student s
JOIN   v_latest_academic a ON a.student_id = s.student_id
WHERE  a.cgpa = (SELECT MAX(a2.cgpa)
                 FROM   student s2
                 JOIN   v_latest_academic a2 ON a2.student_id = s2.student_id
                 WHERE  s2.department = s.department)
ORDER BY s.department;


/* ---------------------------------------------------------------------
   5. PL/SQL
   --------------------------------------------------------------------- */
-- 5.1 Function: checks one student against one scholarship
CREATE OR REPLACE FUNCTION fn_check_eligibility (
  p_student     NUMBER,
  p_scholarship NUMBER
) RETURN VARCHAR2
IS
  v_income  student.family_income%TYPE;
  v_cat     student.category%TYPE;
  v_cgpa    academic_record.cgpa%TYPE;
  v_att     academic_record.attendance_pct%TYPE;
  v_back    academic_record.backlogs%TYPE;
  v_crit    eligibility_criteria%ROWTYPE;
BEGIN
  SELECT s.family_income, s.category, a.cgpa, a.attendance_pct, a.backlogs
  INTO   v_income, v_cat, v_cgpa, v_att, v_back
  FROM   student s
  JOIN   v_latest_academic a ON a.student_id = s.student_id
  WHERE  s.student_id = p_student;

  SELECT * INTO v_crit
  FROM   eligibility_criteria
  WHERE  scholarship_id = p_scholarship;

  IF  v_cgpa   >= v_crit.min_cgpa
  AND v_income <= v_crit.max_income
  AND v_att    >= v_crit.min_attendance
  AND v_back   <= v_crit.max_backlogs
  AND (v_crit.allowed_category = 'ALL' OR v_crit.allowed_category = v_cat)
  THEN
    RETURN 'ELIGIBLE';
  ELSE
    RETURN 'NOT ELIGIBLE';
  END IF;
EXCEPTION
  WHEN NO_DATA_FOUND THEN
    RETURN 'NOT ELIGIBLE';      -- no academic record or no criteria defined
END fn_check_eligibility;
/

-- 5.2 Procedure: assigns eligibility status to every PENDING application
CREATE OR REPLACE PROCEDURE assign_eligibility
IS
  CURSOR c_pending IS
    SELECT application_id, student_id, scholarship_id
    FROM   application
    WHERE  status = 'PENDING';

  v_status       VARCHAR2(15);
  v_eligible     NUMBER := 0;
  v_not_eligible NUMBER := 0;
BEGIN
  FOR r IN c_pending LOOP
    v_status := fn_check_eligibility(r.student_id, r.scholarship_id);

    UPDATE application
    SET    status = v_status
    WHERE  application_id = r.application_id;

    IF v_status = 'ELIGIBLE' THEN
      v_eligible := v_eligible + 1;
    ELSE
      v_not_eligible := v_not_eligible + 1;
    END IF;
  END LOOP;

  COMMIT;
  DBMS_OUTPUT.PUT_LINE('Eligible     : ' || v_eligible);
  DBMS_OUTPUT.PUT_LINE('Not eligible : ' || v_not_eligible);
EXCEPTION
  WHEN OTHERS THEN
    ROLLBACK;
    DBMS_OUTPUT.PUT_LINE('Error: ' || SQLERRM);
END assign_eligibility;
/

-- 5.3 Procedure: approve or reject ONE application (used by the Approval desk)
CREATE OR REPLACE PROCEDURE decide_application (
  p_application_id NUMBER,
  p_decision       VARCHAR2          -- 'APPROVE' or 'REJECT'
)
IS
  v_student application.student_id%TYPE;
  v_sch     application.scholarship_id%TYPE;
BEGIN
  SELECT student_id, scholarship_id
  INTO   v_student, v_sch
  FROM   application
  WHERE  application_id = p_application_id;

  IF UPPER(p_decision) = 'APPROVE' THEN
    IF fn_check_eligibility(v_student, v_sch) = 'ELIGIBLE' THEN
      UPDATE application SET status = 'ELIGIBLE' WHERE application_id = p_application_id;
    ELSE
      RAISE_APPLICATION_ERROR(-20001, 'Conditions not met - cannot approve');
    END IF;
  ELSIF UPPER(p_decision) = 'REJECT' THEN
    UPDATE application SET status = 'NOT ELIGIBLE' WHERE application_id = p_application_id;
  ELSE
    RAISE_APPLICATION_ERROR(-20002, 'Decision must be APPROVE or REJECT');
  END IF;
  COMMIT;
EXCEPTION
  WHEN NO_DATA_FOUND THEN
    RAISE_APPLICATION_ERROR(-20003, 'Application not found');
END decide_application;
/

-- Example (after resetting statuses to PENDING):
-- BEGIN decide_application(1, 'APPROVE'); END;
-- /
-- BEGIN decide_application(7, 'REJECT');  END;
-- /

-- 5.4 Run the bulk procedure and check the result
SET SERVEROUTPUT ON;
BEGIN
  assign_eligibility;
END;
/

SELECT * FROM v_scholarship_applications ORDER BY scholarship_id, student_id;
SELECT * FROM v_scholarship_summary;

/* ---------------------------------------------------------------------
   6. ADD / EDIT / DELETE (CRUD) PROCEDURES AND TRIGGERS
   --------------------------------------------------------------------- */
CREATE SEQUENCE application_seq START WITH 15 INCREMENT BY 1;

-- 6.1 Triggers: if eligibility data changes, decided applications go back to PENDING
CREATE OR REPLACE TRIGGER trg_student_reset
AFTER UPDATE OF family_income, category ON student
FOR EACH ROW
WHEN (NEW.family_income <> OLD.family_income OR NEW.category <> OLD.category)
BEGIN
  UPDATE application
  SET    status = 'PENDING'
  WHERE  student_id = :NEW.student_id
  AND    status <> 'PENDING';
END;
/

CREATE OR REPLACE TRIGGER trg_academic_reset
AFTER INSERT OR UPDATE OF cgpa, attendance_pct, backlogs ON academic_record
FOR EACH ROW
BEGIN
  UPDATE application
  SET    status = 'PENDING'
  WHERE  student_id = :NEW.student_id
  AND    status <> 'PENDING';
END;
/

-- 6.2 Add an application (status starts as PENDING)
CREATE OR REPLACE PROCEDURE add_application (
  p_student     NUMBER,
  p_scholarship NUMBER,
  p_date        DATE DEFAULT SYSDATE
)
IS
BEGIN
  INSERT INTO application (application_id, student_id, scholarship_id, apply_date, status)
  VALUES (application_seq.NEXTVAL, p_student, p_scholarship, p_date, 'PENDING');
  COMMIT;
EXCEPTION
  WHEN DUP_VAL_ON_INDEX THEN
    RAISE_APPLICATION_ERROR(-20010, 'Student has already applied for this scholarship');
END add_application;
/

-- 6.3 Edit an application (changing student or scheme sends it back to PENDING)
CREATE OR REPLACE PROCEDURE update_application (
  p_application_id NUMBER,
  p_student        NUMBER,
  p_scholarship    NUMBER,
  p_date           DATE
)
IS
  v_old application%ROWTYPE;
BEGIN
  SELECT * INTO v_old FROM application WHERE application_id = p_application_id;

  IF v_old.student_id <> p_student OR v_old.scholarship_id <> p_scholarship THEN
    UPDATE application
    SET    student_id = p_student, scholarship_id = p_scholarship,
           apply_date = p_date, status = 'PENDING'
    WHERE  application_id = p_application_id;
  ELSE
    UPDATE application SET apply_date = p_date WHERE application_id = p_application_id;
  END IF;
  COMMIT;
EXCEPTION
  WHEN NO_DATA_FOUND THEN
    RAISE_APPLICATION_ERROR(-20003, 'Application not found');
  WHEN DUP_VAL_ON_INDEX THEN
    RAISE_APPLICATION_ERROR(-20010, 'Student has already applied for this scholarship');
END update_application;
/

-- 6.4 Delete an application
CREATE OR REPLACE PROCEDURE delete_application (p_application_id NUMBER)
IS
BEGIN
  DELETE FROM application WHERE application_id = p_application_id;
  IF SQL%ROWCOUNT = 0 THEN
    RAISE_APPLICATION_ERROR(-20003, 'Application not found');
  END IF;
  COMMIT;
END delete_application;
/

-- 6.5 Edit a student and the academic record of one semester (created if missing).
--     The triggers above reset decided applications when eligibility data changes.
CREATE OR REPLACE PROCEDURE update_student_details (
  p_student    NUMBER,
  p_name       VARCHAR2,
  p_email      VARCHAR2,
  p_phone      VARCHAR2,
  p_department VARCHAR2,
  p_category   VARCHAR2,
  p_income     NUMBER,
  p_semester   NUMBER,
  p_cgpa       NUMBER,
  p_attendance NUMBER,
  p_backlogs   NUMBER
)
IS
BEGIN
  UPDATE student
  SET    name = p_name, email = p_email, phone = p_phone, department = p_department,
         category = p_category, family_income = p_income
  WHERE  student_id = p_student;
  IF SQL%ROWCOUNT = 0 THEN
    RAISE_APPLICATION_ERROR(-20004, 'Student not found');
  END IF;

  UPDATE academic_record
  SET    cgpa = p_cgpa, attendance_pct = p_attendance, backlogs = p_backlogs
  WHERE  student_id = p_student AND semester = p_semester;
  IF SQL%ROWCOUNT = 0 THEN
    INSERT INTO academic_record
    VALUES ((SELECT NVL(MAX(record_id), 0) + 1 FROM academic_record),
            p_student, p_semester, p_cgpa, p_attendance, p_backlogs);
  END IF;
  COMMIT;
END update_student_details;
/

-- 6.6 Delete a student together with applications and academic records
CREATE OR REPLACE PROCEDURE delete_student (p_student NUMBER)
IS
BEGIN
  DELETE FROM application     WHERE student_id = p_student;
  DELETE FROM academic_record WHERE student_id = p_student;
  DELETE FROM student         WHERE student_id = p_student;
  IF SQL%ROWCOUNT = 0 THEN
    RAISE_APPLICATION_ERROR(-20004, 'Student not found');
  END IF;
  COMMIT;
END delete_student;
/

-- Examples
-- BEGIN add_application(10, 3); END;
-- /
-- BEGIN update_application(15, 10, 1, SYSDATE); END;
-- /
-- BEGIN delete_application(15); END;
-- /
-- BEGIN update_student_details(2, 'Priya Nayak', 'priya@gift.edu', '9000000002', 'CSE', 'OBC', 220000, 5, 7.6, 83, 0); END;
-- /

-- Test the function for a single pair
SELECT fn_check_eligibility(1, 1) AS rahul_merit FROM dual;

-- To re-run the procedure: reset statuses first
-- UPDATE application SET status = 'PENDING'; COMMIT;
