# Student Course Registration & Result Management System

A full-stack database management project built with **Oracle Database** and **Streamlit (Python)**. It demonstrates a strict **Third Normal Form (3NF)** relational schema, **PL/SQL** business logic, **B-Tree indexing**, and an interactive web interface for managing students, courses, enrollments, and results.

---

## Features

- **Dashboard:** Displays total students, courses, and registrations along with course-wise student counts and a bar chart.
- **Student Management:** View all students with dynamically computed average marks (`GetAverageMarks`), add new students, and safely delete students (removing dependent registrations first to satisfy foreign key constraints).
- **Courses & Roster:** Browse all courses, view enrolled students for any selected course, and drop a student from a course.
- **Course Registration:** Enroll students using the Oracle PL/SQL stored procedure `RegisterStudent`, with duplicate-registration checks and `DBMS_OUTPUT` status feedback.
- **Results & Marks Management:** Query the `StudentResults` view (joining `Registration` with `GradeScale` to compute grades dynamically), filter by USN, and update marks with instant grade recalculation.

---

## Tech Stack

- **Database:** Oracle Database (`FREEPDB1`, Docker `oracle-free` container)
- **Database Programming:** SQL, PL/SQL (Views, Procedures, Functions, B-Tree Indexes)
- **Frontend & App Layer:** Python, Streamlit, `oracledb` (thin mode), Pandas

---

## Database Schema (3NF)

The schema consists of four normalized tables and one view:

| Object | Type | Key Columns & Details |
| :--- | :--- | :--- |
| `Student` | Table | `USN` (PK), `STUDENTNAME`, `DEPARTMENT`, `SEMESTER` (1–8) |
| `Course` | Table | `COURSECODE` (PK), `COURSENAME`, `CREDITS` (> 0) |
| `GradeScale` | Table | `GRADE` (PK), `MINMARKS`, `MAXMARKS` (`MINMARKS <= MAXMARKS`) |
| `Registration` | Table | `REGISTRATIONID` (PK, Identity), `USN` (FK), `COURSECODE` (FK), `MARKS` (0–100), `UNIQUE (USN, COURSECODE)` |
| `StudentResults` | View | Joins `Student`, `Registration`, `Course`, and `GradeScale` to derive `GRADE` dynamically |

### Normalization Note (3NF)
Storing `GRADE` directly inside `Registration` creates a transitive dependency (`REGISTRATIONID → MARKS → GRADE`). Moving grade cutoffs into the `GradeScale` lookup table and deriving `GRADE` through the `StudentResults` view eliminates update anomalies and brings the schema into strict **3NF**.

---

## PL/SQL Objects & Indexing

- **`RegisterStudent(p_usn, p_course_code, p_marks)` (Procedure):** Checks for an existing `(USN, COURSECODE)` registration before inserting, handles exceptions with `ROLLBACK`, and outputs status via `DBMS_OUTPUT`.
- **`GetAverageMarks(p_usn)` (Function):** Returns a student's average marks rounded to 2 decimal places (`NVL` converts missing marks to `0`).
- **`IDX_REG_COURSE` (B-Tree Index):** Created on `Registration(COURSECODE)` to accelerate filtering (`WHERE`), foreign-key joins, and course-wise aggregations (`GROUP BY`).

---

## Setup & Run Instructions

### 1. Database Setup
1. Ensure your Oracle Database container (`oracle-free`) is running on `localhost:1521/FREEPDB1`.
2. Connect as `STUDENT_ADMIN` using SQL Developer or SQL*Plus.
3. Run the SQL scripts to create:
   - Tables: `Student`, `Course`, `GradeScale`, `Registration`
   - Sample `INSERT` records
   - View: `StudentResults`
   - PL/SQL objects: `RegisterStudent` and `GetAverageMarks`
   - Index: `IDX_REG_COURSE`

### 2. Install Python Dependencies
```bash
pip install streamlit oracledb pandas
