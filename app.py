"""Student Scholarship Eligibility System - Streamlit dashboard.

Run:  streamlit run app.py
"""
import sqlite3
from datetime import date

import altair as alt
import pandas as pd
import streamlit as st

import db

st.set_page_config(page_title="Scholarship Eligibility System", page_icon="🎓", layout="wide")


@st.cache_resource
def get_conn():
    return db.connect()


conn = get_conn()
q = lambda sql, params=(): db.run(conn, sql, params)

# ------------------------------------------------------------------ styling
COLORS = {"ELIGIBLE": "#22c55e", "NOT ELIGIBLE": "#f43f5e", "PENDING": "#f59e0b"}
STATUS_SCALE = alt.Scale(domain=list(COLORS), range=list(COLORS.values()))
CATEGORY_SCALE = alt.Scale(domain=["GEN", "OBC", "SC", "ST", "EWS"],
                           range=["#6366f1", "#06b6d4", "#f97316", "#ec4899", "#84cc16"])
MUTED = "#94a3b8"          # readable on both light and dark themes


def style(chart, height=300):
    return (chart.properties(height=height)
            .configure_view(stroke=None)
            .configure_axis(grid=False, domain=False, tickSize=0, labelColor=MUTED,
                            titleColor=MUTED, labelFontSize=12)
            .configure_legend(labelColor=MUTED, titleColor=MUTED, orient="bottom", title=None))


def met_icons(df):
    out = df.copy()
    out["Met"] = out["Met"].map({True: "✅", False: "❌"})
    return out


st.title("🎓 Student Scholarship Eligibility System")
st.caption("DBMS project · 3NF database · nested subqueries · views · PL/SQL approval workflow")

tabs = st.tabs(["Dashboard", "Approval desk", "Applications", "Manage data",
                "Eligibility checker", "SQL queries", "ER diagram & 3NF"])

# ---------------------------------------------------------------- Dashboard
with tabs[0]:
    counts = q("SELECT status, COUNT(*) AS total FROM application GROUP BY status")
    by_status = {s: int(counts.loc[counts.status == s, "total"].sum()) for s in COLORS}
    funds = int(q("""SELECT COALESCE(SUM(sc.amount), 0) AS n FROM application ap
                     JOIN scholarship sc ON sc.scholarship_id = ap.scholarship_id
                     WHERE ap.status = 'ELIGIBLE'""")["n"][0])

    cols = st.columns(6)
    cols[0].metric("Students", int(q("SELECT COUNT(*) AS n FROM student")["n"][0]), border=True)
    cols[1].metric("Schemes", int(q("SELECT COUNT(*) AS n FROM scholarship")["n"][0]), border=True)
    cols[2].metric("Applications", sum(by_status.values()), border=True)
    cols[3].metric("Pending", by_status["PENDING"], border=True)
    cols[4].metric("Approved", by_status["ELIGIBLE"], border=True)
    cols[5].metric("Funds approved", f"₹{funds:,}", border=True)

    left, right = st.columns([2, 3])
    with left:
        with st.container(border=True):
            st.markdown("**Application status**")
            donut_df = pd.DataFrame({"status": list(by_status), "total": list(by_status.values())})
            donut = alt.Chart(donut_df).mark_arc(innerRadius=62, cornerRadius=6, padAngle=0.04).encode(
                theta=alt.Theta("total:Q"),
                color=alt.Color("status:N", scale=STATUS_SCALE),
                tooltip=["status", "total"])
            st.altair_chart(style(donut, 300), width="stretch")
    with right:
        with st.container(border=True):
            st.markdown("**Applications per scholarship**")
            sm = q("SELECT scholarship, eligible, not_eligible, pending FROM v_scholarship_summary")
            long = sm.melt("scholarship", var_name="status", value_name="applications")
            long["status"] = long["status"].str.upper().str.replace("_", " ")
            bars = alt.Chart(long).mark_bar(cornerRadius=5, height=24).encode(
                y=alt.Y("scholarship:N", sort="-x", title=None, axis=alt.Axis(labelLimit=240)),
                x=alt.X("sum(applications):Q", title=None, axis=alt.Axis(tickMinStep=1)),
                color=alt.Color("status:N", scale=STATUS_SCALE),
                tooltip=["scholarship", "status", "applications"])
            st.altair_chart(style(bars, 300), width="stretch")

    left, right = st.columns([3, 2])
    with left:
        with st.container(border=True):
            st.markdown("**CGPA vs family income** · bubble size = attendance")
            sc = q("""SELECT s.name, s.department, s.category, s.family_income, a.cgpa, a.attendance_pct
                      FROM student s JOIN v_latest_academic a ON a.student_id = s.student_id""")
            bubble = alt.Chart(sc).mark_circle(opacity=0.85, stroke="white", strokeWidth=1).encode(
                x=alt.X("family_income:Q", title="Family income (₹)", axis=alt.Axis(format="~s")),
                y=alt.Y("cgpa:Q", title="CGPA", scale=alt.Scale(domain=[5, 10])),
                size=alt.Size("attendance_pct:Q", scale=alt.Scale(range=[120, 700]), legend=None),
                color=alt.Color("category:N", scale=CATEGORY_SCALE),
                tooltip=["name", "department", "category", "cgpa", "family_income", "attendance_pct"])
            st.altair_chart(style(bubble, 320), width="stretch")
    with right:
        with st.container(border=True):
            st.markdown("**Average CGPA by department**")
            dept = q("""SELECT s.department, ROUND(AVG(a.cgpa), 2) AS avg_cgpa
                        FROM student s JOIN v_latest_academic a ON a.student_id = s.student_id
                        GROUP BY s.department""")
            grad = alt.Gradient(gradient="linear", x1=1, x2=1, y1=1, y2=0,
                                stops=[alt.GradientStop(color="#6366f1", offset=0),
                                       alt.GradientStop(color="#22d3ee", offset=1)])
            base = alt.Chart(dept).encode(
                x=alt.X("department:N", sort="-y", title=None, axis=alt.Axis(labelAngle=0)),
                y=alt.Y("avg_cgpa:Q", title=None, scale=alt.Scale(domain=[0, 10]),
                        axis=alt.Axis(labels=False)))
            bars = base.mark_bar(cornerRadiusTopLeft=8, cornerRadiusTopRight=8, size=34, color=grad)
            labels = base.mark_text(dy=-8, color=MUTED, fontWeight="bold").encode(text="avg_cgpa:Q")
            st.altair_chart(style(bars + labels, 320), width="stretch")

# ------------------------------------------------------------ Approval desk
with tabs[1]:
    st.subheader("Approval desk · review applications one by one")
    flash = st.session_state.pop("flash", None)
    if flash:
        (st.success if flash[0] else st.error)(flash[1])

    pend = db.pending(conn)
    total_apps = int(q("SELECT COUNT(*) AS n FROM application")["n"][0])
    decided = total_apps - len(pend)
    st.progress(decided / total_apps if total_apps else 0,
                text=f"{decided} of {total_apps} decided · {len(pend)} pending")

    if pend.empty:
        st.success("🎉 Every application has been decided.")
    else:
        i = st.session_state.get("cursor", 0) % len(pend)
        r = pend.iloc[i]
        cond, ok = db.conditions(conn, r.student_id, r.scholarship_id)

        with st.container(border=True):
            h1, h2 = st.columns([3, 2])
            h1.markdown(f"### {r.student}")
            h1.caption(f"{r.department} · {r.category} · applied on {r.apply_date} · "
                       f"application #{int(r.application_id)} ({i + 1} of {len(pend)} pending)")
            h2.markdown(f"**{r.scholarship}**")
            h2.caption(f"Award: ₹{int(r.amount):,}")

            m = st.columns(4)
            m[0].metric("CGPA", f"{r.cgpa:g}")
            m[1].metric("Family income", f"₹{int(r.family_income):,}")
            m[2].metric("Attendance", f"{r.attendance_pct:g}%")
            m[3].metric("Backlogs", int(r.backlogs))

            st.dataframe(met_icons(cond), hide_index=True)
            if ok:
                st.success("All eligibility conditions are met. This application can be approved.")
            else:
                st.warning("One or more conditions are not met. It cannot be approved; reject or skip it.")

            b1, b2, b3, _ = st.columns([1, 1, 1, 3])
            key = int(r.application_id)
            if b1.button("✅ Approve", type="primary", disabled=not ok, key=f"approve_{key}"):
                st.session_state["flash"] = (True, f"Approved: {r.student} → {r.scholarship}")
                db.decide(conn, key, "APPROVE")
                st.rerun()
            if b2.button("❌ Reject", key=f"reject_{key}"):
                st.session_state["flash"] = (False, f"Rejected: {r.student} → {r.scholarship}")
                db.decide(conn, key, "REJECT")
                st.rerun()
            if b3.button("⏭ Skip", key=f"skip_{key}"):
                st.session_state["cursor"] = i + 1
                st.rerun()

    with st.expander("Pending queue"):
        st.dataframe(pend[["application_id", "student", "scholarship", "cgpa", "family_income",
                           "apply_date"]], hide_index=True)

    with st.expander("Decision history and undo"):
        done = q("""SELECT application_id, student, scholarship, status
                    FROM (SELECT ap.application_id, s.name AS student, sc.name AS scholarship, ap.status
                          FROM application ap
                          JOIN student s ON s.student_id = ap.student_id
                          JOIN scholarship sc ON sc.scholarship_id = ap.scholarship_id)
                    WHERE status <> 'PENDING' ORDER BY application_id""")
        st.dataframe(done, hide_index=True)
        if not done.empty:
            label = lambda x: f"#{x.application_id} · {x.student} → {x.scholarship}"
            pick = st.selectbox("Undo a decision", done.index, format_func=lambda k: label(done.loc[k]))
            if st.button("↺ Move back to pending"):
                db.set_pending(conn, int(done.loc[pick, "application_id"]))
                st.rerun()

    with st.expander("Bulk actions"):
        c1, c2 = st.columns(2)
        if c1.button("⚡ Auto-decide all pending (rule based, like assign_eligibility)"):
            db.assign_eligibility(conn)
            st.rerun()
        if c2.button("↺ Reset every application to PENDING"):
            db.reset_status(conn)
            st.session_state["cursor"] = 0
            st.rerun()

# ------------------------------------------------------------- Applications
with tabs[2]:
    st.subheader("Scholarship-wise applications (view: v_scholarship_applications)")
    names = ["All scholarships"] + q("SELECT name FROM scholarship ORDER BY scholarship_id")["name"].tolist()
    c1, c2 = st.columns(2)
    pick = c1.selectbox("Scholarship", names)
    state = c2.selectbox("Status", ["All", "PENDING", "ELIGIBLE", "NOT ELIGIBLE"])
    df = q("SELECT * FROM v_scholarship_applications")
    if pick != names[0]:
        df = df[df["scholarship"] == pick]
    if state != "All":
        df = df[df["status"] == state]
    st.dataframe(df.drop(columns="scholarship_id"), hide_index=True)

    st.caption("To add, edit or delete an application, use the **Manage data** tab.")

# ------------------------------------------------------------- Manage data
with tabs[3]:
    st.subheader("Manage data · add, edit and delete")
    note = st.session_state.pop("manage_msg", None)
    if note:
        {"ok": st.success, "warn": st.warning, "err": st.error}[note[0]](note[1])

    def flash(kind, text):
        st.session_state["manage_msg"] = (kind, text)
        st.rerun()

    CATEGORIES = ["GEN", "OBC", "SC", "ST", "EWS"]
    blank = lambda v: "" if v is None or (isinstance(v, float) and pd.isna(v)) else str(v)
    students_df = q("SELECT student_id, name FROM student ORDER BY name")
    schemes_df = q("SELECT scholarship_id, name FROM scholarship ORDER BY scholarship_id")
    stu_name = {int(i): n for i, n in zip(students_df.student_id, students_df.name)}
    sch_name = {int(i): n for i, n in zip(schemes_df.scholarship_id, schemes_df.name)}

    m_apps, m_students = st.tabs(["Applications", "Students"])

    # ---------------- applications: add / edit / delete
    with m_apps:
        st.markdown("#### Add an application")
        c1, c2, c3 = st.columns(3)
        a_stu = c1.selectbox("Student", list(stu_name), format_func=stu_name.get, key="add_stu")
        a_sch = c2.selectbox("Scholarship", list(sch_name), format_func=sch_name.get, key="add_sch")
        a_date = c3.date_input("Application date", value=date.today(), key="add_date")
        if st.button("➕ Add application", type="primary"):
            if db.apply_for(conn, a_stu, a_sch, a_date.isoformat()):
                flash("ok", f"Added: {stu_name[a_stu]} → {sch_name[a_sch]} (PENDING). Review it in the Approval desk.")
            else:
                flash("warn", "This student has already applied for this scholarship.")

        st.divider()
        st.markdown("#### Edit or delete an application")
        apps = q("SELECT application_id, student_id, scholarship_id, apply_date, status "
                 "FROM application ORDER BY application_id")
        if apps.empty:
            st.info("There are no applications yet.")
        else:
            rows = {int(r.application_id): r for r in apps.itertuples()}
            pick = st.selectbox(
                "Choose an application", list(rows), key="ed_pick",
                format_func=lambda i: f"#{i} · {stu_name.get(rows[i].student_id)} → "
                                      f"{sch_name.get(rows[i].scholarship_id)} · {rows[i].status}")
            r = rows[pick]
            with st.form(f"edit_app_{pick}"):
                f1, f2, f3 = st.columns(3)
                n_stu = f1.selectbox("Student", list(stu_name), format_func=stu_name.get,
                                     index=list(stu_name).index(int(r.student_id)))
                n_sch = f2.selectbox("Scholarship", list(sch_name), format_func=sch_name.get,
                                     index=list(sch_name).index(int(r.scholarship_id)))
                n_date = f3.date_input("Application date", value=date.fromisoformat(str(r.apply_date)[:10]))
                saved = st.form_submit_button("💾 Save changes", type="primary")
            st.caption("Changing the student or the scholarship sends the application back to PENDING for a new review.")
            if saved:
                ok, msg = db.update_application(conn, pick, n_stu, n_sch, n_date.isoformat())
                flash("ok" if ok else "warn", msg)

            d1, d2 = st.columns([1, 4])
            sure = d2.checkbox("Yes, delete this application", key=f"del_ok_{pick}")
            if d1.button("🗑 Delete", disabled=not sure, key=f"del_{pick}"):
                db.delete_application(conn, pick)
                flash("ok", f"Deleted application #{pick}.")

    # ---------------- students: add / edit / delete
    with m_students:
        st.markdown("#### Add a student")
        with st.form("add_student", clear_on_submit=True):
            c = st.columns(3)
            nm = c[0].text_input("Name")
            em = c[1].text_input("Email")
            ph = c[2].text_input("Phone")
            c = st.columns(3)
            dp = c[0].text_input("Department", placeholder="CSE")
            ct = c[1].selectbox("Category", CATEGORIES)
            inc = c[2].number_input("Family income (₹)", min_value=0, value=300000, step=10000)
            c = st.columns(4)
            sem = c[0].number_input("Semester", min_value=1, max_value=10, value=5)
            cg = c[1].number_input("CGPA", min_value=0.0, max_value=10.0, value=7.0, step=0.1, format="%.2f")
            att = c[2].number_input("Attendance %", min_value=0.0, max_value=100.0, value=80.0, step=1.0)
            bk = c[3].number_input("Backlogs", min_value=0, max_value=20, value=0)
            added = st.form_submit_button("➕ Add student", type="primary")
        if added:
            if not nm.strip():
                st.error("Name is required.")
            else:
                try:
                    db.add_student(conn, nm.strip(), em.strip(), ph.strip(), dp.strip(), ct, inc, sem, cg, att, bk)
                    flash("ok", f"Student {nm.strip()} added.")
                except sqlite3.IntegrityError:
                    st.error("A student with this email already exists.")

        st.divider()
        st.markdown("#### Edit or delete a student")
        if not stu_name:
            st.info("There are no students yet.")
        else:
            sid = st.selectbox("Choose a student", list(stu_name), format_func=stu_name.get, key="es_pick")
            cur = q("SELECT * FROM student WHERE student_id = ?", (sid,)).iloc[0]
            ac = q("SELECT * FROM v_latest_academic WHERE student_id = ?", (sid,))
            ac = ac.iloc[0] if not ac.empty else None
            with st.form(f"edit_student_{sid}"):
                c = st.columns(3)
                e_nm = c[0].text_input("Name", value=blank(cur["name"]))
                e_em = c[1].text_input("Email", value=blank(cur["email"]))
                e_ph = c[2].text_input("Phone", value=blank(cur["phone"]))
                c = st.columns(3)
                e_dp = c[0].text_input("Department", value=blank(cur["department"]))
                e_ct = c[1].selectbox("Category", CATEGORIES, index=CATEGORIES.index(cur["category"]))
                e_inc = c[2].number_input("Family income (₹)", min_value=0, value=int(cur["family_income"]), step=10000)
                st.caption("Academic record (saved for the semester you enter; a new semester becomes the latest record)")
                c = st.columns(4)
                e_sem = c[0].number_input("Semester", min_value=1, max_value=10, value=int(ac.semester) if ac is not None else 1)
                e_cg = c[1].number_input("CGPA", min_value=0.0, max_value=10.0, step=0.1, format="%.2f",
                                         value=float(ac.cgpa) if ac is not None else 0.0)
                e_att = c[2].number_input("Attendance %", min_value=0.0, max_value=100.0, step=1.0,
                                          value=float(ac.attendance_pct) if ac is not None else 0.0)
                e_bk = c[3].number_input("Backlogs", min_value=0, max_value=20,
                                         value=int(ac.backlogs) if ac is not None else 0)
                saved = st.form_submit_button("💾 Save student", type="primary")
            if saved:
                if not e_nm.strip():
                    st.error("Name is required.")
                else:
                    try:
                        n = db.update_student(conn, sid, e_nm.strip(), e_em.strip(), e_ph.strip(), e_dp.strip(),
                                              e_ct, e_inc, e_sem, e_cg, e_att, e_bk)
                        if n:
                            flash("warn", f"Saved. Eligibility data changed, so {n} decided application(s) "
                                          f"went back to PENDING for a new review.")
                        flash("ok", "Student details saved.")
                    except sqlite3.IntegrityError:
                        st.error("Another student already uses this email.")

            n_apps = int(q("SELECT COUNT(*) AS n FROM application WHERE student_id = ?", (sid,))["n"][0])
            d1, d2 = st.columns([1, 4])
            sure = d2.checkbox(f"Yes, delete {stu_name[sid]} together with {n_apps} application(s) "
                               f"and all academic records", key=f"sdel_ok_{sid}")
            if d1.button("🗑 Delete", disabled=not sure, key=f"sdel_{sid}"):
                db.delete_student(conn, sid)
                flash("ok", f"Deleted {stu_name[sid]}.")

# ------------------------------------------------------- Eligibility checker
with tabs[4]:
    st.subheader("Check one student against one scholarship")
    students = q("SELECT student_id, name FROM student ORDER BY name")
    schemes = q("SELECT scholarship_id, name FROM scholarship ORDER BY scholarship_id")
    c1, c2 = st.columns(2)
    stu = c1.selectbox("Student", students["name"], key="ck_stu")
    sch = c2.selectbox("Scholarship", schemes["name"], key="ck_sch")
    sid = int(students.loc[students.name == stu, "student_id"].iloc[0])
    cid = int(schemes.loc[schemes.name == sch, "scholarship_id"].iloc[0])
    cond, ok = db.conditions(conn, sid, cid)
    st.dataframe(met_icons(cond), hide_index=True)
    (st.success if ok else st.error)(f"{stu} is {'ELIGIBLE' if ok else 'NOT ELIGIBLE'} for {sch}")

# -------------------------------------------------------------- SQL queries
with tabs[5]:
    st.subheader("Nested subqueries and aggregate functions")
    title = st.selectbox("Query", list(db.QUERIES))
    st.code(db.QUERIES[title].strip(), language="sql")
    st.dataframe(q(db.QUERIES[title]), hide_index=True)

# --------------------------------------------------------- ER diagram & 3NF
with tabs[6]:
    st.subheader("ER diagram")
    st.graphviz_chart("""
    digraph ER {
      rankdir=LR; node [fontname="Helvetica"]; edge [fontname="Helvetica", fontsize=10];
      node [shape=box, style="rounded,filled", fillcolor="#e8f0fe", fontcolor="#111111"];
      STUDENT  [label="STUDENT\\n(PK student_id)\\nname, email, phone,\\ndepartment, category,\\nfamily_income"];
      ACAD     [label="ACADEMIC_RECORD\\n(PK record_id)\\n(FK student_id)\\nsemester, cgpa,\\nattendance_pct, backlogs"];
      SCH      [label="SCHOLARSHIP\\n(PK scholarship_id)\\nname, provider,\\namount, last_date"];
      CRIT     [label="ELIGIBILITY_CRITERIA\\n(PK criteria_id)\\n(FK scholarship_id)\\nmin_cgpa, max_income,\\nmin_attendance,\\nmax_backlogs,\\nallowed_category"];
      APP      [label="APPLICATION\\n(PK application_id)\\n(FK student_id)\\n(FK scholarship_id)\\napply_date, status", fillcolor="#fff3cd"];
      node [shape=diamond, style=filled, fillcolor="#ffffff"];
      r1 [label="has"]; r2 [label="defines"]; r3 [label="applies"]; r4 [label="receives"];
      STUDENT -> r1 [label="1", arrowhead=none]; r1 -> ACAD [label="M", arrowhead=none];
      SCH -> r2 [label="1", arrowhead=none];     r2 -> CRIT [label="1", arrowhead=none];
      STUDENT -> r3 [label="1", arrowhead=none]; r3 -> APP [label="M", arrowhead=none];
      SCH -> r4 [label="1", arrowhead=none];     r4 -> APP [label="M", arrowhead=none];
    }""")
    st.caption("STUDENT and SCHOLARSHIP have a many-to-many relationship, resolved by APPLICATION.")

    st.subheader("Normalization up to 3NF")
    st.markdown("""
| Normal form | Problem removed | Result |
|---|---|---|
| **1NF** | Repeating groups (many semesters / applications per student) and non-atomic values | One value per cell, one row per semester and per application |
| **2NF** | Partial dependencies on part of a composite key | `name, department, category, income` → STUDENT; `cgpa, attendance, backlogs` → ACADEMIC_RECORD; `scholarship name, provider, amount` → SCHOLARSHIP |
| **3NF** | Transitive dependencies | Scholarship rules (`min_cgpa, max_income ...`) → ELIGIBILITY_CRITERIA; `status, apply_date` depend only on the (student, scholarship) pair → APPLICATION |

Every non-key attribute depends on **the key, the whole key and nothing but the key**.
""")
