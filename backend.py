
import os, pickle, re
import torch

DRIVE_DIR    = "/content/drive/MyDrive/healthcare_copilot"
PATIENTS_PKL = f"{DRIVE_DIR}/all_patients_v2.pkl"

# ── Load patients (fast — just pickle) ───────────────────────────
print("⏳ Loading patients...")
with open(PATIENTS_PKL, "rb") as f:
    all_patients = pickle.load(f)
print(f"✅ {len(all_patients)} patients loaded")

patients_by_id = {p["id"]: p for p in all_patients}

# ── Section parser ────────────────────────────────────────────────
SECTION_HEADERS = [
    "CONDITIONS", "MEDICATIONS", "IMMUNIZATIONS",
    "PROCEDURES", "OBSERVATIONS", "ALLERGIES",
    "ENCOUNTERS", "CAREPLANS",
]

def parse_text_sections(text):
    sections      = {}
    current_sec   = "HEADER"
    current_lines = []
    header_pat    = re.compile(
        r"^(" + "|".join(SECTION_HEADERS) + r"):\s*$",
        re.IGNORECASE
    )
    for line in text.split("\n"):
        match = header_pat.match(line.strip())
        if match:
            if current_lines:
                sections[current_sec] = "\n".join(
                    current_lines
                ).strip()
            current_sec   = match.group(1).upper()
            current_lines = []
        else:
            current_lines.append(line)
    if current_lines:
        sections[current_sec] = "\n".join(
            current_lines
        ).strip()
    return sections

# ── Pre-parse all patients ────────────────────────────────────────
print("⏳ Pre-parsing sections...")
patients_parsed = {}
for p in all_patients:
    patients_parsed[p["id"]] = parse_text_sections(
        p.get("text", "")
    )
print("✅ All sections parsed")

# ── Lazy model loading ────────────────────────────────────────────
# Model is NOT loaded at import time
# It loads only when first question is asked
_tokenizer = None
_model     = None

def get_model():
    """Load Llama 3 only when first needed"""
    global _tokenizer, _model
    if _model is None:
        from transformers import (
            AutoTokenizer, AutoModelForCausalLM
        )
        MODEL_NAME = "meta-llama/Meta-Llama-3-8B-Instruct"
        print("⏳ Loading Llama 3 (first use)...")
        _tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
        _model     = AutoModelForCausalLM.from_pretrained(
            MODEL_NAME,
            torch_dtype=torch.float16,
            device_map="auto",
            attn_implementation="eager"
        )
        _model.eval()
        print("✅ Llama 3 ready")
    return _tokenizer, _model

# ══════════════════════════════════════════════════════════════════
# FUNCTIONS
# ══════════════════════════════════════════════════════════════════

def get_section_text(patient_id, section_name):
    parsed = patients_parsed.get(patient_id, {})
    if section_name in parsed:
        return parsed[section_name]
    for key, val in parsed.items():
        if key.upper() == section_name.upper():
            return val
    return ""

def find_patient_by_name(name_query):
    query_lower = name_query.lower().strip()
    return [
        {"id": p["id"], "name": p["name"]}
        for p in all_patients
        if query_lower in p.get("name","").lower()
        or query_lower in p.get("id","").lower()
    ]

def llm_generate(prompt, max_tokens=512):
    tokenizer, model = get_model()
    inputs = tokenizer(
        prompt, return_tensors="pt",
        truncation=True, max_length=2048
    ).to(model.device)
    with torch.no_grad():
        output = model.generate(
            **inputs,
            max_new_tokens=max_tokens,
            do_sample=False,
            pad_token_id=tokenizer.eos_token_id
        )
    return tokenizer.decode(
        output[0][inputs["input_ids"].shape[1]:],
        skip_special_tokens=True
    ).strip()

def clinical_qa_with_fallback(question, patient_name=None,
                               patient_id=None, keyword=None,
                               min_confidence=0.5):
    # Resolve patient
    resolved_id = patient_id
    if patient_name and not patient_id:
        matches = find_patient_by_name(patient_name)
        if matches:
            resolved_id = matches[0]["id"]
        else:
            return {
                "answer"          : f"Patient {patient_name} not found.",
                "confidence_score": 0.0,
                "level"           : "error"
            }

    # Detect section
    q_lower = question.lower()
    section = None
    if any(w in q_lower for w in
           ["condition","diagnos","disease","problem","illness"]):
        section = "CONDITIONS"
    elif any(w in q_lower for w in
             ["medication","drug","prescrib","medicine","pill"]):
        section = "MEDICATIONS"
    elif any(w in q_lower for w in
             ["immun","vaccine","shot","vaccination"]):
        section = "IMMUNIZATIONS"
    elif any(w in q_lower for w in
             ["procedure","surgery","operation","performed"]):
        section = "PROCEDURES"
    elif any(w in q_lower for w in
             ["lab","result","hba1c","bmi","observ",
              "vital","cholesterol","glucose","pressure"]):
        section = "OBSERVATIONS"

    # Get context — direct from parsed sections
    context = ""
    if section:
        context = get_section_text(resolved_id, section)
        # Limit observations (too large)
        if section == "OBSERVATIONS" and len(context) > 3000:
            # Take first 50 lines (most recent labs)
            lines   = context.split("\n")
            context = "\n".join(lines[:50])

    # Fallback: full text
    if not context:
        context = patients_by_id.get(
            resolved_id, {}
        ).get("text", "")[:4000]

    if not context:
        context = "No patient data found."

    p_name = patients_by_id.get(
        resolved_id, {}
    ).get("name", "the patient")

    prompt = (
        f"<|begin_of_text|>"
        f"<|start_header_id|>system<|end_header_id|>\n"
        f"You are a clinical AI assistant. Answer ONLY using "
        f"the patient context provided. Be specific and list "
        f"items clearly with dates where available. "
        f"If data is not in the context say so.\n"
        f"<|eot_id|>"
        f"<|start_header_id|>user<|end_header_id|>\n"
        f"Patient: {p_name}\n"
        f"Clinical Context ({section or 'GENERAL'}):\n"
        f"{context[:2500]}\n\n"
        f"Question: {question}\n"
        f"<|eot_id|>"
        f"<|start_header_id|>assistant<|end_header_id|>"
    )

    answer = llm_generate(prompt)

    # Confidence
    a_words = set(answer.lower().split())
    c_words = set(context.lower().split())
    overlap  = len(a_words & c_words)
    conf     = min(overlap / max(len(a_words), 1) + 0.2, 1.0)
    if len(answer.split()) > 30:
        conf = min(conf + 0.1, 1.0)

    return {
        "answer"          : answer,
        "confidence_score": round(conf, 2),
        "level"           : "L1",
        "section"         : section or "GENERAL"
    }

# ── Drug interactions ─────────────────────────────────────────────
DRUG_INTERACTIONS = [
    ("warfarin",    "aspirin",             "HIGH",
     "Increased bleeding risk — avoid combination"),
    ("warfarin",    "ibuprofen",           "HIGH",
     "NSAIDs increase anticoagulant effect"),
    ("lisinopril",  "spironolactone",      "HIGH",
     "Risk of dangerous hyperkalemia"),
    ("metformin",   "contrast",            "HIGH",
     "Hold metformin before contrast procedures"),
    ("clopidogrel", "omeprazole",          "HIGH",
     "Omeprazole reduces clopidogrel effectiveness"),
    ("lisinopril",  "hydrochlorothiazide", "MEDIUM",
     "Monitor blood pressure and electrolytes"),
    ("simvastatin", "amlodipine",          "MEDIUM",
     "Increased statin exposure — max simvastatin 20mg"),
    ("metoprolol",  "insulin",             "LOW",
     "Beta-blockers may mask hypoglycemia symptoms"),
    ("lisinopril",  "potassium",           "LOW",
     "Monitor potassium levels"),
]

def check_drug_interactions(patient_name=None, patient_id=None):
    resolved_id = patient_id
    if patient_name and not patient_id:
        matches = find_patient_by_name(patient_name)
        if not matches:
            return [], "Patient not found"
        resolved_id = matches[0]["id"]

    med_text = get_section_text(resolved_id, "MEDICATIONS")
    if not med_text:
        med_text = patients_by_id.get(
            resolved_id, {}
        ).get("text", "")

    words        = re.findall(r"\b[a-z]{4,}\b", med_text.lower())
    active_drugs = sorted(set(words))

    alerts = []
    for drug1, drug2, severity, desc in DRUG_INTERACTIONS:
        if (any(drug1 in w for w in active_drugs) and
                any(drug2 in w for w in active_drugs)):
            alerts.append({
                "drug1"      : drug1,
                "drug2"      : drug2,
                "severity"   : severity,
                "description": desc
            })
    alerts.sort(key=lambda x:
                {"HIGH": 0, "MEDIUM": 1, "LOW": 2}[x["severity"]])
    return alerts, f"Found {len(alerts)} interactions"

# ── Risk assessment ───────────────────────────────────────────────
RISK_RULES = [
    ("Cardiovascular Risk",
     ["hypertension","coronary","myocardial","heart failure",
      "atrial fibrillation","stroke"],
     "HIGH",
     "Cardiology follow-up. Monitor BP, lipids, ECG."),
    ("Diabetes Complication Risk",
     ["chronic kidney disease","microalbuminuria",
      "disorder of kidney due to diabetes"],
     "HIGH",
     "Nephrology referral. Monitor HbA1c, GFR."),
    ("Bleeding Risk",
     ["warfarin","clopidogrel","aspirin","anticoagul"],
     "HIGH",
     "Monitor INR. Assess bleeding risk before procedures."),
    ("Kidney Disease",
     ["chronic kidney disease","stage 3","stage 4",
      "glomerular filtration"],
     "HIGH",
     "Nephrology referral. Avoid nephrotoxic drugs."),
    ("Diabetes Management",
     ["type 2 diabetes","insulin","metformin","hba1c"],
     "MEDIUM",
     "Regular HbA1c monitoring. Annual foot + eye exams."),
    ("Metabolic Syndrome",
     ["obesity","body mass index 30","metabolic syndrome"],
     "MEDIUM",
     "Lifestyle intervention. Dietitian referral."),
    ("Mental Health Risk",
     ["depression","anxiety","stress","mental disorder"],
     "MEDIUM",
     "Mental health screening. Psychology referral."),
    ("Fall Risk",
     ["fall","fracture","osteoporosis","dizziness"],
     "MEDIUM",
     "Fall prevention program. Bone density scan."),
    ("Polypharmacy Risk",
     ["diphenhydramine","benzodiazepine","sedative"],
     "MEDIUM",
     "Medication review. Deprescribing assessment."),
]

def assess_clinical_risk(patient_name=None, patient_id=None):
    resolved_id = patient_id
    if patient_name and not patient_id:
        matches = find_patient_by_name(patient_name)
        if not matches:
            return None, "Patient not found"
        resolved_id = matches[0]["id"]

    sections_text = ""
    for sec in ["CONDITIONS","MEDICATIONS","OBSERVATIONS"]:
        t = get_section_text(resolved_id, sec)
        if t:
            sections_text += f"\n{t[:1000]}"
    if not sections_text:
        sections_text = patients_by_id.get(
            resolved_id, {}
        ).get("text", "")

    sl = sections_text.lower()
    risks = []
    for rule_name, keywords, level, rec in RISK_RULES:
        matched = [kw for kw in keywords if kw in sl]
        if matched:
            risks.append({
                "rule"          : rule_name,
                "level"         : level,
                "matched"       : matched,
                "recommendation": rec
            })

    risks.sort(key=lambda x:
               {"HIGH": 0, "MEDIUM": 1, "LOW": 2}[x["level"]])
    high   = sum(1 for r in risks if r["level"] == "HIGH")
    medium = sum(1 for r in risks if r["level"] == "MEDIUM")
    low    = sum(1 for r in risks if r["level"] == "LOW")
    score  = high * 3 + medium * 2 + low
    overall = (
        "🔴 CRITICAL"      if score >= 9 else
        "🟠 HIGH RISK"     if score >= 6 else
        "🟡 MODERATE RISK" if score >= 3 else
        "🟢 LOW RISK"
    )
    return {
        "risks"  : risks, "high": high,
        "medium" : medium, "low": low,
        "score"  : score,  "overall": overall
    }, "✅ Done"

print("\n✅ backend.py FINAL loaded!")
print("   Lazy Llama loading    ✅ (loads on first question)")
print("   parse_text_sections   ✅")
print("   get_section_text      ✅")
print("   clinical_qa           ✅")
print("   drug_interactions     ✅")
print("   risk_assessment       ✅")
