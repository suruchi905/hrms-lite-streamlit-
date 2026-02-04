import streamlit as st
import sqlite3
import pandas as pd
import re
from datetime import date

# ------------------ PAGE CONFIG ------------------
st.set_page_config(page_title="HRMS Lite", layout="wide")

# ------------------ DATABASE ------------------
conn = sqlite3.connect("hrms.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS employees (
    employee_id TEXT PRIMARY KEY,
    full_name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    department TEXT NOT NULL
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS attendance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id TEXT NOT NULL,
    date TEXT NOT NULL,
    status TEXT NOT NULL
)
""")

conn.commit()

# ------------------ SIDEBAR ------------------
st.sidebar.title("HRMS Lite")
menu = st.sidebar.radio(
    "Navigation",
    ["Add Employee", "View Employees", "Mark Attendance", "View Attendance"]
)

# ------------------ ADD EMPLOYEE ------------------
if menu == "Add Employee":
    st.title("Add New Employee")

    with st.form("add_employee_form"):
        emp_id = st.text_input("Employee ID")
        name = st.text_input("Full Name")
        email = st.text_input("Email Address")
        dept = st.text_input("Department")
        submit = st.form_submit_button("Add Employee")

        if submit:
            if not emp_id or not name or not email or not dept:
                st.error("All fields are required")
            elif not re.match(r"[^@]+@[^@]+\.[^@]+", email):
                st.error("Invalid email format")
            else:
                try:
                    cursor.execute(
                        "INSERT INTO employees VALUES (?, ?, ?, ?)",
                        (emp_id, name, email, dept)
                    )
                    conn.commit()
                    st.success("Employee added successfully")
                except:
                    st.error("Employee ID or Email already exists")

# ------------------ VIEW EMPLOYEES ------------------
elif menu == "View Employees":
    st.title("Employees List")

    df = pd.read_sql("SELECT * FROM employees", conn)

    if df.empty:
        st.info("No employees found")
    else:
        st.dataframe(df, use_container_width=True)

        st.subheader("Delete Employee")
        emp_to_delete = st.selectbox(
            "Select Employee ID",
            df["employee_id"]
        )

        if st.button("Delete Employee"):
            cursor.execute(
                "DELETE FROM employees WHERE employee_id = ?",
                (emp_to_delete,)
            )
            cursor.execute(
                "DELETE FROM attendance WHERE employee_id = ?",
                (emp_to_delete,)
            )
            conn.commit()
            st.success("Employee deleted successfully")

# ------------------ MARK ATTENDANCE ------------------
elif menu == "Mark Attendance":
    st.title("Mark Attendance")

    emp_df = pd.read_sql("SELECT employee_id FROM employees", conn)

    if emp_df.empty:
        st.warning("Please add employees first")
    else:
        emp_id = st.selectbox("Employee ID", emp_df["employee_id"])
        att_date = st.date_input("Date", date.today())
        status = st.radio("Status", ["Present", "Absent"])

        if st.button("Mark Attendance"):
            cursor.execute(
                "INSERT INTO attendance (employee_id, date, status) VALUES (?, ?, ?)",
                (emp_id, str(att_date), status)
            )
            conn.commit()
            st.success("Attendance marked successfully")

# ------------------ VIEW ATTENDANCE ------------------
elif menu == "View Attendance":
    st.title("Attendance Records")

    df = pd.read_sql("""
        SELECT a.employee_id,
               e.full_name,
               a.date,
               a.status
        FROM attendance a
        JOIN employees e
        ON a.employee_id = e.employee_id
        ORDER BY a.date DESC
    """, conn)

    if df.empty:
        st.info("No attendance records found")
    else:
        st.dataframe(df, use_container_width=True)
