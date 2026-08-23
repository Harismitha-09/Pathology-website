"""
ApexPath Diagnostics - Flask Web Server & RAG + LLM Integration
Provides endpoints for:
- Catalog Directory & Wellness Packages
- Appointment Booking & Barcode Generation
- Live 6-Stage Sample Tracker
- Digital Clinical Report Viewer & PDF
- LIS (Laboratory Information System) Technician & Pathologist Workflow
- AI Pathology Assistant with RAG Vector Retrieval & OpenRouter LLM
"""

import os
import random
import sqlite3
from flask import Flask, render_template, request, jsonify
from werkzeug.utils import secure_filename
from database import init_db, seed_db, get_db_connection
from rag import RAGConfig, RAGPipeline

app = Flask(__name__)

# Initialize database and RAG pipeline on startup
with app.app_context():
    init_db()
    seed_db()
    RAGConfig.ensure_directories()
    # Initialize RAG Pipeline instance
    rag_pipeline = RAGPipeline.get_instance()

# -------------------------------------------------------------
# 1. MAIN PAGE ROUTE
# -------------------------------------------------------------
@app.route('/')
def index():
    return render_template('index.html')

# -------------------------------------------------------------
# 2. CATALOG & PACKAGES API
# -------------------------------------------------------------
@app.route('/api/tests', methods=['GET'])
def get_tests():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM tests")
    tests_rows = cursor.fetchall()

    tests_list = []
    for t in tests_rows:
        test_id = t["test_id"]
        cursor.execute("SELECT parameter_name, unit_of_measure, min_normal_range, max_normal_range FROM test_parameters WHERE test_id = ?", (test_id,))
        params = [dict(row) for row in cursor.fetchall()]

        tests_list.append({
            "id": t["test_id"],
            "name": t["test_name"],
            "category": t["category"],
            "price": t["price"],
            "originalPrice": t["original_price"],
            "fasting": t["fasting_requirement"],
            "tat": t["turnaround_time"],
            "description": t["description"],
            "params": params
        })
    conn.close()
    return jsonify({"status": "success", "data": tests_list})

@app.route('/api/packages', methods=['GET'])
def get_packages():
    packages = [
        {
            "id": "PKG01",
            "title": "Executive Comprehensive Health Check",
            "category": "Wellness Packages",
            "price": 89.00,
            "originalPrice": 160.00,
            "discount": "45% OFF",
            "highlight": True,
            "testsCount": "72 Parameters",
            "features": [
                "Complete Blood Count (24 params)",
                "Liver Function Panel (11 params)",
                "Kidney Function Panel (7 params)",
                "Lipid Profile for Heart Health",
                "Fasting Blood Sugar & HbA1c",
                "Free Home Phlebotomy Visit"
            ],
            "testIds": ["T01", "T02", "T04", "T05", "T06"]
        },
        {
            "id": "PKG02",
            "title": "Advanced Thyroid & Hormone Care",
            "category": "Thyroid & Hormones",
            "price": 65.00,
            "originalPrice": 110.00,
            "discount": "40% OFF",
            "highlight": False,
            "testsCount": "18 Parameters",
            "features": [
                "Total T3, Total T4, Ultrasensitive TSH",
                "Anti-TPO Antibodies Screening",
                "Complete Hemogram CBC",
                "Same-day Digital PDF Report"
            ],
            "testIds": ["T01", "T03"]
        },
        {
            "id": "PKG03",
            "title": "Vitality Vitamin & Bone Health",
            "category": "Biochemistry",
            "price": 75.00,
            "originalPrice": 135.00,
            "discount": "44% OFF",
            "highlight": False,
            "testsCount": "14 Parameters",
            "features": [
                "Vitamin D (25-OH Total)",
                "Vitamin B12 (Cyanocobalamin)",
                "Serum Calcium & Phosphorus",
                "Alkaline Phosphatase (ALP)",
                "Doctor e-Consultation Included"
            ],
            "testIds": ["T07", "T08"]
        }
    ]
    return jsonify({"status": "success", "data": packages})

# -------------------------------------------------------------
# 3. APPOINTMENT BOOKING API
# -------------------------------------------------------------
@app.route('/api/bookings', methods=['POST'])
def create_booking():
    data = request.get_json()
    if not data:
        return jsonify({"status": "error", "message": "Invalid request payload"}), 400

    patient_name = data.get("patientName")
    age = data.get("age")
    gender = data.get("gender")
    phone = data.get("phone")
    email = data.get("email")
    collection_type = data.get("collectionType", "Home Collection")
    address = data.get("address", "Main Laboratory Clinic")
    appointment_date = data.get("date")
    time_slot = data.get("slot")
    doctor_name = data.get("doctor") or "Self Referral"
    selected_test_ids = data.get("testIds", [])

    if not selected_test_ids:
        return jsonify({"status": "error", "message": "Please select at least one diagnostic test."}), 400

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('''
    INSERT INTO patients (full_name, age, gender, phone, email, address)
    VALUES (?, ?, ?, ?, ?, ?);
    ''', (patient_name, age, gender, phone, email, address))
    patient_id = cursor.lastrowid

    placeholders = ','.join('?' for _ in selected_test_ids)
    cursor.execute(f"SELECT test_id, test_name, price FROM tests WHERE test_id IN ({placeholders})", selected_test_ids)
    tests_found = cursor.fetchall()
    total_amount = sum(t["price"] for t in tests_found)

    booking_id = f"APX-{random.randint(1000, 9999)}"

    cursor.execute('''
    INSERT INTO bookings (booking_id, patient_id, doctor_name, collection_type, appointment_date, time_slot, pickup_address, overall_status, status_step, total_amount, notes, verified_by)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
    ''', (booking_id, patient_id, doctor_name, collection_type, appointment_date, time_slot, address, "Booking Confirmed", 1, total_amount, "Appointment confirmed. Phlebotomist scheduled.", "Pending Specimen Collection"))

    for t in tests_found:
        cursor.execute('''
        INSERT INTO booking_tests (booking_id, test_id, price)
        VALUES (?, ?, ?);
        ''', (booking_id, t["test_id"], t["price"]))

    conn.commit()
    conn.close()

    return jsonify({
        "status": "success",
        "message": "Appointment booked successfully",
        "bookingId": booking_id,
        "totalAmount": total_amount
    }), 201

# -------------------------------------------------------------
# 4. SAMPLE TRACKING API
# -------------------------------------------------------------
@app.route('/api/track/<booking_id>', methods=['GET'])
def track_sample(booking_id):
    booking_id = booking_id.strip().upper()
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('''
    SELECT b.booking_id, b.collection_type, b.appointment_date, b.time_slot, b.overall_status, b.status_step, b.total_amount, b.notes, b.verified_by,
           p.full_name, p.age, p.gender, p.phone, p.email, p.address
    FROM bookings b
    JOIN patients p ON b.patient_id = p.patient_id
    WHERE b.booking_id = ?;
    ''', (booking_id,))
    row = cursor.fetchone()

    if not row:
        conn.close()
        return jsonify({"status": "error", "message": f"No sample found with Booking ID {booking_id}"}), 404

    cursor.execute('''
    SELECT t.test_name, bt.price
    FROM booking_tests bt
    JOIN tests t ON bt.test_id = t.test_id
    WHERE bt.booking_id = ?;
    ''', (booking_id,))
    tests = [t["test_name"] for t in cursor.fetchall()]

    conn.close()

    return jsonify({
        "status": "success",
        "data": {
            "bookingId": row["booking_id"],
            "patientName": row["full_name"],
            "age": row["age"],
            "gender": row["gender"],
            "phone": row["phone"],
            "email": row["email"],
            "collectionType": row["collection_type"],
            "address": row["address"],
            "date": row["appointment_date"],
            "slot": row["time_slot"],
            "statusStep": row["status_step"],
            "statusText": row["overall_status"],
            "totalAmount": row["total_amount"],
            "verifiedBy": row["verified_by"],
            "notes": row["notes"],
            "tests": tests
        }
    })

# -------------------------------------------------------------
# 5. CLINICAL REPORT API
# -------------------------------------------------------------
@app.route('/api/reports/<booking_id>', methods=['GET'])
def get_report(booking_id):
    booking_id = booking_id.strip().upper()
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('''
    SELECT b.booking_id, b.doctor_name, b.collection_type, b.appointment_date, b.time_slot, b.overall_status, b.status_step, b.notes, b.verified_by,
           p.full_name, p.age, p.gender
    FROM bookings b
    JOIN patients p ON b.patient_id = p.patient_id
    WHERE b.booking_id = ?;
    ''', (booking_id,))
    booking = cursor.fetchone()

    if not booking:
        conn.close()
        return jsonify({"status": "error", "message": f"Report not found for ID {booking_id}"}), 404

    cursor.execute('''
    SELECT t.test_name
    FROM booking_tests bt
    JOIN tests t ON bt.test_id = t.test_id
    WHERE bt.booking_id = ?;
    ''', (booking_id,))
    test_names = [t["test_name"] for t in cursor.fetchall()]

    cursor.execute('''
    SELECT parameter_name, observed_value, unit, min_range, max_range, flag_status
    FROM test_results
    WHERE booking_id = ?;
    ''', (booking_id,))
    results = [dict(r) for r in cursor.fetchall()]

    conn.close()

    return jsonify({
        "status": "success",
        "data": {
            "bookingId": booking["booking_id"],
            "patientName": booking["full_name"],
            "age": booking["age"],
            "gender": booking["gender"],
            "doctor": booking["doctor_name"],
            "collectionDate": f"{booking['appointment_date']} {booking['time_slot']}",
            "statusStep": booking["status_step"],
            "statusText": booking["overall_status"],
            "verifiedBy": booking["verified_by"],
            "notes": booking["notes"],
            "tests": test_names,
            "parameters": results
        }
    })

# -------------------------------------------------------------
# 6. LAB STAFF & LIS WORKLIST API
# -------------------------------------------------------------
@app.route('/api/lis/worklist', methods=['GET'])
def get_worklist():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('''
    SELECT b.booking_id, b.collection_type, b.appointment_date, b.time_slot, b.overall_status, b.status_step, b.total_amount, b.created_at,
           p.full_name, p.age, p.gender, p.phone
    FROM bookings b
    JOIN patients p ON b.patient_id = p.patient_id
    ORDER BY b.created_at DESC;
    ''')
    rows = cursor.fetchall()

    worklist = []
    for r in rows:
        b_id = r["booking_id"]
        cursor.execute('''
        SELECT t.test_name FROM booking_tests bt
        JOIN tests t ON bt.test_id = t.test_id
        WHERE bt.booking_id = ?;
        ''', (b_id,))
        tests = [t["test_name"] for t in cursor.fetchall()]

        worklist.append({
            "bookingId": r["booking_id"],
            "patientName": r["full_name"],
            "age": r["age"],
            "gender": r["gender"],
            "phone": r["phone"],
            "collectionType": r["collection_type"],
            "date": r["appointment_date"],
            "slot": r["time_slot"],
            "statusStep": r["status_step"],
            "statusText": r["overall_status"],
            "totalAmount": r["total_amount"],
            "createdDate": r["created_at"],
            "tests": tests
        })

    conn.close()
    return jsonify({"status": "success", "data": worklist})

@app.route('/api/lis/advance/<booking_id>', methods=['POST'])
def advance_stage(booking_id):
    booking_id = booking_id.strip().upper()
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT status_step FROM bookings WHERE booking_id = ?", (booking_id,))
    row = cursor.fetchone()
    if not row:
        conn.close()
        return jsonify({"status": "error", "message": "Booking not found"}), 404

    current_step = row["status_step"]
    stages = {
        1: (2, "Sample Collected", "Phlebotomy dispatch in transit."),
        2: (3, "Received in Lab", "Sample logged, centrifuged and queued."),
        3: (4, "Analysis / Testing", "Automated spectrophotometry and flow cytometry running."),
        4: (5, "Doctor Verified", "MD Pathologist evaluated and certified values."),
        5: (6, "Report Ready", "Report published with cryptographic QR verification.")
    }

    if current_step < 6:
        next_step, status_text, notes = stages.get(current_step, (current_step, "Completed", "Done"))
        verified_by = "Dr. Marcus Vance, MD, FRCPath" if next_step >= 5 else "Lab Automation System"

        cursor.execute('''
        UPDATE bookings
        SET status_step = ?, overall_status = ?, notes = ?, verified_by = ?
        WHERE booking_id = ?;
        ''', (next_step, status_text, notes, verified_by, booking_id))

        if next_step == 6:
            cursor.execute("SELECT COUNT(*) FROM test_results WHERE booking_id = ?", (booking_id,))
            if cursor.fetchone()[0] == 0:
                sample_results = [
                    (booking_id, "Hemoglobin (Hb)", "14.1", "g/dL", 12.0, 15.5, "Normal"),
                    (booking_id, "Total Leucocyte Count (WBC)", "6,900", "/µL", 4000.0, 11000.0, "Normal"),
                    (booking_id, "Platelet Count", "3.1", "Lakh/cumm", 1.5, 4.5, "Normal"),
                    (booking_id, "Fasting Blood Glucose", "92", "mg/dL", 70.0, 99.0, "Normal"),
                    (booking_id, "Total Cholesterol", "182", "mg/dL", 125.0, 200.0, "Normal")
                ]
                cursor.executemany('''
                INSERT INTO test_results (booking_id, parameter_name, observed_value, unit, min_range, max_range, flag_status)
                VALUES (?, ?, ?, ?, ?, ?, ?);
                ''', sample_results)

        conn.commit()

    conn.close()
    return jsonify({"status": "success", "message": f"{booking_id} advanced successfully"})

@app.route('/api/lis/reset', methods=['POST'])
def reset_database():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DROP TABLE IF EXISTS test_results;")
    cursor.execute("DROP TABLE IF EXISTS booking_tests;")
    cursor.execute("DROP TABLE IF EXISTS bookings;")
    cursor.execute("DROP TABLE IF EXISTS test_parameters;")
    cursor.execute("DROP TABLE IF EXISTS tests;")
    cursor.execute("DROP TABLE IF EXISTS doctors;")
    cursor.execute("DROP TABLE IF EXISTS patients;")
    conn.commit()
    conn.close()

    init_db()
    seed_db()
    return jsonify({"status": "success", "message": "Database reset to initial demo dataset"})

# -------------------------------------------------------------
# 7. AI PATHOLOGY ASSISTANT & RAG LLM ENDPOINTS
# -------------------------------------------------------------
@app.route('/api/ai/chat', methods=['POST'])
def ai_chat():
    """
    RAG Query Endpoint:
    Accepts user question + optional conversation history.
    Retrieves vector chunks from FAISS and generates response via OpenRouter LLM.
    """
    data = request.get_json()
    if not data or "message" not in data:
        return jsonify({"status": "error", "message": "Missing 'message' in request body"}), 400

    user_query = data.get("message", "").strip()
    chat_history = data.get("history", [])

    if not user_query:
        return jsonify({"status": "error", "message": "Query message cannot be empty"}), 400

    rag = RAGPipeline.get_instance()
    response = rag.query(user_query, chat_history=chat_history)

    return jsonify({"status": "success", "data": response})

@app.route('/api/ai/upload', methods=['POST'])
def ai_upload():
    """
    Upload & Index Pathology Document (PDF, TXT, MD):
    Saves file to uploads/ directory, extracts text, generates chunks, and updates FAISS index.
    """
    if 'file' not in request.files:
        return jsonify({"status": "error", "message": "No file uploaded in request."}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({"status": "error", "message": "No file selected."}), 400

    filename = secure_filename(file.filename)
    ext = os.path.splitext(filename)[1].lower()

    if ext not in RAGConfig.ALLOWED_EXTENSIONS:
        return jsonify({
            "status": "error",
            "message": f"Unsupported file type '{ext}'. Allowed: {', '.join(RAGConfig.ALLOWED_EXTENSIONS)}"
        }), 400

    save_path = os.path.join(RAGConfig.UPLOADS_DIR, filename)
    file.save(save_path)

    rag = RAGPipeline.get_instance()
    try:
        index_result = rag.add_document(save_path)
        return jsonify({
            "status": "success",
            "message": f"Document '{filename}' successfully parsed and indexed into vector database.",
            "data": index_result
        })
    except Exception as e:
        return jsonify({"status": "error", "message": f"Failed to index document: {str(e)}"}), 500

@app.route('/api/ai/status', methods=['GET'])
def ai_status():
    """Returns status of RAG vector index, OpenRouter API connection, and knowledge base stats."""
    rag = RAGPipeline.get_instance()
    status_data = rag.get_status()
    return jsonify({"status": "success", "data": status_data})

@app.route('/api/ai/reindex', methods=['POST'])
def ai_reindex():
    """Rebuilds the entire FAISS vector database from documents/ and uploads/ folders."""
    rag = RAGPipeline.get_instance()
    res = rag.reindex_all_documents()
    return jsonify({"status": "success", "message": "Vector store reindexed successfully", "data": res})

if __name__ == '__main__':
    print("🚀 ApexPath Diagnostics Flask Server (with RAG & LLM) running on http://127.0.0.1:5000")
    app.run(debug=True, port=5000)
