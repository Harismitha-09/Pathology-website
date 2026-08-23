# 🧪 ApexPath Diagnostics - Pathology Laboratory Management System & AI Assistant (Flask + RAG + OpenRouter LLM)

A full-stack **Pathology Laboratory Management System and AI-Powered Clinical Information Assistant** built with **Python Flask**, **FAISS Vector Database**, **OpenRouter LLM**, and **SQLite**. The platform brings together patient management, diagnostic testing, laboratory bookings, sample tracking, test results, and AI-powered pathology information retrieval in one centralized application.


---

## 📌 STEP 1: Features & Functional Modules

The pathology lab system is architected around **4 Key Operational Modules** and **AI Knowledge Retrieval Services**:

```
+--------------------------------------------------------------------------------------------------+
|                            APEXPATH DIAGNOSTICS & RAG AI SYSTEM                                  |
+--------------------------------------------------------------------------------------------------+
| 1. PATIENT PORTAL    | 2. RAG AI ASSISTANT   | 3. LAB TECHNICIAN (LIS) | 4. PATHOLOGIST / MD     |
| - 500+ Test Directory| - OpenRouter LLM Chat | - Barcode Intake Queue  | - Analyzer Data Review  |
| - Online Booking     | - FAISS Vector Search | - Worklist Management   | - Abnormality Flags     |
| - Home Phlebotomy    | - Source Citations    | - Progress Stage Actions| - Digital Signatures    |
| - 6-Stage Tracking   | - PDF/TXT Doc Uploader| - Centrifuge / QC Checks| - Tamper-Proof QR Seals |
| - e-Report PDF & QR  | - Medical Disclaimers | - Auto-Result Generation| - Critical Alert Trigger|
+--------------------------------------------------------------------------------------------------+
```
## 🛠️ Technologies Used

* **Frontend:** HTML, CSS, JavaScript
* **Backend:** Python, Flask
* **Database:** SQLite
* **AI / RAG:** FAISS Vector Database, OpenRouter LLM
* **Document Processing:** PDF, TXT, Markdown, CSV
* **Version Control:** Git & GitHub


### 1. 🤖 AI Pathology Information Assistant (RAG + OpenRouter LLM)
* **Evidence-Grounded Answers**: Retrieves semantic document chunks from the local vector database to answer queries regarding Complete Blood Count (CBC), Lipid Profiles, Thyroid Panels, Liver/Kidney Function Tests, Fasting Guidelines, and Specimen Handling.
* **Source Citations & Relevance Scores**: Displays exact reference documents (e.g., `cbc_clinical_reference.txt`), chunk match percentages, and excerpt snippets below each answer.
* **Document Uploader & Real-Time Vector Indexing**: Allows uploading new clinical reference files (`.pdf`, `.txt`, `.md`, `.csv`) which are immediately extracted, chunked, and vectorized into the FAISS index.
* **OpenRouter LLM Integration**: Connects to leading LLM models via OpenRouter (e.g., `openai/gpt-4o-mini`, `meta-llama/llama-3.3-70b-instruct`, `google/gemini-2.0-flash-001`, `deepseek/deepseek-chat`).
* **Medical Safety & Disclaimers**: Explicitly disclaims that answers are for educational and laboratory reference only and do not constitute personal medical diagnosis.
* **Zero-Failure Fallback Engine**: If no API key is set or the network is offline, the assistant operates seamlessly using local vector retrieval and contextual synthesis.

### 2. 👤 Patient Portal Modules
* **Dynamic Diagnostic Catalog (`GET /api/tests`)**: Real-time searchable directory with test pricing, turnaround time (TAT), and fasting instructions.
* **Smart Appointment Booking (`POST /api/bookings`)**: Interactive multi-test selector for Home Phlebotomy or Lab Visits with automatic unique **Tracking ID** generation (`APX-####`).
* **Live 6-Stage Sample Tracker (`GET /api/track/<id>`)**: Visual timeline tracking specimens from *Booked ➔ Sample Collected ➔ Received in Lab ➔ Analysis / Testing ➔ Doctor Verified ➔ Report Ready*.
* **Digital Laboratory Report Viewer (`GET /api/reports/<id>`)**: Printable clinical report with observed patient values, reference intervals, and automatic **High/Low abnormality flags**.

### 3. 🔬 Lab Technician (LIS - Laboratory Information System)
* **Specimen Worklist Queue (`GET /api/lis/worklist`)**: Real-time management of active samples and collection modes.
* **Stage Progression (`POST /api/lis/advance/<id>`)**: Simulates moving samples from phlebotomy collection through automated analyzers to pathologist sign-off.

### 4. 🩺 Pathologist / Doctor Module
* **Clinical Review**: Cross-verify analyzer readings against biological reference ranges.
* **Digital Signature Authorization**: Certify diagnostic reports with cryptographic seals.

---

## 🗄️ STEP 2: Entity Relationship (ER) Diagram

```mermaid
erDiagram
    PATIENTS ||--o{ BOOKINGS : places
    PATIENTS {
        int patient_id PK
        string full_name
        int age
        string gender
        string phone
        string email
        string address
        datetime created_at
    }

    DOCTORS ||--o{ BOOKINGS : refers
    DOCTORS {
        int doctor_id PK
        string doctor_name
        string specialization
        string license_no
        string phone
        string clinic_name
    }

    BOOKINGS ||--|{ BOOKING_TESTS : contains
    BOOKINGS ||--o{ TEST_RESULTS : generates
    BOOKINGS {
        string booking_id PK
        int patient_id FK
        string doctor_name
        string collection_type
        date appointment_date
        string time_slot
        string pickup_address
        string overall_status
        int status_step
        decimal total_amount
        string notes
        string verified_by
        datetime created_at
    }

    TESTS ||--o{ BOOKING_TESTS : includes
    TESTS ||--|{ TEST_PARAMETERS : defines
    TESTS {
        string test_id PK
        string test_name
        string category
        decimal price
        decimal original_price
        string fasting_requirement
        string turnaround_time
        string description
    }

    TEST_PARAMETERS {
        int parameter_id PK
        string test_id FK
        string parameter_name
        string unit_of_measure
        decimal min_normal_range
        decimal max_normal_range
    }

    BOOKING_TESTS {
        int id PK
        string booking_id FK
        string test_id FK
        decimal price
    }

    TEST_RESULTS {
        int result_id PK
        string booking_id FK
        string parameter_name
        string observed_value
        string unit
        decimal min_range
        decimal max_range
        string flag_status
    }
```

---

## 🔄 STEP 3: Sequence Diagrams

### Sequence Diagram 1: AI Pathology Assistant (RAG + OpenRouter LLM Flow)

```mermaid
sequenceDiagram
    autonumber
    actor User as Patient / Clinician
    participant UI as Web Frontend (AI Chat)
    participant Flask as Flask Server (app.py)
    participant VectorDB as FAISS Vector Store
    participant OpenRouter as OpenRouter API (LLM)

    User->>UI: Types: "What does elevated eosinophils mean in CBC?"
    UI->>Flask: POST /api/ai/chat {"message": "...", "history": [...]}
    Flask->>VectorDB: search(query="elevated eosinophils in CBC", top_k=3)
    VectorDB->>VectorDB: Compute Cosine Similarity on 512-dim Dense Embeddings
    VectorDB-->>Flask: Return Top-3 Matching Chunks + Similarity Scores (e.g. 84%, 78%)
    
    alt OPENROUTER_API_KEY Configured
        Flask->>OpenRouter: POST /chat/completions (System Prompt + Medical Disclaimer + Context + Query)
        OpenRouter-->>Flask: 200 OK (Grounded Response with Markdown formatting)
    else API Key Missing / Fallback Mode
        Flask->>Flask: Synthesize structured RAG response directly from Top Chunks
    end

    Flask-->>UI: Return JSON { "answer": "...", "sources": [doc1, doc2], "model": "..." }
    UI->>User: Render Chat Bubble + Formatted Markdown + Source Citation Cards
```

---

### Sequence Diagram 2: Patient Online Test Booking & Phlebotomy Lifecycle

```mermaid
sequenceDiagram
    autonumber
    actor Patient
    participant UI as Frontend Web UI
    participant Flask as Flask Server (app.py)
    participant DB as SQLite (pathology.db)
    actor Phlebotomist
    participant LIS as Lab Staff Portal

    Patient->>UI: Selects tests (CBC, Lipid) & schedules Home Collection
    UI->>Flask: POST /api/bookings (Patient, TestIDs, Slot, Address)
    Flask->>DB: INSERT into PATIENTS, BOOKINGS, BOOKING_TESTS
    Flask-->>UI: 201 Created + Barcode Token (e.g. APX-9101)
    UI-->>Patient: Display Booking Receipt & Live 6-Stage Tracker

    Phlebotomist->>Patient: Collects blood in Lavender (EDTA) & Gold (SST) tubes
    Phlebotomist->>Flask: POST /api/lis/advance/APX-9101 (Status -> Sample Collected)
    LIS->>Flask: POST /api/lis/advance/APX-9101 (Status -> Received in Lab)
    LIS->>Flask: POST /api/lis/advance/APX-9101 (Status -> Analysis / Testing)
    LIS->>Flask: POST /api/lis/advance/APX-9101 (Status -> Doctor Verified)
    LIS->>Flask: POST /api/lis/advance/APX-9101 (Status -> Report Ready)
    Patient->>Flask: GET /api/reports/APX-9101 -> Download Official Signed PDF
```

---

## 📂 Project Directory Structure

```
Website of Pathology/
│
├── app.py                          # Main Flask Application Server & REST API endpoints
├── database.py                     # SQLite Schema Initializer & Data Auto-Seeder
├── pathology.db                    # SQLite Database File
├── requirements.txt                # Python dependencies (Flask, FAISS, OpenRouter, PyPDF)
├── .env.example                    # Environment template for API Keys & LLM configuration
│
├── rag/                            # Modular RAG & LLM Engine
│   ├── __init__.py                 # Package exports
│   ├── config.py                   # Environment & Path configuration
│   ├── document_processor.py       # PDF/TXT/MD text extractor & chunker
│   ├── vector_store.py             # FAISS Vector Database & similarity engine
│   ├── llm_service.py              # OpenRouter API client & prompt assembler
│   └── rag_pipeline.py             # End-to-end RAG orchestrator
│
├── documents/                      # Pre-seeded clinical pathology knowledge base
│   ├── cbc_clinical_reference.txt
│   ├── lipid_panel_and_cardiac_risk.txt
│   ├── thyroid_and_endocrine_guide.txt
│   ├── liver_and_kidney_function_guide.txt
│   └── phlebotomy_and_specimen_handling.txt
│
├── uploads/                        # User-uploaded pathology files (.pdf, .txt, .md)
│
├── templates/
│   └── index.html                  # Flask Jinja2 Template (Portal + AI Assistant)
│
└── static/
    ├── css/
    │   └── styles.css              # Medical UI, Glassmorphic Chat, Print CSS
    └── js/
        └── app.js                  # Frontend Client for REST API & AI Assistant
```

---

## ⚙️ Configuration & API Key Setup

### 1. Create your `.env` file
Copy the `.env.example` file to create your active `.env`:
```bash
cp .env.example .env
```
*(On Windows PowerShell, use `Copy-Item .env.example .env`)*

### 2. Configure OpenRouter API Key
Open `.env` and enter your OpenRouter key:
```ini
OPENROUTER_API_KEY=sk-or-v1-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
OPENROUTER_MODEL=openai/gpt-4o-mini
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
CHUNK_SIZE=550
CHUNK_OVERLAP=80
TOP_K=3
```

> **Note on Supported OpenRouter Models**: You can change `OPENROUTER_MODEL` to any model on OpenRouter:
> - `openai/gpt-4o-mini` (Fast & highly cost-effective)
> - `meta-llama/llama-3.3-70b-instruct`
> - `google/gemini-2.0-flash-001`
> - `anthropic/claude-3.5-haiku`
> - `deepseek/deepseek-chat`

---

## 🚀 How to Run the Application

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Start the Flask Server
```bash
python app.py
```

### 3. Open in Browser
Visit:
```
http://127.0.0.1:5000/
```

---

## 🧪 Testing the RAG AI Assistant & Pathology Features

1. **AI Chatbot**:
   * Click **AI Assistant** in the top navigation menu.
   * Click any suggested topic or ask questions like:
     * *"What does elevated eosinophils indicate in a CBC?"*
     * *"What is the difference between AST and ALT in Liver Function Tests?"*
     * *"What are the fasting requirements for a Lipid Profile?"*
   * Observe the response formatted with Markdown and the **Retrieved Source Documents** citations cards showing document names and similarity percentages.

2. **Upload New Pathology Documents**:
   * On the AI Assistant page, locate the **Upload Pathology Document** box on the right.
   * Upload any clinical PDF, TXT, or MD guideline.
   * Click **"Parse & Index into Vector Store"** to immediately add it to the FAISS vector database.

3. **Online Test Booking & Tracking**:
   * Go to **Book Test** ➔ Select tests (e.g. CBC, Thyroid) ➔ Confirm appointment to receive an ID (`APX-####`).
   * Go to **Track Sample** ➔ Enter `APX-9101` or your generated ID to see the live 6-stage sample progress.

4. **LIS Staff Simulation**:
   * Open **Lab Staff Portal** ➔ Click **"Advance Stage"** on pending samples to move them to *"Report Ready"*.

5. **Download & Print Official Report**:
   * Go to **Download Reports** ➔ Inspect verified parameters with **High/Low abnormality flags** ➔ Click **"Print Official Report (PDF)"**.
---

## 🔮 Future Enhancements

* Secure user authentication and role-based access
* Online payment integration
* Advanced laboratory analytics dashboard
* Automated email and SMS notifications
* Cloud deployment
* Enhanced AI-assisted pathology report analysis
* Mobile-friendly patient and laboratory staff applications
