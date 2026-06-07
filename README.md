# 🏥 Healthcare AI Co-Pilot

> **Industry-grade clinical AI assistant** combining
> Llama 3 8B, RAG, FDA drug data, SNOMED CT, ICD-10,
> FHIR R4, RBAC, HITL approval, and full audit logging.

![Python](https://img.shields.io/badge/Python-3.12-blue)
![Llama3](https://img.shields.io/badge/LLM-Llama_3_8B-purple)
![FHIR](https://img.shields.io/badge/FHIR-R4-green)
![ICD10](https://img.shields.io/badge/ICD--10-CM_2024-orange)
![SNOMED](https://img.shields.io/badge/SNOMED-CT_Live-red)
![FDA](https://img.shields.io/badge/OpenFDA-API-blue)
![Status](https://img.shields.io/badge/Status-Complete-brightgreen)

---

## 📋 Table of Contents
1. [Overview](#overview)
2. [Features](#features)
3. [Architecture](#architecture)
4. [Tech Stack](#tech-stack)
5. [Installation](#installation)
6. [Usage](#usage)
7. [API Reference](#api-reference)
8. [Test Results](#test-results)
9. [Limitations & Production Path](#limitations)
10. [Project Structure](#project-structure)

---

## Overview

The **Healthcare AI Co-Pilot** is a clinical decision
support system designed to reduce physician administrative
burden — often called "pajama time" — by automating
documentation, coding, and information retrieval.

### Problem Statement
Physicians spend 2+ hours/day on administrative tasks,
leading to burnout and reduced patient care quality.

### Solution
An AI-powered Co-Pilot that automates:
- Clinical documentation (SOAP notes, Discharge summaries)
- Medical coding (ICD-10-CM + SNOMED CT suggestions)
- Drug interaction checking (OpenFDA API)
- Risk stratification (12 clinical rules)
- Conversational patient Q&A (RAG pipeline)

### Key Results
| Patient  | Risk Level | Score | Conditions | Medications |
|----------|-----------|-------|------------|-------------|
| Kia427   | 🔴 CRITICAL | 17  | 24         | 5           |
| Debby656 | 🔴 CRITICAL | 26  | 24         | 13          |
| Preston275| 🔴 CRITICAL| 18  | 22         | 9           |
| Carlos172| 🔴 CRITICAL | 18  | 23         | 3           |

---

## Features

### Clinical Features
| Feature | Description | Standard |
|---------|-------------|---------|
| Clinical Q&A | RAG-powered answers from patient records | Llama 3 + ChromaDB |
| Discharge Summary | Automated structured summaries | ICD-10-CM + SNOMED |
| SOAP Notes | S/O/A/P clinical notes | Clinical standard |
| Medical Coding Agent | Auto-suggest codes from conditions | ICD-10-CM 2024 |
| Risk Assessment | 12 clinical risk rules | Custom rules engine |
| Drug Interactions | Real FDA interaction checking | OpenFDA API |
| Lab Results | Temporally sorted observations | FHIR Observation |

### Technical Features
| Feature | Description | Standard |
|---------|-------------|---------|
| RBAC | 4 roles, 11 permissions | Doctor/Nurse/Admin/Viewer |
| HITL Approval | Clinician review before save | Approve/Reject workflow |
| PHI De-identification | Name masking in LLM prompts | [PATIENT] replacement |
| Audit Log | Timestamped CSV action trail | HIPAA-ready |
| SNOMED CT | Live terminology search | Snowstorm API |
| FHIR R4 | HL7 FHIR sandbox integration | HAPI FHIR server |

---

## Architecture

### System Overview
```
┌─────────────────────────────────────────────────────────┐
│                   PRESENTATION LAYER                     │
│         Streamlit UI (Microsoft Copilot style)           │
│              9 workflow tabs · RBAC-aware                │
└──────────────────────┬──────────────────────────────────┘
                       │ HTTP
┌──────────────────────▼──────────────────────────────────┐
│                    FLASK API v2.4                        │
│              18 REST endpoints · Port 5000               │
│   RBAC middleware · Audit logging · PHI masking          │
└────┬──────────┬──────────┬───────────┬──────────────────┘
     │          │          │           │
┌────▼───┐ ┌───▼────┐ ┌───▼───┐ ┌────▼─────┐
│Llama 3 │ │ChromoDB│ │SNOMED │ │ OpenFDA  │
│  8B    │ │  RAG   │ │  CT   │ │   API    │
│(Local) │ │Vector  │ │Live   │ │Drug      │
│        │ │Search  │ │Server │ │Labels    │
└────────┘ └────────┘ └───────┘ └──────────┘
     │                    │           │
┌────▼────────────────────▼───────────▼──────────────────┐
│                    DATA LAYER                           │
│  113 Synthea FHIR patients (.pkl)                       │
│  ICD-10-CM 2024 index · HAPI FHIR R4 sandbox            │
│  Audit log (CSV) · Reports (Drive) · Pending (Drive)    │
└────────────────────────────────────────────────────────┘
```

### RBAC Permissions Matrix
```
Permission            Doctor  Nurse  Admin  Viewer
──────────────────────────────────────────────────
records:read            ✅      ✅     ✅      ✅
labs:read               ✅      ✅     ❌      ✅
llm:use                 ✅      ✅     ❌      ❌
coding:search           ✅      ✅     ❌      ❌
fhir:read               ✅      ✅     ❌      ❌
soap:generate           ✅      ❌     ❌      ❌
discharge:generate      ✅      ❌     ❌      ❌
discharge:approve       ✅      ❌     ❌      ❌
audit:read              ✅      ❌     ✅      ❌
audit:export            ✅      ❌     ✅      ❌
records:write           ✅      ❌     ❌      ❌
```

### HITL Workflow
```
Clinician           System              Drive
    │                  │                 │
    ├─ Generate ──────►│                 │
    │                  ├─ Save ─────────►│ /pending/
    │◄─ Show Draft ────┤                 │
    │                  │                 │
    ├─ Review ─────────┤                 │
    │                  │                 │
    ├─ Approve ────────►                 │
    │                  ├─ Move ─────────►│ /reports/
    │                  ├─ Add stamp ─────►│
    │                  ├─ Log action ────►│ audit.csv
    │◄─ Confirmed ─────┤                 │
```

### Medical Coding Agent
```
Patient Conditions Text
        │
        ▼
┌──────────────────┐    ┌─────────────────────┐
│  ICD-10 Index    │    │  SNOMED CT Search   │
│  30+ keywords    │    │  Snowstorm Live API  │
│  ICD-10-CM 2024  │    │  531k+ concepts      │
└────────┬─────────┘    └──────────┬──────────┘
         │                         │
         ▼                         ▼
┌────────────────────────────────────────────┐
│         Coding Suggestions                 │
│  ICD-10: E11.9, I10, N18.3, F41...        │
│  SNOMED: 44054006, 38341003, 709044004...  │
└────────────────────────────────────────────┘
```

---

## Tech Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| LLM | Llama 3 8B Instruct | Clinical Q&A inference |
| Vector DB | ChromaDB | RAG document retrieval |
| Framework | Flask + Streamlit | API + UI |
| Drug API | OpenFDA (fda.gov) | Drug interaction labels |
| Terminology | SNOMED CT / Snowstorm | Clinical coding |
| Coding | ICD-10-CM 2024 | Diagnosis coding |
| FHIR | HAPI FHIR R4 | EHR interoperability |
| Data | Synthea 113 patients | Synthetic FHIR records |
| Tunnel | ngrok | Demo access (not production) |
| Storage | Google Drive | Reports + audit logs |
| Runtime | Google Colab (A100) | GPU inference |

---

## Installation

### Prerequisites
- Google Colab (GPU recommended: A100/V100)
- Google Drive mounted
- Hugging Face account (for Llama 3 access)
- ngrok account (free tier)

### Setup
```bash
# Cell 0: Mount Drive
from google.colab import drive
drive.mount('/content/drive')

# Cell 1: Install packages
pip install transformers torch flask streamlit
pip install pyngrok chromadb langchain
pip install requests pandas

# Cell 3: HF Login
from huggingface_hub import login
login(token="YOUR_HF_TOKEN")

# Cell 4: Load Llama 3
# (~10 minutes, loads 12.8GB model)
```

### Run
```bash
# Day 8 Cell 1: One-click startup
# Day 24 Cell 1: Launch Flask API (Port 5000)
# Day 24 Cell 2: Write app.py
# Day 24 Cell 3: Launch Streamlit + ngrok
```

---

## Usage

### Role Selection
Select your clinical role in the sidebar:
- **👨‍⚕️ Doctor** — Full access (generate, approve, Q&A)
- **👩‍⚕️ Nurse** — Q&A + SNOMED search only
- **👤 Admin** — Audit log access only
- **👁️ Viewer** — Read-only access

### Workflow
1. Select role → Load patient
2. Clinical Q&A → Ask about conditions/meds/labs
3. Medical Coding → Get ICD-10 + SNOMED suggestions
4. Generate SOAP/Discharge → Review → Approve/Reject
5. SNOMED Search → Find clinical terminology
6. FHIR R4 → Explore EHR integration demo
7. Audit Log → Review all actions taken

---

## API Reference

### Core Endpoints
| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | /health | None | System status |
| GET | /roles | None | RBAC role list |
| POST | /patient_summary | records:read | Patient overview |
| POST | /qa | llm:use | Clinical Q&A (LLM) |
| POST | /discharge_summary | discharge:generate | Generate summary |
| POST | /discharge_summary/approve | discharge:approve | HITL approve/reject |
| POST | /soap_note | soap:generate | Generate SOAP note |
| POST | /drug_interactions | records:read | FDA drug check |
| POST | /risk_assessment | records:read | Risk scoring |
| POST | /medical_coding | coding:search | ICD-10 + SNOMED |
| POST | /icd10/suggest | coding:search | ICD-10 suggestions |
| POST | /snomed/search | coding:search | SNOMED CT search |
| GET | /fhir/status | fhir:read | FHIR server status |
| POST | /fhir/patients | fhir:read | FHIR patient search |
| GET | /audit_log | audit:read | Action history |
| GET | /audit_log/export | audit:export | CSV download |
| GET | /patient_list | None | All 113 patients |
| POST | /find_patient | None | Name search |

### Example Request
```python
import requests

# Clinical Q&A
response = requests.post(
    "http://localhost:5000/qa",
    json={
        "question"  : "What conditions does this patient have?",
        "patient_id": "PATIENT_ID_HERE",
        "role"      : "doctor"
    }
)
data = response.json()
print(data["answer"])
print(f"Confidence: {data['confidence_score']}")
print(f"PHI masked: {data['phi_protected']}")
```

---

## Test Results

### Day 25 Integration Test — All PASS
```
✅ Health Check      → API v2.4, 9 features active
✅ RBAC              → 8/8 permission rules correct
✅ Patient Risk      → 4/4 patients CRITICAL
✅ Drug Interactions → OpenFDA API verified
✅ Medical Coding    → ICD-10:15-20 + SNOMED:10
✅ SNOMED CT         → Live Snowstorm, valid codes
✅ FHIR R4           → Online, patient search
✅ ICD-10            → 4/4 terms correctly mapped
✅ HITL Workflow     → Generate→Approve→Save
✅ PHI + Audit       → 73 entries, 88% confidence
```

### Accuracy Metrics
| Patient | Confidence | Risk Score | ICD-10 Codes |
|---------|-----------|------------|--------------|
| Kia427  | 88% | 17 (CRITICAL) | 20 |
| Debby656| 97% | 26 (CRITICAL) | 20 |
| Preston275| 92%| 18 (CRITICAL)| 17 |
| Carlos172| 83% | 18 (CRITICAL) | 15 |
| **Average** | **90%** | | |

---

## Limitations

### Current (Demo) vs Production Path

| Current Implementation | Production Path |
|----------------------|-----------------|
| ngrok tunnel | Azure APIM + VPC |
| Synthea .pkl files | Live FHIR R4 EHR |
| Simulated RBAC | SMART on FHIR OAuth2 |
| CSV audit log | Apache Kafka + PostgreSQL |
| Keyword risk rules | SNOMED CT / OMOP CDM |
| Single agent | Multi-agent maker-checker |
| Local Google Colab | HIPAA-eligible cloud |
| No encryption | TLS 1.3 + AES-256 |
| Demo auth | Keycloak IAM |

### Known Issues
- SNOMED Snowstorm server occasionally returns
  inactive concepts (filtered by conceptId < 900000000)
- LLM inference ~2min per query (GPU dependent)
- ngrok URL changes each session

---

## Project Structure
```
healthcare_copilot/
├── app.py                  # Streamlit UI (62.8 KB)
├── audit_log.csv           # Action audit trail
├── all_patients_v2.pkl     # 113 Synthea patients
├── pending/                # Documents awaiting approval
│   └── {patient}_soap_{date}.txt
│   └── {patient}_discharge_{date}.txt
└── reports/                # Approved documents
    └── {patient}_discharge_{date}.txt
    └── {patient}_soap_{date}.txt
```

### Flask API Cells (Google Colab)
```
Day 24 Cell 1  → Flask API v2.4 (complete)
Day 24 Cell 2  → app.py writer
Day 24 Cell 3  → Streamlit + ngrok launcher
```

---

## Acknowledgements

- **Synthea** — Synthetic patient data generation
- **Meta AI** — Llama 3 8B Instruct model
- **SNOMED International** — Snowstorm FHIR server
- **HL7 / HAPI** — FHIR R4 public sandbox
- **OpenFDA** — Drug label interaction API
- **CMS** — ICD-10-CM 2024 code set

---

## License

This project uses synthetic data only (Synthea).
No real patient data was used at any point.
For educational and research purposes only.
Not for clinical use without proper validation.

---

*Built as an industry-grade data science project
demonstrating clinical AI, healthcare standards
integration, and responsible AI development.*
