import bcrypt
from db import execute_query

def hash_password(password):
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

def verify_password(password, hashed):
    return bcrypt.checkpw(password.encode(), hashed.encode())

def login_student(email, password):
    rows = execute_query("SELECT * FROM student WHERE email=%s", (email,))
    if not rows:
        return None, "Email not found."
    student = rows[0]
    if not verify_password(password, student["hash"]):
        return None, "Incorrect password."
    return student, None

def login_employee(email, password):
    rows = execute_query("SELECT * FROM employee WHERE email=%s", (email,))
    if not rows:
        return None, "Email not found."
    emp = rows[0]
    if not verify_password(password, emp["hash"]):
        return None, "Incorrect password."
    return emp, None

def signup_student(data):
    existing = execute_query("SELECT student_id FROM student WHERE email=%s", (data["email"],))
    if existing:
        return None, "Email already registered."
    hashed = hash_password(data["password"])
    q = """INSERT INTO student (first_name, last_name, email, hash, address, phone, dob,
           university_id, major, student_status, year_of_study)
           VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)"""
    p = (data["first_name"], data["last_name"], data["email"], hashed,
         data.get("address"), data.get("phone"), data.get("dob"),
         data.get("university_id"), data.get("major"),
         data["student_status"], data.get("year_of_study"))
    try:
        sid = execute_query(q, p, fetch=False, commit=True)
        return sid, None
    except Exception as e:
        return None, str(e)