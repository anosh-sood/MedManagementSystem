import streamlit as st
from datetime import date
import os
import tempfile
from dotenv import load_dotenv
import mysql.connector
import google.generativeai as genai
import PyPDF2

import streamlit as st
import base64

# Set tab title and favicon
st.set_page_config(
    page_title="QuickDoc",
    page_icon="icon.webp"
)

# Function to load a local image and convert to base64 for embedding
def get_base64_of_bin_file(bin_file):
    with open(bin_file, 'rb') as f:
        data = f.read()
    return base64.b64encode(data).decode()

# Load your icon as base64
icon_base64 = get_base64_of_bin_file("icon.webp")

# Inject corrected high-contrast CSS theme
st.markdown(f"""
    <style>
        /* Entire app background */
        body, .stApp {{
            background: linear-gradient(135deg, #b8c6db 0%, #f5f7fa 100%) !important;
            color: #0a0a0a !important;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        }}

        /* Title section */
        .title-container {{
            display: flex;
            align-items: center;
            gap: 12px;
            font-size: 2.6rem;
            font-weight: 800;
            color: #08338f !important;
            margin-bottom: 1.2rem;
            text-shadow: 1px 1px 3px rgba(0,0,0,0.2);
        }}
        .title-container img {{
            width: 52px;
            height: 52px;
            object-fit: contain;
            border-radius: 10px;
        }}

        /* Main content container */
        .block-container {{
            background-color: #ffffff !important;
            padding: 1.8rem 2rem;
            border-radius: 16px;
            box-shadow: 0 4px 25px rgba(0, 0, 0, 0.1);
        }}

        /* Headings */
        h1, h2, h3, h4, h5, h6 {{
            color: #0b3ba7 !important;
            font-weight: 700;
        }}

        /* Paragraphs and general text */
        p, span, label, div {{
            color: #111111 !important;
            font-size: 1rem;
        }}

        /* Buttons */
        .stButton>button {{
            background-color: #0b3ba7 !important;
            color: #ffffff !important;
            font-weight: 600 !important;
            border-radius: 10px !important;
            padding: 10px 22px !important;
            border: none !important;
            box-shadow: 0 3px 8px rgba(0,0,0,0.2);
            transition: all 0.3s ease-in-out;
        }}
        .stButton>button:hover {{
            background-color: #062a77 !important;
            transform: scale(1.03);
        }}

        /* Sidebar styling */
        section[data-testid="stSidebar"] > div:first-child {{
            background: linear-gradient(180deg, #062a77 0%, #3f68de 100%) !important;
            color: #ffffff !important;
        }}
        .stSidebar, .css-1d391kg, .css-cdomkg {{
            color: #ffffff !important;
        }}

        /* Input fields */
        input, textarea, select {{
            background-color: #f0f4ff !important;
            color: #111 !important;
            border: 1px solid #b0c4ff !important;
            border-radius: 6px !important;
        }}

        /* Expanders */
        details {{
            background-color: #f5f8ff !important;
            border-radius: 10px !important;
            border: 1px solid #c3d4ff !important;
            padding: 0.5rem 1rem !important;
            margin-bottom: 1rem !important;
        }}
        summary {{
            color: #0b3ba7 !important;
            font-weight: 600 !important;
            font-size: 1.05rem !important;
        }}

        /* Alerts (success, info, error, warning) */
        .stAlert {{
            border-radius: 10px !important;
            padding: 0.8rem 1rem !important;
            font-size: 1rem !important;
        }}

        /* Horizontal divider */
        hr {{
            border: 0 !important;
            border-top: 2px solid #e0e6f5 !important;
            margin: 1.5rem 0 !important;
        }}
    </style>

    <div class="title-container">
        <img src="data:image/webp;base64,{icon_base64}" alt="QuickDoc Icon" />
        QuickDoc
    </div>
""", unsafe_allow_html=True)


# Load environment variables
load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    st.error("API Key not found. Please check your .env file.")
    st.stop()

# MYSQL DATABASE CONFIGURATION
def get_db_connection():
    return mysql.connector.connect(
        host=os.getenv('MYSQL_HOST'),
        user=os.getenv('MYSQL_USER'),
        password=os.getenv('MYSQL_PASSWORD'),
        database=os.getenv('MYSQL_DATABASE')
    )

# Configure Gemini API
genai.configure(api_key=API_KEY)
model = genai.GenerativeModel("gemini-2.0-flash")

# Function to summarize report using Gemini
def gemini_api_summary(content):
    prompt = "Analyze this medical report concisely. Provide key findings, diagnoses, and recommendations."
    try:
        response = model.generate_content([prompt, content])
        return response.text if hasattr(response, "text") else "No response received."
    except Exception as e:
        return f"Error: {str(e)}"

# ✅ New: PDF text extractor
def extract_text_from_pdf(pdf_file):
    pdf_reader = PyPDF2.PdfReader(pdf_file)
    return "\n".join(page.extract_text() or "" for page in pdf_reader.pages)

# ------------------------
# Streamlit Interface
# ------------------------
st.title("Healthcare Appointment System")
section = st.sidebar.selectbox("Select Section", ["Patient", "Doctor", "Admin"])

# ------------------------
# PATIENT SECTION
# ------------------------
if section == "Patient":
    st.header("Patient Section")

    # Patient registration
    with st.expander("Patient Registration"):
        reg_name = st.text_input("Register: Name", key="reg_patient_name")
        reg_password = st.text_input("Register: Password", type="password", key="reg_patient_pwd")
        reg_email = st.text_input("Register: Email", key="reg_patient_email")
        if st.button("Register Patient"):
            if reg_name and reg_password and reg_email:
                conn = get_db_connection()
                cur = conn.cursor()
                cur.execute("SELECT id FROM patients WHERE name=%s", (reg_name,))
                if cur.fetchone():
                    st.info("Patient already registered.")
                else:
                    cur.execute("INSERT INTO patients (name, password, email) VALUES (%s, %s, %s)",
                                (reg_name, reg_password, reg_email))
                    conn.commit()
                    st.success(f"Patient '{reg_name}' registered. You can now log in.")
                cur.close()
                conn.close()
            else:
                st.error("Fill name, password and email.")

    # Patient login
    with st.expander("Patient Login"):
        login_name = st.text_input("Login: Name", key="login_patient_name")
        login_password = st.text_input("Login: Password", type="password", key="login_patient_pwd")
        if st.button("Login as Patient"):
            conn = get_db_connection()
            cur = conn.cursor(dictionary=True)
            cur.execute("SELECT * FROM patients WHERE name=%s AND password=%s", (login_name, login_password))
            patient = cur.fetchone()
            if patient:
                st.session_state["logged_in_patient"] = patient["id"]
                st.success(f"Logged in as {patient['name']}")
            else:
                st.error("Invalid credentials.")
            cur.close()
            conn.close()

    # After login
    if "logged_in_patient" in st.session_state and st.session_state.logged_in_patient:
        patient_id = st.session_state.logged_in_patient
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT name FROM patients WHERE id=%s", (patient_id,))
        patient_name = cur.fetchone()[0]
        cur.close()
        conn.close()
        st.subheader(f"Welcome, {patient_name}")

        doctor_name = st.text_input("Doctor Name for Appointment")
        appointment_date = st.date_input("Select Appointment Date", value=date.today())

        uploaded_file = st.file_uploader("Upload Your Medical Report", type=["pdf", "txt", "docx"],
                                         key="patient_report_file")
        report_summary = None

        # ✅ Updated extractor logic
        if uploaded_file:
            try:
                if uploaded_file.type == "application/pdf":
                    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
                        tmp_file.write(uploaded_file.getvalue())
                        tmp_file_path = tmp_file.name
                    with open(tmp_file_path, "rb") as pdf_file:
                        file_content = extract_text_from_pdf(pdf_file)
                    os.unlink(tmp_file_path)
                else:
                    file_content = uploaded_file.read().decode("utf-8", errors="ignore")

                with st.spinner("Generating report summary using Gemini..."):
                    report_summary = gemini_api_summary(file_content)
                st.subheader("Report Summary")
                st.write(report_summary)
            except Exception as e:
                st.error(f"Error reading or summarizing file: {e}")

        if st.button("Request Appointment"):
            if not doctor_name or not appointment_date:
                st.error("Please fill in all fields.")
            elif not report_summary:
                st.error("Please upload your report and generate summary before requesting appointment.")
            else:
                conn = get_db_connection()
                cur = conn.cursor()
                cur.execute("SELECT id FROM doctors WHERE name=%s", (doctor_name,))
                doc_info = cur.fetchone()
                if not doc_info:
                    st.error("Doctor not found.")
                else:
                    doctor_id = doc_info[0]
                    cur.execute("""
                        INSERT INTO appointments (patient_id, doctor_id, date, status, report_summary)
                        VALUES (%s, %s, %s, %s, %s)
                    """, (patient_id, doctor_id, appointment_date, "Pending", report_summary))
                    conn.commit()
                    st.success("Appointment request sent with report summary.")
                cur.close()
                conn.close()

        st.markdown("---")
        st.subheader("My Appointments & Prescriptions")
        conn = get_db_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute("""
            SELECT a.*, d.name AS doctor_name
            FROM appointments a
            JOIN doctors d ON a.doctor_id=d.id
            WHERE a.patient_id=%s
            ORDER BY a.date DESC
        """, (patient_id,))
        my_apps = cur.fetchall()
        for idx, app in enumerate(my_apps, 1):
            with st.expander(f"Appointment {idx}: Dr.{app['doctor_name']} on {app['date']} [{app['status']}]"):
                st.write(f"Status: {app['status']}")
                st.write("Report Summary:")
                st.write(app["report_summary"])
                cur.execute("""
                    SELECT medicine_name, breakfast_before_after, lunch_before_after, dinner_before_after
                    FROM prescriptions WHERE appointment_id=%s
                """, (app['id'],))
                pres_list = cur.fetchall()
                st.write("Prescription:")
                if pres_list:
                    for pres in pres_list:
                        st.markdown(f"**Medicine:** {pres['medicine_name']}")
                        for meal in ["Breakfast", "Lunch", "Dinner"]:
                            before_after = pres[f"{meal.lower()}_before_after"]
                            if before_after != "None":
                                st.write(f"{meal}: Take {before_after.lower()} the meal")
                else:
                    st.info("No prescription added yet.")
        cur.close()
        conn.close()
    else:
        st.info("Login as patient to request appointment and view your prescriptions.")

# ------------------------
# DOCTOR SECTION
# ------------------------
elif section == "Doctor":
    st.header("Doctor Section")
    with st.expander("Doctor Registration"):
        reg_doc_name = st.text_input("Register: Name", key="reg_doc_name")
        reg_doc_pwd = st.text_input("Register: Password", type="password", key="reg_doc_pwd")
        if st.button("Register Doctor"):
            if reg_doc_name and reg_doc_pwd:
                conn = get_db_connection()
                cur = conn.cursor()
                cur.execute("SELECT id FROM doctors WHERE name=%s", (reg_doc_name,))
                if cur.fetchone():
                    st.info("Doctor already registered.")
                else:
                    cur.execute("INSERT INTO doctors (name, password) VALUES (%s, %s)",
                                (reg_doc_name, reg_doc_pwd))
                    conn.commit()
                    st.success("Doctor registered successfully.")
                cur.close()
                conn.close()
            else:
                st.error("Please enter both name and password to register.")

    with st.expander("Doctor Login"):
        login_doc_name = st.text_input("Login: Name", key="login_doc_name")
        login_doc_pwd = st.text_input("Login: Password", type="password", key="login_doc_pwd")
        if st.button("Login as Doctor"):
            conn = get_db_connection()
            cur = conn.cursor(dictionary=True)
            cur.execute("SELECT * FROM doctors WHERE name=%s AND password=%s", (login_doc_name, login_doc_pwd))
            doctor = cur.fetchone()
            if doctor:
                st.session_state["logged_in_doctor"] = doctor["id"]
                st.success(f"Logged in as Dr. {doctor['name']}")
            else:
                st.error("Invalid doctor credentials.")
            cur.close()
            conn.close()

    if "logged_in_doctor" in st.session_state and st.session_state.logged_in_doctor:
        doctor_id = st.session_state.logged_in_doctor
        conn = get_db_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT name FROM doctors WHERE id=%s", (doctor_id,))
        doctor_name = cur.fetchone()["name"]
        st.subheader(f"Welcome, Dr. {doctor_name}")
        cur.execute("""
            SELECT a.*, p.name AS patient_name
            FROM appointments a
            JOIN patients p ON a.patient_id=p.id
            WHERE a.doctor_id=%s
            ORDER BY a.date DESC
        """, (doctor_id,))
        doc_apps = cur.fetchall()
        for idx, app in enumerate(doc_apps, 1):
            with st.expander(f"Appointment {idx}: {app['patient_name']} on {app['date']} [{app['status']}]"):
                st.write(f"Status: {app['status']}")
                st.write("Report Summary:")
                st.write(app["report_summary"] if app["report_summary"] else "*No report summary*")

                if app["status"] == "Pending":
                    col1, col2 = st.columns(2)
                    with col1:
                        if st.button(f"Approve {idx}", key=f"approve_{idx}"):
                            cur.execute("UPDATE appointments SET status='Approved' WHERE id=%s", (app['id'],))
                            conn.commit()
                            st.success(f"Appointment approved for {app['patient_name']}. Please add prescription.")
                    with col2:
                        if st.button(f"Reject {idx}", key=f"reject_{idx}"):
                            cur.execute("UPDATE appointments SET status='Rejected' WHERE id=%s", (app['id'],))
                            conn.commit()
                            st.warning(f"Appointment rejected for {app['patient_name']}.")

                if app["status"] == "Approved":
                    with st.form(key=f"prescribe_{idx}"):
                        med_name = st.text_input("Medicine name", value="", key=f"med_{idx}")
                        meal_options = {}
                        for meal in ["Breakfast", "Lunch", "Dinner"]:
                            meal_options[meal] = st.selectbox(
                                f"{meal}: When to take?",
                                options=["None", "Before", "After"],
                                key=f"{meal}_{idx}"
                            )
                        submitted = st.form_submit_button("Add/Update Prescription")
                        if submitted:
                            if not med_name.strip():
                                st.warning("Enter medicine name.")
                            else:
                                # Check if prescription exists
                                cur.execute(
                                    "SELECT id FROM prescriptions WHERE appointment_id=%s AND medicine_name=%s",
                                    (app['id'], med_name.strip())
                                )
                                if cur.fetchone():
                                    # Update existing prescription
                                    cur.execute("""
                                        UPDATE prescriptions
                                        SET breakfast_before_after=%s, lunch_before_after=%s, dinner_before_after=%s
                                        WHERE appointment_id=%s AND medicine_name=%s
                                    """, (meal_options["Breakfast"], meal_options["Lunch"],
                                          meal_options["Dinner"], app['id'], med_name.strip()))
                                else:
                                    # Insert new prescription
                                    cur.execute("""
                                        INSERT INTO prescriptions
                                        (appointment_id, medicine_name, breakfast_before_after,
                                         lunch_before_after, dinner_before_after)
                                        VALUES (%s, %s, %s, %s, %s)
                                    """, (app['id'], med_name.strip(),
                                          meal_options["Breakfast"], meal_options["Lunch"],
                                          meal_options["Dinner"]))
                                conn.commit()
                                st.success(f"Prescription for '{med_name}' updated.")

                                # Fetch patient email safely
                                cur.execute("SELECT email FROM patients WHERE id=%s", (app['patient_id'],))
                                patient_email_row = cur.fetchone()
                                if patient_email_row:
                                    patient_email = patient_email_row['email']
                                else:
                                    patient_email = None

                                # Email sending removed as per requirement

                cur.execute("""
                    SELECT medicine_name, breakfast_before_after, lunch_before_after, dinner_before_after
                    FROM prescriptions WHERE appointment_id=%s
                """, (app['id'],))
                pres_list = cur.fetchall()
                if pres_list:
                    st.markdown("### Current Prescription(s)")
                    for pres in pres_list:
                        st.markdown(f"**Medicine:** {pres['medicine_name']}")
                        for meal in ["Breakfast", "Lunch", "Dinner"]:
                            before_after = pres[f"{meal.lower()}_before_after"]
                            if before_after != "None":
                                st.write(f"{meal}: Take {before_after.lower()} the meal")
        cur.close()
        conn.close()
    else:
        st.info("Please login as doctor to view/approve appointments and prescribe.")

# ------------------------
# ADMIN SECTION
# ------------------------
elif section == "Admin":
    st.header("Admin Section")
    password = st.text_input("Enter Admin Password", type="password")
    if password == "123456789":
        st.success("Admin Access Granted")
        conn = get_db_connection()
        cur = conn.cursor()
        st.subheader("Registered Patients")
        cur.execute("SELECT name FROM patients")
        for p in cur.fetchall():
            st.write(p[0])
        st.subheader("Registered Doctors")
        cur.execute("SELECT name FROM doctors")
        for d in cur.fetchall():
            st.write(d[0])
        st.subheader("All Appointments")
        cur.execute("""
            SELECT a.*, p.name AS patient_name, d.name AS doctor_name
            FROM appointments a
            JOIN patients p ON a.patient_id=p.id
            JOIN doctors d ON a.doctor_id=d.id
        """)
        apps_list = cur.fetchall()
        colnames = [desc[0] for desc in cur.description]
        for idx, app in enumerate(apps_list, 1):
            app_dict = dict(zip(colnames, app))
            with st.expander(f"Appointment {idx}: {app_dict['status']}"):
                st.write(f"Patient: {app_dict['patient_name']}")
                st.write(f"Doctor: {app_dict['doctor_name']}")
                st.write(f"Date: {app_dict['date']}")
                st.subheader("Report Summary")
                st.write(app_dict["report_summary"])
                cur2 = conn.cursor()
                cur2.execute("""
                    SELECT medicine_name, breakfast_before_after, lunch_before_after, dinner_before_after
                    FROM prescriptions WHERE appointment_id=%s
                """, (app_dict['id'],))
                pres_list = cur2.fetchall()
                if pres_list:
                    st.subheader("Prescription")
                    for pres in pres_list:
                        st.markdown(f"**Medicine:** {pres[0]}")
                        meals = ["Breakfast", "Lunch", "Dinner"]
                        for i, meal in enumerate(meals, 1):
                            before_after = pres[i]
                            if before_after != "None":
                                st.write(f"{meal}: Take {before_after.lower()} the meal")
                else:
                    st.info("No prescription added yet.")
                cur2.close()
        cur.close()
        conn.close()
    else:
        st.error("Incorrect admin password.")
else:
    st.write("Please select a valid section.")
