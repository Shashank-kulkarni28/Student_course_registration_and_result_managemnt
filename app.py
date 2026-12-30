import os
import oracledb
import pandas as pd
import streamlit as st

# --- Database Configuration ---
DB_USER = "STUDENT_ADMIN"
DB_PASSWORD = os.getenv("STUDENT_ADMIN_PASSWORD", "ORACLE_SYSTEM_PASSWORD")
DB_DSN = "localhost:1521/FREEPDB1"


def get_connection():
    return oracledb.connect(user=DB_USER, password=DB_PASSWORD, dsn=DB_DSN)


def run_query(sql, params=None):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(sql, params or {})
            cols = [col[0] for col in cur.description]
            rows = cur.fetchall()
            return pd.DataFrame(rows, columns=cols)


# --- Page Setup ---
st.set_page_config(page_title="Student Registration & Results", layout="wide")
st.title("Student Course Registration & Result Management System")

menu = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Students",
        "Courses & Roster",
        "Register Student",
        "Results",
    ],
)

try:
    # 1. DASHBOARD
    if menu == "Dashboard":
        st.subheader("Overview")
        counts_df = run_query("""
            SELECT c.COURSECODE,
                   c.COURSENAME,
                   COUNT(r.USN) AS TOTAL_STUDENTS
            FROM Course c
            LEFT JOIN Registration r ON c.COURSECODE = r.COURSECODE
            GROUP BY c.COURSECODE, c.COURSENAME
            ORDER BY c.COURSECODE
        """)

        total_students = int(run_query("SELECT COUNT(*) AS CNT FROM Student").iloc[0]["CNT"])
        total_courses = len(counts_df)
        total_regs = int(run_query("SELECT COUNT(*) AS CNT FROM Registration").iloc[0]["CNT"])

        c1, c2, c3 = st.columns(3)
        c1.metric("Total Students", total_students)
        c2.metric("Total Courses", total_courses)
        c3.metric("Total Registrations", total_regs)

        st.subheader("Course-Wise Student Counts")
        st.dataframe(counts_df, use_container_width=True, hide_index=True)
        if not counts_df.empty:
            st.bar_chart(counts_df.set_index("COURSECODE")["TOTAL_STUDENTS"])

    # 2. STUDENTS (Add + Delete Student)
    elif menu == "Students":
        st.subheader("All Students & Average Marks")
        students_df = run_query("""
            SELECT USN, STUDENTNAME, DEPARTMENT, SEMESTER, GetAverageMarks(USN) AS AVG_MARKS
            FROM Student
            ORDER BY USN
        """)
        st.dataframe(students_df, use_container_width=True, hide_index=True)

        st.subheader("Add New Student")
        with st.form("add_student_form"):
            col1, col2 = st.columns(2)
            usn = col1.text_input("USN (e.g., 1BG23CS011)").strip().upper()
            name = col2.text_input("Student Name").strip()
            dept = col1.selectbox("Department", ["CSE", "ISE", "ECE", "ME", "CV", "EEE"])
            sem = col2.number_input("Semester", min_value=1, max_value=8, value=1)
            submitted = st.form_submit_button("Add Student")

            if submitted:
                if not usn or not name:
                    st.warning("Please enter both USN and Student Name.")
                else:
                    try:
                        with get_connection() as conn:
                            with conn.cursor() as cur:
                                cur.execute(
                                    """
                                    INSERT INTO Student (USN, STUDENTNAME, DEPARTMENT, SEMESTER)
                                    VALUES (:usn, :name, :dept, :sem)
                                    """,
                                    {"usn": usn, "name": name, "dept": dept, "sem": int(sem)},
                                )
                            conn.commit()
                        st.success(f"Added student {usn} ({name}).")
                        st.rerun()
                    except oracledb.DatabaseError as e:
                        st.error(f"Database error: {e}")

        st.divider()
        st.subheader("Delete Student")
        if students_df.empty:
            st.info("No students available to delete.")
        else:
            del_options = {
                f"{r.USN} - {r.STUDENTNAME}": r.USN for r in students_df.itertuples()
            }
            sel_del = st.selectbox("Select Student to Delete", list(del_options.keys()))
            confirm_del = st.checkbox(
                "Also delete all course registrations for this student (required by foreign key)"
            )
            if st.button("Delete Student", type="primary"):
                if not confirm_del:
                    st.warning("Check the confirmation box before deleting.")
                else:
                    target_usn = del_options[sel_del]
                    try:
                        with get_connection() as conn:
                            with conn.cursor() as cur:
                                cur.execute(
                                    "DELETE FROM Registration WHERE USN = :usn",
                                    {"usn": target_usn},
                                )
                                cur.execute(
                                    "DELETE FROM Student WHERE USN = :usn",
                                    {"usn": target_usn},
                                )
                            conn.commit()
                        st.success(f"Deleted student {target_usn} and their registrations.")
                        st.rerun()
                    except oracledb.DatabaseError as e:
                        st.error(f"Database error: {e}")

    # 3. COURSES & ROSTER (View + Drop Course)
    elif menu == "Courses & Roster":
        st.subheader("Course Roster")
        courses_df = run_query("SELECT COURSECODE, COURSENAME, CREDITS FROM Course ORDER BY COURSECODE")
        course_options = {
            f"{row.COURSECODE} - {row.COURSENAME}": row.COURSECODE
            for row in courses_df.itertuples()
        }
        selected_label = st.selectbox("Select a Course", list(course_options.keys()))
        selected_code = course_options[selected_label]

        roster_df = run_query(
            """
            SELECT s.USN, s.STUDENTNAME, s.DEPARTMENT, s.SEMESTER, r.MARKS
            FROM Student s
            JOIN Registration r ON s.USN = r.USN
            WHERE r.COURSECODE = :code
            ORDER BY s.USN
            """,
            {"code": selected_code},
        )
        st.write(f"**Students registered for `{selected_code}`:** {len(roster_df)}")
        st.dataframe(roster_df, use_container_width=True, hide_index=True)

        if not roster_df.empty:
            st.subheader(f"Drop a Student from `{selected_code}`")
            drop_options = {
                f"{r.USN} - {r.STUDENTNAME}": r.USN for r in roster_df.itertuples()
            }
            sel_drop = st.selectbox("Select Student to Drop", list(drop_options.keys()))
            if st.button("Drop Course", type="primary"):
                drop_usn = drop_options[sel_drop]
                try:
                    with get_connection() as conn:
                        with conn.cursor() as cur:
                            cur.execute(
                                """
                                DELETE FROM Registration
                                WHERE USN = :usn AND COURSECODE = :code
                                """,
                                {"usn": drop_usn, "code": selected_code},
                            )
                        conn.commit()
                    st.success(f"Dropped {drop_usn} from {selected_code}.")
                    st.rerun()
                except oracledb.DatabaseError as e:
                    st.error(f"Database error: {e}")

        st.divider()
        st.subheader("All Courses")
        st.dataframe(courses_df, use_container_width=True, hide_index=True)

    # 4. REGISTER STUDENT (Calls PL/SQL Procedure)
    elif menu == "Register Student":
        st.subheader("Register Student for a Course")
        st.caption("Calls the Oracle PL/SQL procedure `RegisterStudent(p_usn, p_course_code, p_marks)`.")

        students_list = run_query("SELECT USN, STUDENTNAME FROM Student ORDER BY USN")
        courses_list = run_query("SELECT COURSECODE, COURSENAME FROM Course ORDER BY COURSECODE")

        with st.form("register_form"):
            s_options = {f"{r.USN} - {r.STUDENTNAME}": r.USN for r in students_list.itertuples()}
            c_options = {f"{r.COURSECODE} - {r.COURSENAME}": r.COURSECODE for r in courses_list.itertuples()}

            sel_student = st.selectbox("Student", list(s_options.keys()))
            sel_course = st.selectbox("Course", list(c_options.keys()))
            enter_marks = st.checkbox("Enter marks now", value=False)
            marks_val = st.number_input("Marks (0–100)", min_value=0.0, max_value=100.0, value=75.0, step=1.0)
            submitted = st.form_submit_button("Register")

            if submitted:
                usn_val = s_options[sel_student]
                code_val = c_options[sel_course]
                p_marks = float(marks_val) if enter_marks else None

                try:
                    with get_connection() as conn:
                        with conn.cursor() as cur:
                            cur.callproc("DBMS_OUTPUT.ENABLE")
                            cur.callproc("RegisterStudent", [usn_val, code_val, p_marks])

                            line = cur.var(str)
                            status = cur.var(int)
                            messages = []
                            while True:
                                cur.callproc("DBMS_OUTPUT.GET_LINE", [line, status])
                                if status.getvalue() != 0:
                                    break
                                if line.getvalue():
                                    messages.append(line.getvalue())

                    msg = " ".join(messages) or "Registration completed."
                    if "already registered" in msg.lower():
                        st.warning(msg)
                    elif msg.lower().startswith("error"):
                        st.error(msg)
                    else:
                        st.success(msg)
                except oracledb.DatabaseError as e:
                    st.error(f"Database error: {e}")

    # 5. RESULTS (View + Update Marks)
    elif menu == "Results":
        st.subheader("Student Results (3NF View with Computed Grades)")
        full_results_df = run_query("SELECT * FROM StudentResults ORDER BY USN, COURSECODE")

        filter_usn = st.selectbox(
            "Filter by Student USN",
            ["All"] + sorted(full_results_df["USN"].unique().tolist()),
        )
        display_df = (
            full_results_df
            if filter_usn == "All"
            else full_results_df[full_results_df["USN"] == filter_usn]
        )
        st.dataframe(display_df, use_container_width=True, hide_index=True)

        st.divider()
        st.subheader("Update Marks")
        if display_df.empty:
            st.info("No registration records available to update.")
        else:
            with st.form("update_marks_form"):
                reg_options = {
                    f"{r.USN} ({r.STUDENTNAME}) — {r.COURSECODE} (Current: {r.MARKS})": (r.USN, r.COURSECODE, r.MARKS)
                    for r in display_df.itertuples()
                }
                sel_reg = st.selectbox("Select Student & Course", list(reg_options.keys()))
                upd_usn, upd_code, current_marks = reg_options[sel_reg]
                default_val = float(current_marks) if pd.notna(current_marks) else 0.0
                new_marks = st.number_input(
                    "New Marks (0–100)", min_value=0.0, max_value=100.0, value=default_val, step=1.0
                )
                upd_submitted = st.form_submit_button("Update Marks")

                if upd_submitted:
                    try:
                        with get_connection() as conn:
                            with conn.cursor() as cur:
                                cur.execute(
                                    """
                                    UPDATE Registration
                                    SET MARKS = :marks
                                    WHERE USN = :usn AND COURSECODE = :code
                                    """,
                                    {"marks": float(new_marks), "usn": upd_usn, "code": upd_code},
                                )
                            conn.commit()
                        st.success(f"Updated marks for {upd_usn} in {upd_code} to {new_marks}.")
                        st.rerun()
                    except oracledb.DatabaseError as e:
                        st.error(f"Database error: {e}")

except oracledb.DatabaseError as e:
    st.error(f"Could not connect to Oracle DB ({DB_DSN}): {e}")
    st.info("Make sure the `oracle-free` Docker container is running and your password in `app.py` is correct.")