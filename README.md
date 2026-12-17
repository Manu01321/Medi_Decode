# 🩺 MediDecode

**MediDecode** is an AI-powered healthcare web application built with **Streamlit** and **Google Gemini** multimodal models. It helps patients, caregivers, and clinicians decode handwritten or printed medical prescriptions and reports into structured, easy-to-understand insights—complete with multi-language support, PDF report export, and a context-aware AI medical chatbot.

---

## ✨ Key Features

- **🧬 Multimodal Prescription & Report Analyzer**
  - Supports **PDF** documents (text extraction via `pypdf`) and **Image** uploads (`PNG`, `JPG`, `JPEG` via `Pillow`).
  - Automatically discovers available Gemini models and falls back across `gemini-2.5-flash`, `gemini-2.0-flash`, `gemini-1.5-flash`, `gemini-1.5-pro`, and `gemini-2.5-pro` if a model hits quota or availability limits.
  - Generates structured reports organized into six clear sections:
    - **Medicines**
    - **Uses**
    - **Dosage**
    - **Side Effects**
    - **Warnings**
    - **Summary**
- **🎯 12 Tailored Explanation Styles**
  - `Standard`, `Simple`, `Detailed`, `Child`, `Adult`, `old age`, `Drug Interactions`, `Pediatric Focus`, `Geriatric Focus`, `Chronic Conditions`, `Pregnancy & Lactation`, and `Lifestyle & Wellness`.
- **🌐 13 Supported Languages**
  - `English`, `Hindi`, `Kannada`, `Tamil`, `Telugu`, `Bengali`, `Marathi`, `Gujarati`, `Punjabi`, `Malayalam`, `Odia`, `Assamese`, and `Maithili`.
- **💬 Context-Aware Medical Chatbot**
  - Ask follow-up questions about your analyzed prescription in simple, patient-friendly language (or ask general medical questions before uploading a document).
- **📄 Exportable Reports**
  - Download the structured AI analysis as a formatted PDF (`medical_report.pdf` via `reportlab`) or export saved entries from History as `.txt`.
- **🔐 User Accounts & Profiles**
  - Local SQLite-backed (`users.db`) registration, login, role selection (`Patient`, `Doctor`, `Student`, `Caregiver`), and editable profile with avatar upload.
  - Seamless login redirect that preserves pending prescription uploads and runs the analysis automatically after signing in.
- **📊 Dashboard, History & Privacy Settings**
  - View session analytics and activity charts on the **Dashboard**, search/filter past analyses in **History**, and toggle auto-saving or clear session data in **Settings**.

---

## 🛠️ Tech Stack

| Layer | Technology |
| --- | --- |
| **Web UI** | [Streamlit](https://streamlit.io/) + custom CSS theme (`utils/styles.py`, `.streamlit/config.toml`) |
| **AI / LLM** | Google Gemini API via `google-genai` |
| **PDF & Image Parsing** | `pypdf`, `Pillow` |
| **PDF Generation** | `reportlab` |
| **Database** | SQLite (`users.db`, auto-created locally) |
| **Data & Config** | `pandas`, `python-dotenv` |

---

## 📁 Project Structure

```text
Medi_Decode/
├── Home.py                  # Landing page, feature overview & navigation
├── requirements.txt         # Python dependencies
├── .gitignore               # Excludes .env, virtualenvs, __pycache__, and *.db
├── .streamlit/
│   └── config.toml          # Streamlit theme configuration
├── pages/
│   ├── 1_Analyzer.py        # Prescription upload, Gemini analysis, PDF export & chatbot
│   ├── 2_Settings.py        # Account summary, auto-save toggle & data clearing
│   ├── 3_Login.py           # Login, registration & profile management (SQLite)
│   ├── 5_History.py         # Searchable & filterable session report history
│   └── 6_Dashboard.py       # Usage metrics, charts & quick actions
└── utils/
    └── styles.py            # Shared CSS styling, sidebar navigation & footer
```

---

## 🚀 Getting Started

### 1. Clone the Repository

```bash
git clone https://github.com/Manu01321/Medi_Decode.git
cd Medi_Decode
```

### 2. Create and Activate a Virtual Environment

**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root and add your Google Gemini API key:

```env
GEMINI_API_KEY=your_gemini_api_key_here
```

> You can generate an API key from [Google AI Studio](https://aistudio.google.com/).

### 5. Run the Application

```bash
streamlit run Home.py
```

Open the local URL displayed in your terminal (typically `http://localhost:8501`).

---

## 📖 How to Use

1. **Open Home (`Home.py`)** and click **Start Analysis** (or select **Analyzer** from the sidebar).
2. **Upload a Prescription or Report** (`.pdf`, `.png`, `.jpg`, or `.jpeg`).
3. **Choose a Detail Level and Language**, then click **Analyze Now**.
4. **Sign in or Register** when prompted (an account is required to run an analysis; your uploaded file is preserved and analyzed automatically after login).
5. **Review, Chat, or Export**: Read the structured breakdown, download `medical_report.pdf`, or ask follow-up questions in the **Medi-Decode Chatbot**.

---

## ⚠️ Medical Disclaimer

MediDecode is intended for **informational and educational purposes only**. AI-generated summaries may contain inaccuracies or miss context from illegible or incomplete documents. Always consult a qualified physician, pharmacist, or licensed healthcare provider before making any medical decisions or changing prescribed treatments.
