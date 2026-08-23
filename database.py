"""
ApexPath Diagnostics - Database Setup & Initial Seeder
Implements SQLite schema matching the ER Diagram:
PATIENTS, DOCTORS, TESTS, TEST_PARAMETERS, BOOKINGS, BOOKING_TESTS, TEST_RESULTS.
"""

import sqlite3
import os

DB_FILE = os.path.join(os.path.dirname(__file__), 'pathology.db')

def get_db_connection():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()

    # Enable foreign keys
    cursor.execute("PRAGMA foreign_keys = ON;")

    # 1. PATIENTS Table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS patients (
        patient_id INTEGER PRIMARY KEY AUTOINCREMENT,
        full_name TEXT NOT NULL,
        age INTEGER NOT NULL,
        gender TEXT NOT NULL,
        phone TEXT NOT NULL,
        email TEXT NOT NULL,
        address TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    ''')

    # 2. DOCTORS Table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS doctors (
        doctor_id INTEGER PRIMARY KEY AUTOINCREMENT,
        doctor_name TEXT NOT NULL,
        specialization TEXT,
        license_no TEXT,
        phone TEXT,
        clinic_name TEXT
    );
    ''')

    # 3. TESTS Table (Master Test Directory)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS tests (
        test_id TEXT PRIMARY KEY,
        test_name TEXT NOT NULL,
        category TEXT NOT NULL,
        price REAL NOT NULL,
        original_price REAL NOT NULL,
        fasting_requirement TEXT,
        turnaround_time TEXT,
        description TEXT
    );
    ''')

    # 4. TEST_PARAMETERS Table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS test_parameters (
        parameter_id INTEGER PRIMARY KEY AUTOINCREMENT,
        test_id TEXT NOT NULL,
        parameter_name TEXT NOT NULL,
        unit_of_measure TEXT,
        min_normal_range REAL,
        max_normal_range REAL,
        FOREIGN KEY (test_id) REFERENCES tests (test_id) ON DELETE CASCADE
    );
    ''')

    # 5. BOOKINGS Table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS bookings (
        booking_id TEXT PRIMARY KEY,
        patient_id INTEGER NOT NULL,
        doctor_name TEXT,
        collection_type TEXT NOT NULL,
        appointment_date TEXT NOT NULL,
        time_slot TEXT NOT NULL,
        pickup_address TEXT,
        overall_status TEXT NOT NULL,
        status_step INTEGER NOT NULL DEFAULT 1,
        total_amount REAL NOT NULL,
        notes TEXT,
        verified_by TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (patient_id) REFERENCES patients (patient_id)
    );
    ''')

    # 6. BOOKING_TESTS Table (Junction)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS booking_tests (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        booking_id TEXT NOT NULL,
        test_id TEXT NOT NULL,
        price REAL NOT NULL,
        FOREIGN KEY (booking_id) REFERENCES bookings (booking_id) ON DELETE CASCADE,
        FOREIGN KEY (test_id) REFERENCES tests (test_id)
    );
    ''')

    # 7. TEST_RESULTS Table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS test_results (
        result_id INTEGER PRIMARY KEY AUTOINCREMENT,
        booking_id TEXT NOT NULL,
        parameter_name TEXT NOT NULL,
        observed_value TEXT NOT NULL,
        unit TEXT,
        min_range REAL,
        max_range REAL,
        flag_status TEXT NOT NULL,
        FOREIGN KEY (booking_id) REFERENCES bookings (booking_id) ON DELETE CASCADE
    );
    ''')

    conn.commit()
    conn.close()

def seed_db():
    conn = get_db_connection()
    cursor = conn.cursor()

    # Check if already seeded
    cursor.execute("SELECT COUNT(*) FROM tests")
    if cursor.fetchone()[0] > 0:
        conn.close()
        return

    # Seed Diagnostic Tests Master Directory
    tests_data = [
        ("T01", "Complete Blood Count (CBC)", "Hematology", 25.00, 35.00, "No fasting required", "4 Hours", "Evaluates overall health and detects anemia, infection, inflammation, and blood disorders."),
        ("T02", "Lipid Profile (Cholesterol Panel)", "Biochemistry", 40.00, 55.00, "10-12 Hours Fasting Required", "6 Hours", "Assesses cardiovascular risk by measuring LDL, HDL, and triglycerides."),
        ("T03", "Thyroid Profile (Total T3, T4, TSH)", "Thyroid & Hormones", 35.00, 50.00, "No fasting required (Morning preferred)", "8 Hours", "Screens for hyperthyroidism and hypothyroidism by measuring critical metabolic hormones."),
        ("T04", "Glycated Hemoglobin (HbA1c)", "Diabetes", 30.00, 42.00, "No fasting required", "4 Hours", "Measures 3-month average blood glucose control for diabetic monitoring and prediabetes."),
        ("T05", "Liver Function Test (LFT)", "Biochemistry", 45.00, 60.00, "8-10 Hours Fasting Recommended", "6 Hours", "Comprehensive panel evaluating liver enzyme activity, bilirubin, and protein synthesis."),
        ("T06", "Renal / Kidney Function Profile (KFT)", "Biochemistry", 38.00, 48.00, "No fasting required", "5 Hours", "Measures urea, blood urea nitrogen (BUN), creatinine, and serum electrolytes."),
        ("T07", "Vitamin D (25-Hydroxy)", "Biochemistry", 49.00, 70.00, "No fasting required", "12 Hours", "Essential test to detect bone density risk, fatigue, and immune system deficiency."),
        ("T08", "Vitamin B12 (Cyanocobalamin)", "Biochemistry", 45.00, 65.00, "Overnight Fasting", "8 Hours", "Crucial for nerve function, neurological health, and healthy red blood cell production."),
        ("T09", "Urine Routine & Microscopic (CUE)", "Microbiology", 18.00, 25.00, "Clean Catch Mid-stream sample", "3 Hours", "Screens for urinary tract infections (UTI), kidney disease, and diabetes markers.")
    ]

    cursor.executemany('''
    INSERT INTO tests (test_id, test_name, category, price, original_price, fasting_requirement, turnaround_time, description)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?);
    ''', tests_data)

    # Seed Test Parameters
    params_data = [
        # CBC (T01)
        ("T01", "Hemoglobin (Hb)", "g/dL", 12.0, 15.5),
        ("T01", "Total RBC Count", "mil/µL", 3.8, 5.2),
        ("T01", "Total Leucocyte Count (WBC)", "/µL", 4000.0, 11000.0),
        ("T01", "Platelet Count", "Lakh/cumm", 1.5, 4.5),
        ("T01", "Hematocrit (PCV)", "%", 36.0, 46.0),
        ("T01", "Eosinophils", "%", 1.0, 6.0),
        # Lipid Profile (T02)
        ("T02", "Total Cholesterol", "mg/dL", 125.0, 200.0),
        ("T02", "HDL Cholesterol (Good)", "mg/dL", 40.0, 60.0),
        ("T02", "LDL Cholesterol (Bad)", "mg/dL", 50.0, 100.0),
        ("T02", "Triglycerides", "mg/dL", 50.0, 150.0),
        ("T02", "VLDL Cholesterol", "mg/dL", 5.0, 30.0),
        # Thyroid Profile (T03)
        ("T03", "Total Triiodothyronine (T3)", "ng/dL", 80.0, 200.0),
        ("T03", "Total Thyroxine (T4)", "µg/dL", 4.8, 11.6),
        ("T03", "Thyroid Stimulating Hormone (TSH)", "µIU/mL", 0.35, 4.94),
        # HbA1c (T04)
        ("T04", "HbA1c (Glycated Hb)", "%", 4.0, 5.6),
        ("T04", "Estimated Average Glucose (eAG)", "mg/dL", 70.0, 115.0),
        # Liver Function (T05)
        ("T05", "Bilirubin Total", "mg/dL", 0.2, 1.2),
        ("T05", "SGOT / AST", "U/L", 10.0, 40.0),
        ("T05", "SGPT / ALT", "U/L", 7.0, 56.0),
        ("T05", "Alkaline Phosphatase (ALP)", "U/L", 44.0, 147.0),
        ("T05", "Serum Albumin", "g/dL", 3.5, 5.2),
        # Kidney Function (T06)
        ("T06", "Serum Creatinine", "mg/dL", 0.7, 1.3),
        ("T06", "Blood Urea Nitrogen (BUN)", "mg/dL", 7.0, 20.0),
        ("T06", "Uric Acid", "mg/dL", 3.5, 7.2),
        ("T06", "Sodium (Na+)", "mmol/L", 136.0, 145.0),
        # Vitamin D (T07)
        ("T07", "25-OH Vitamin D Total", "ng/mL", 30.0, 100.0),
        # Vitamin B12 (T08)
        ("T08", "Vitamin B12", "pg/mL", 211.0, 911.0)
    ]

    cursor.executemany('''
    INSERT INTO test_parameters (test_id, parameter_name, unit_of_measure, min_normal_range, max_normal_range)
    VALUES (?, ?, ?, ?, ?);
    ''', params_data)

    # Seed Sample Patients
    patients = [
        ("Jane Smith", 34, "Female", "+1 555-0192", "jane.smith@example.com", "742 Evergreen Terrace, Springfield"),
        ("Michael Chang", 48, "Male", "+1 555-4821", "m.chang@corporate.org", "Walk-in Center, Downtown Lab"),
        ("Emily Watson", 29, "Female", "+1 555-8392", "emily.w@gmail.com", "Apt 4B, 128 Lincoln Blvd")
    ]
    cursor.executemany('''
    INSERT INTO patients (full_name, age, gender, phone, email, address)
    VALUES (?, ?, ?, ?, ?, ?);
    ''', patients)

    # Seed Bookings
    bookings = [
        ("APX-9101", 1, "Dr. Robert Davis, MD", "Home Collection", "2026-08-22", "07:00 AM - 08:30 AM (Fasting)", "742 Evergreen Terrace, Springfield", "Report Ready", 6, 25.00, "CBC results show healthy indices. Mild eosinophilia (7.4%) noted.", "Dr. Marcus Vance, MD, FRCPath"),
        ("APX-9102", 2, "Dr. Alice Morgan, MD", "Lab Visit", "2026-08-23", "08:30 AM - 10:00 AM (Fasting)", "Main Laboratory Clinic", "Analysis / Testing", 4, 70.00, "Automated spectrophotometry analysis underway.", "Pending Lab Analyst"),
        ("APX-9103", 3, "Self Referral", "Home Collection", "2026-08-23", "10:00 AM - 12:00 PM", "Apt 4B, 128 Lincoln Blvd", "Sample Collected", 2, 35.00, "Specimen collected in SST gel tube, cold-chain transit to central lab.", "Phlebotomy Dispatch")
    ]
    cursor.executemany('''
    INSERT INTO bookings (booking_id, patient_id, doctor_name, collection_type, appointment_date, time_slot, pickup_address, overall_status, status_step, total_amount, notes, verified_by)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
    ''', bookings)

    # Seed Booking Tests
    b_tests = [
        ("APX-9101", "T01", 25.00),
        ("APX-9102", "T02", 40.00),
        ("APX-9102", "T04", 30.00),
        ("APX-9103", "T03", 35.00)
    ]
    cursor.executemany('''
    INSERT INTO booking_tests (booking_id, test_id, price)
    VALUES (?, ?, ?);
    ''', b_tests)

    # Seed Test Results for APX-9101
    results = [
        ("APX-9101", "Hemoglobin (Hb)", "13.8", "g/dL", 12.0, 15.5, "Normal"),
        ("APX-9101", "Total RBC Count", "4.6", "mil/µL", 3.8, 5.2, "Normal"),
        ("APX-9101", "Total Leucocyte Count (WBC)", "7200", "/µL", 4000.0, 11000.0, "Normal"),
        ("APX-9101", "Platelet Count", "2.8", "Lakh/cumm", 1.5, 4.5, "Normal"),
        ("APX-9101", "Hematocrit (PCV)", "41.2", "%", 36.0, 46.0, "Normal"),
        ("APX-9101", "Eosinophils", "7.4", "%", 1.0, 6.0, "High")
    ]
    cursor.executemany('''
    INSERT INTO test_results (booking_id, parameter_name, observed_value, unit, min_range, max_range, flag_status)
    VALUES (?, ?, ?, ?, ?, ?, ?);
    ''', results)

    conn.commit()
    conn.close()

if __name__ == '__main__':
    init_db()
    seed_db()
    print("ApexPath Diagnostics SQLite Database initialized and seeded successfully.")
