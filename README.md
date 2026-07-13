# Freight Invoice Audit Agent

An AI-powered Freight Invoice Audit System that automates the validation of freight invoices against transportation contracts and shipment records using Large Language Models (LLMs), Retrieval-Augmented Generation (RAG), and rule-based auditing.

## Features

- Upload Contract, Invoice, and Shipment PDFs
- AI-based information extraction from documents
- Contract-aware freight invoice auditing
- Rule-based validation engine
- RAG using FAISS for contract retrieval
- AI-generated audit explanations
- Automatic PDF audit report generation
- Dashboard with audit statistics
- Audit history tracking
- Responsive web interface using HTML, CSS, and JavaScript

---

## Tech Stack

### Backend
- FastAPI
- Python
- SQLAlchemy
- SQLite

### AI & LLM
- LangChain
- Ollama
- Qwen
- FAISS (Vector Database)

### PDF Processing
- PyMuPDF
- ReportLab

### Frontend
- HTML
- CSS
- JavaScript

---

## Project Structure

```text
freight-invoice-audit-agent/
│
├── backend/
│   ├── audit/
│   ├── database/
│   ├── llms/
│   ├── parser/
│   ├── rag/
│   ├── report/
│   └── routes/
│
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── app.js
│
├── app.py
├── requirements.txt
└── README.md
```

---

## Workflow

1. Upload Contract PDF
2. Upload Invoice PDF
3. Upload Shipment PDF
4. Extract structured information using LLM
5. Store contract embeddings in FAISS
6. Run audit validation rules
7. Generate AI explanations
8. Generate PDF audit report
9. Display dashboard and audit history

---

## Audit Rules

- Weight Validation
- Transportation Charge Validation
- Fuel Surcharge Validation
- GST Validation
- Carrier Validation
- Origin & Destination Validation
- Minimum Charge Validation
- Duplicate Invoice Validation
- Late Delivery Penalty Validation

---

## Installation

Clone the repository

```bash
git clone https://github.com/Ayan-cyber-crypto/freight-invoice-audit-agent.git
```

Move into the project

```bash
cd freight-invoice-audit-agent
```

Create virtual environment

```bash
python -m venv myenv
```

Activate virtual environment

Windows

```bash
myenv\Scripts\activate
```

Install dependencies

```bash
pip install -r requirements.txt
```

---

## Run Ollama

Start Ollama

```bash
ollama serve
```

Pull the Qwen model

```bash
ollama pull qwen2.5:7b
```

---

## Run the Project

Start FastAPI

```bash
uvicorn app:app --reload
```

Open in browser

```
http://127.0.0.1:8000
```

---

## Sample Output

The system generates:

- AI audit results
- Pass/Fail status
- Detailed validation messages
- AI-generated explanations
- Downloadable PDF audit report
- Dashboard statistics
- Audit history

---

## Future Improvements

- Multi-user authentication
- Cloud deployment
- Docker support
- OCR support for scanned PDFs
- Multi-contract retrieval
- Email notifications
- Interactive analytics dashboard
- Role-based access control

---

## Author

**Ayan Bera**

B.Tech Computer Science Engineering

AI & Machine Learning Enthusiast

GitHub: https://github.com/Ayan-cyber-crypto
