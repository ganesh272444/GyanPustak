import streamlit as st
from styles import RETRO_CSS
from auth import login_student, login_employee, signup_student
from db import execute_query
import student_dashboard as sd
import employee_dashboard as ed
from datetime import date

st.set_page_config(page_title="GyanPustak 📚", page_icon="📚", layout="wide")
st.markdown(RETRO_CSS, unsafe_allow_html=True)

# ─── SESSION INIT ────────────────────────────────────────
for key in ["user", "user_type", "logged_in"]:
    if key not in st.session_state:
        st.session_state[key] = None if key != "logged_in" else False


# ─── LOGIN / SIGNUP PAGE ────────────────────────────────
def show_login():
    st.markdown('<div class="retro-header"><h1>📚 GYANPUSTAK 📚</h1></div>', unsafe_allow_html=True)
    st.markdown("### 🔐 Login Portal")

    user_type = st.radio("I am a:", ["Student", "Employee"], horizontal=True, key="login_type")

    tab_login, tab_signup = st.tabs(["🔑 Login", "📝 Sign Up" if user_type == "Student" else "🔒 Login Only"])

    with tab_login:
        email = st.text_input("📧 Email", key="login_email")
        password = st.text_input("🔑 Password", type="password", key="login_pw")

        if st.button("🚀 Login", key="login_btn"):
            if not email or not password:
                st.error("Fill all fields.")
                return

            if user_type == "Student":
                user, err = login_student(email, password)
                if err:
                    st.error(f"❌ {err}")
                else:
                    st.session_state.user = user
                    st.session_state.user_type = "student"
                    st.session_state.logged_in = True
                    st.rerun()
            else:
                user, err = login_employee(email, password)
                if err:
                    st.error(f"❌ {err}")
                else:
                    st.session_state.user = user
                    st.session_state.user_type = "employee"
                    st.session_state.logged_in = True
                    st.rerun()

    with tab_signup:
        if user_type == "Employee":
            st.info("Employee accounts are created by Super Admin.")
        else:
            st.markdown("### 📝 Student Sign Up")
            c1, c2 = st.columns(2)
            fn = c1.text_input("First Name", key="su_fn")
            ln = c2.text_input("Last Name", key="su_ln")
            email_su = st.text_input("Email", key="su_email")
            pw = st.text_input("Password", type="password", key="su_pw")
            pw2 = st.text_input("Confirm Password", type="password", key="su_pw2")
            addr = st.text_area("Address", key="su_addr")
            phone = st.text_input("Phone", key="su_ph")
            dob = st.date_input("Date of Birth", min_value=date(1980, 1, 1), key="su_dob")

            unis = execute_query("SELECT university_id, name FROM university ORDER BY name")
            uni_names = ["None"] + [u["name"] for u in unis]
            uni_map = {u["name"]: u["university_id"] for u in unis}
            uni_sel = st.selectbox("🏫 University", uni_names, key="su_uni")

            major = st.text_input("Major", key="su_maj")
            status = st.selectbox("Status", ["undergraduate", "graduate"], key="su_status")
            year = st.number_input("Year of Study", 1, 6, 1, key="su_year")

            if st.button("✨ Create Account", key="su_btn"):
                if not fn or not ln or not email_su or not pw:
                    st.error("Fill required fields.")
                elif pw != pw2:
                    st.error("Passwords don't match.")
                else:
                    data = {
                        "first_name": fn, "last_name": ln, "email": email_su,
                        "password": pw, "address": addr or None, "phone": phone or None,
                        "dob": dob,
                        "university_id": uni_map.get(uni_sel) if uni_sel != "None" else None,
                        "major": major or None, "student_status": status,
                        "year_of_study": year
                    }
                    sid, err = signup_student(data)
                    if err:
                        st.error(f"❌ {err}")
                    else:
                        st.success(f"✅ Account created! Please login.")


# ─── STUDENT DASHBOARD ───────────────────────────────────
def show_student_dashboard():
    user = st.session_state.user
    st.sidebar.markdown(f"### 👋 {user['first_name']}")
    st.sidebar.markdown("**Student Portal**")

    nav = st.sidebar.radio("Navigate", ["📝 Profile", "🛒 Shop", "🎓 Courses", "🛒 Cart", "📋 Orders", "🎫 Tickets"],
                           key="student_nav")

    if st.sidebar.button("🚪 Logout", key="logout"):
        for key in ["user", "user_type", "logged_in"]:
            st.session_state[key] = None if key != "logged_in" else False
        st.rerun()

    st.markdown('<div class="retro-header"><h1>📚 GYANPUSTAK</h1></div>', unsafe_allow_html=True)

    if nav == "📝 Profile":
        sd.show_profile()
    elif nav == "🛒 Shop":
        sd.show_shop()
    elif nav == "🎓 Courses":
        sd.show_courses()
    elif nav == "🛒 Cart":
        sd.show_cart()
    elif nav == "📋 Orders":
        sd.show_orders()
    elif nav == "🎫 Tickets":
        sd.show_tickets()


# ─── EMPLOYEE DASHBOARD ──────────────────────────────────
def show_employee_dashboard():
    user = st.session_state.user
    role = user["role"]
    st.sidebar.markdown(f"### 👋 {user['first_name']}")
    st.sidebar.markdown(f"**{role.replace('_',' ').title()}**")

    nav_options = ["📝 Profile", "🎫 Tickets"]
    if role in ("admin", "super_admin"):
        nav_options += ["📚 Books", "🎓 Courses"]
    if role == "super_admin":
        nav_options.append("👥 Employees")

    nav = st.sidebar.radio("Navigate", nav_options, key="emp_nav")

    if st.sidebar.button("🚪 Logout", key="emp_logout"):
        for key in ["user", "user_type", "logged_in"]:
            st.session_state[key] = None if key != "logged_in" else False
        st.rerun()

    st.markdown('<div class="retro-header"><h1>📚 GYANPUSTAK </h1></div>', unsafe_allow_html=True)

    if nav == "📝 Profile":
        ed.show_profile()
    elif nav == "🎫 Tickets":
        if role == "customer_support":
            ed.show_cs_tickets()
        else:
            ed.show_admin_tickets()
    elif nav == "📚 Books":
        ed.show_books_mgmt()
    elif nav == "🎓 Courses":
        ed.show_courses_mgmt()
    elif nav == "👥 Employees":
        ed.show_employee_mgmt()


# ─── MAIN ────────────────────────────────────────────────
def main():
    if st.session_state.logged_in:
        if st.session_state.user_type == "student":
            show_student_dashboard()
        else:
            show_employee_dashboard()
    else:
        show_login()

if __name__ == "__main__":
    main()