import streamlit as st
import sqlite3
import hashlib
import re
from utils.styles import load_css, premium_sidebar, footer

# ---------------------------------------------------
# PAGE CONFIG
# ---------------------------------------------------
st.set_page_config(
    page_title="Login | MediDecode",
    page_icon="🔐",
    layout="wide"
)

load_css()
premium_sidebar()

# ---------------------------------------------------
# DATABASE
# ---------------------------------------------------
conn = sqlite3.connect("users.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    email TEXT UNIQUE,
    password TEXT,
    role TEXT
)
""")
conn.commit()

try:
    cursor.execute("ALTER TABLE users ADD COLUMN profile_pic BLOB")
    conn.commit()
except Exception:
    pass

# ---------------------------------------------------
# HELPERS
# ---------------------------------------------------
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


def register_user(name, email, password, role):
    try:
        cursor.execute(
            "INSERT INTO users(name,email,password,role) VALUES(?,?,?,?)",
            (name, email, hash_password(password), role)
        )
        conn.commit()
        return True
    except:
        return False


def login_user(email, password):
    cursor.execute(
        "SELECT id, name, email, password, role, profile_pic FROM users WHERE email=? AND password=?",
        (email, hash_password(password))
    )
    data = cursor.fetchone()
    return data

def update_user(user_id, name, role, profile_pic_bytes=None):
    try:
        if profile_pic_bytes is not None:
            cursor.execute(
                "UPDATE users SET name=?, role=?, profile_pic=? WHERE id=?",
                (name, role, profile_pic_bytes, user_id)
            )
        else:
            cursor.execute(
                "UPDATE users SET name=?, role=? WHERE id=?",
                (name, role, user_id)
            )
        conn.commit()
        return True
    except:
        return False


# ---------------------------------------------------
# SESSION
# ---------------------------------------------------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "user_name" not in st.session_state:
    st.session_state.user_name = ""

# ---------------------------------------------------
# IF LOGGED IN
# ---------------------------------------------------
if st.session_state.logged_in:
    
    # Fallback for existing sessions before this update
    if "user_id" not in st.session_state:
        cursor.execute("SELECT id, email, role, profile_pic FROM users WHERE name=?", (st.session_state.user_name,))
        fallback_data = cursor.fetchone()
        if fallback_data:
            st.session_state.user_id = fallback_data[0]
            st.session_state.user_email = fallback_data[1]
            st.session_state.user_role = fallback_data[2]
            st.session_state.user_profile_pic = fallback_data[3]
        else:
            st.session_state.user_id = None
            st.session_state.user_email = "Unknown"
            st.session_state.user_role = "Patient"
            st.session_state.user_profile_pic = None
            
    if "user_profile_pic" not in st.session_state:
        st.session_state.user_profile_pic = None

    if st.session_state.user_profile_pic:
        import base64
        b64_img = base64.b64encode(st.session_state.user_profile_pic).decode()
        avatar_html = f'<img src="data:image/jpeg;base64,{b64_img}" style="width:80px; height:80px; border-radius:50%; object-fit:cover; border: 2px solid #0ea5e9; margin-bottom: 10px;">'
    else:
        avatar_html = "<h1>👋</h1>"

    st.markdown(
        f"""
        <div class='card glow'
             style='max-width:600px;margin:auto;text-align:center;padding:30px;'>
            {avatar_html}
            <h2 style='margin-top:0;'>Welcome {st.session_state.user_name}</h2>
            <p>Manage your account details below.</p>
        </div>
        <br>
        """,
        unsafe_allow_html=True
    )

    prof_col1, prof_col2, prof_col3 = st.columns([1, 2, 1])
    with prof_col2:
        tab_info, tab_edit = st.tabs(["👤 Profile Info", "✏️ Edit Profile"])

        with tab_info:
            st.markdown("<div class='card'>", unsafe_allow_html=True)
            
            if st.session_state.user_profile_pic:
                import base64
                b64_img = base64.b64encode(st.session_state.user_profile_pic).decode()
                st.markdown(f'''
                    <div style="display:flex; justify-content:center; margin-bottom:20px;">
                        <img src="data:image/jpeg;base64,{b64_img}" style="width:130px; height:130px; border-radius:50%; object-fit:cover; border: 3px solid #00ffcc; box-shadow: 0 0 15px rgba(0,255,204,0.3);">
                    </div>
                ''', unsafe_allow_html=True)
            else:
                st.markdown("<h1 style='text-align:center; margin:0;'>👤</h1>", unsafe_allow_html=True)
                
            st.markdown(f"""
                <h4 style="margin-top:10px;">User Information</h4>
                <p style="margin-bottom:5px;"><b>Name:</b> {st.session_state.user_name}</p>
                <p style="margin-bottom:5px;"><b>Email:</b> {st.session_state.user_email}</p>
                <p style="margin-bottom:5px;"><b>Role:</b> {st.session_state.user_role}</p>
            </div>
            """, unsafe_allow_html=True)
            
            st.markdown("<br>", unsafe_allow_html=True)
            c1, c2 = st.columns(2)
            with c1:
                if st.button("🚀 Go to Analyzer", use_container_width=True, type="primary"):
                    st.switch_page("pages/1_Analyzer.py")
            with c2:
                if st.button("🔓 Logout", use_container_width=True):
                    st.session_state.logged_in = False
                    st.session_state.user_name = ""
                    st.rerun()

        with tab_edit:
            with st.form("edit_profile_form"):
                new_dp = st.file_uploader("Upload Profile Picture", type=["png", "jpg", "jpeg"])
                new_name = st.text_input("Full Name", value=st.session_state.user_name)
                st.text_input("Email (Cannot be changed)", value=st.session_state.user_email, disabled=True)
                
                roles = ["Patient", "Doctor", "Student", "Caregiver"]
                current_role_index = roles.index(st.session_state.user_role) if st.session_state.user_role in roles else 0
                new_role = st.selectbox("Role", roles, index=current_role_index)
                
                submit_edit = st.form_submit_button("Save Changes", use_container_width=True, type="primary")
                
                if submit_edit:
                    if not new_name:
                        st.error("Name cannot be empty")
                    else:
                        pic_bytes = new_dp.getvalue() if new_dp else None
                        if update_user(st.session_state.user_id, new_name, new_role, pic_bytes):
                            st.session_state.user_name = new_name
                            st.session_state.user_role = new_role
                            if pic_bytes:
                                st.session_state.user_profile_pic = pic_bytes
                            st.success("Profile updated successfully!")
                            st.rerun()
                        else:
                            st.error("Error updating profile")

    footer("Login")
    st.stop()

# ---------------------------------------------------
# PAGE HEADER
# ---------------------------------------------------
st.markdown(
    """
    <div class="display-title">
        Secure Login & Registration
    </div>
    <p class="sub-text">
        Access your MediDecode workspace securely.
    </p>
    """,
    unsafe_allow_html=True
)

# ---------------------------------------------------
# LAYOUT
# ---------------------------------------------------
left, right = st.columns([1.1,1], gap="large")

# ---------------------------------------------------
# LEFT SIDE
# ---------------------------------------------------
with left:
    st.markdown(
        """
        <div class="card">
            <h3>Why Create Account?</h3>
            <p>✔ Save report history</p>
            <p>✔ Faster future analysis</p>
            <p>✔ Premium tools access</p>
            <p>✔ Multi-device access</p>
            <p>✔ Secure encrypted login</p>
        </div>
        """,
        unsafe_allow_html=True
    )

# ---------------------------------------------------
# RIGHT SIDE
# ---------------------------------------------------
with right:

    st.markdown("<div class='card'>", unsafe_allow_html=True)

    tab1, tab2 = st.tabs(["🔐 Login", "✨ Register"])

    # -------------------------------------------
    # LOGIN
    # -------------------------------------------
    with tab1:
        email = st.text_input("Email", key="login_email")
        password = st.text_input("Password", type="password", key="login_pass")

        if st.button("Sign In", use_container_width=True):

            if not email or not password:
                st.error("Enter email and password")

            else:
                user = login_user(email, password)

                if user:
                    st.session_state.logged_in = True
                    st.session_state.user_id = user[0]
                    st.session_state.user_name = user[1]
                    st.session_state.user_email = user[2]
                    st.session_state.user_role = user[4]
                    st.session_state.user_profile_pic = user[5]
                    st.success("Login successful")
                    st.rerun()
                else:
                    st.error("Invalid email or password")

    # -------------------------------------------
    # REGISTER
    # -------------------------------------------
    with tab2:
        name = st.text_input("Full Name")
        reg_email = st.text_input("Email")
        reg_pass = st.text_input("Password", type="password")
        confirm = st.text_input("Confirm Password", type="password")

        role = st.selectbox(
            "Role",
            ["Patient", "Doctor", "Student", "Caregiver"]
        )

        terms = st.checkbox("I agree to Terms")

        if st.button("Create Account", use_container_width=True):

            if not all([name, reg_email, reg_pass, confirm]):
                st.error("Fill all fields")

            elif not re.match(r"[^@]+@[^@]+\.[^@]+", reg_email):
                st.error("Invalid email")

            elif len(reg_pass) < 6:
                st.error("Password minimum 6 characters")

            elif reg_pass != confirm:
                st.error("Passwords do not match")

            elif not terms:
                st.warning("Accept terms first")

            else:
                success = register_user(
                    name,
                    reg_email,
                    reg_pass,
                    role
                )

                if success:
                    st.success("Account created. Please login.")
                else:
                    st.error("Email already exists")

    st.markdown("</div>", unsafe_allow_html=True)

footer("Login")