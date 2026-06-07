
import streamlit as st
import requests, os, time
import pandas as pd

API_URL = "http://localhost:5000"

st.set_page_config(
    page_title="Healthcare AI Co-Pilot",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
/* ── Hide Streamlit chrome ── */
#MainMenu{visibility:hidden !important;}
header[data-testid="stHeader"]{height:0 !important;background:transparent !important;}
footer{visibility:hidden !important;}
[data-testid="stToolbar"]{display:none !important;}
.stDeployButton{display:none !important;}
[data-testid="stDecoration"]{display:none !important;}

/* ── Base dark theme ── */
html,body,[data-testid="stAppViewContainer"],
[data-testid="stAppViewBlockContainer"]{
    background:#1a1a2e !important;
    color:#e2e8f0 !important;
}
.main .block-container{
    background:transparent !important;
    padding-top:0.5rem !important;
    max-width:100% !important;
}
section[data-testid="stSidebar"]>div{
    background:#0f0f1a !important;
    border-right:1px solid rgba(255,255,255,0.06) !important;
}

/* ── Copilot header ── */
.copilot-header{
    display:flex; align-items:center;
    padding:12px 20px;
    background:rgba(255,255,255,0.03);
    border:1px solid rgba(255,255,255,0.06);
    border-radius:12px; margin-bottom:12px;
    gap:12px;
}
.copilot-logo{
    width:38px; height:38px;
    background:linear-gradient(135deg,#0078d4,#2b88d8);
    border-radius:8px; display:flex;
    align-items:center; justify-content:center;
    font-size:18px; flex-shrink:0;
    box-shadow:0 2px 8px rgba(0,120,212,0.4);
}
.copilot-title{
    font-size:18px; font-weight:600;
    color:white; margin:0; line-height:1.2;
}
.copilot-sub{
    font-size:11px;
    color:rgba(255,255,255,0.4);
    margin:0;
}
.feature-pills{
    display:flex; flex-wrap:wrap;
    gap:4px; margin-left:auto;
    align-items:center;
}
.pill{
    padding:2px 8px; border-radius:12px;
    font-size:10px; font-weight:600;
    white-space:nowrap;
}
.pill-blue{background:rgba(0,120,212,0.2);color:#60a5fa;border:1px solid rgba(0,120,212,0.3);}
.pill-green{background:rgba(34,197,94,0.15);color:#4ade80;border:1px solid rgba(34,197,94,0.3);}
.pill-purple{background:rgba(168,85,247,0.15);color:#c084fc;border:1px solid rgba(168,85,247,0.3);}
.pill-yellow{background:rgba(234,179,8,0.15);color:#fbbf24;border:1px solid rgba(234,179,8,0.3);}
.pill-red{background:rgba(239,68,68,0.15);color:#f87171;border:1px solid rgba(239,68,68,0.3);}

/* ── Sidebar ── */
[data-testid="stSidebar"] *{color:#e2e8f0 !important;}
[data-testid="stSidebar"] .stTextInput input,
[data-testid="stSidebar"] .stSelectbox>div>div{
    background:rgba(255,255,255,0.05) !important;
    border:1px solid rgba(255,255,255,0.1) !important;
    color:white !important; border-radius:8px !important;
}
.role-info{
    background:rgba(255,255,255,0.03);
    border-radius:8px; padding:8px 10px;
    margin-bottom:8px;
}

/* ── Patient card ── */
.patient-card{
    background:rgba(255,255,255,0.04);
    border:1px solid rgba(255,255,255,0.07);
    border-radius:10px; padding:12px;
    margin-bottom:8px;
}
.stat-row{display:flex;gap:6px;margin-top:8px;flex-wrap:wrap;}
.stat-box{
    flex:1; min-width:48px;
    text-align:center; padding:6px 4px;
    background:rgba(255,255,255,0.05);
    border:1px solid rgba(255,255,255,0.08);
    border-radius:6px;
}

/* ── Risk badges ── */
.risk-critical{color:#f87171;background:rgba(239,68,68,0.15);border:1px solid rgba(239,68,68,0.3);padding:2px 8px;border-radius:10px;font-size:11px;font-weight:700;}
.risk-high{color:#fb923c;background:rgba(251,146,60,0.15);border:1px solid rgba(251,146,60,0.3);padding:2px 8px;border-radius:10px;font-size:11px;font-weight:700;}
.risk-moderate{color:#fbbf24;background:rgba(251,191,36,0.15);border:1px solid rgba(251,191,36,0.3);padding:2px 8px;border-radius:10px;font-size:11px;font-weight:700;}
.risk-low{color:#4ade80;background:rgba(74,222,128,0.15);border:1px solid rgba(74,222,128,0.3);padding:2px 8px;border-radius:10px;font-size:11px;font-weight:700;}

/* ── Drug alert cards ── */
.alert-high{background:rgba(239,68,68,0.07);border:1px solid rgba(239,68,68,0.2);border-radius:8px;padding:8px 12px;margin:3px 0;}
.alert-medium{background:rgba(251,191,36,0.07);border:1px solid rgba(251,191,36,0.2);border-radius:8px;padding:8px 12px;margin:3px 0;}
.alert-low{background:rgba(74,222,128,0.07);border:1px solid rgba(74,222,128,0.2);border-radius:8px;padding:8px 12px;margin:3px 0;}
.alert-title{font-weight:700;font-size:12px;color:#e2e8f0 !important;}
.alert-desc{font-size:11px;color:rgba(255,255,255,0.45) !important;margin-top:2px;}
.alert-src{font-size:10px;color:#60a5fa !important;margin-top:2px;font-style:italic;}

/* ── Copilot chat ── */
.chat-wrap{
    display:flex; flex-direction:column;
    gap:0; padding:0;
}
.chat-bubble-user{
    display:flex; justify-content:flex-end;
    margin:6px 0;
}
.chat-bubble-ai{
    display:flex; justify-content:flex-start;
    margin:6px 0; gap:10px; align-items:flex-start;
}
.bubble-user-inner{
    background:#0078d4;
    color:white; padding:10px 16px;
    border-radius:18px 18px 4px 18px;
    max-width:75%; font-size:14px;
    box-shadow:0 2px 8px rgba(0,120,212,0.3);
}
.bubble-ai-avatar{
    width:32px; height:32px; flex-shrink:0;
    background:linear-gradient(135deg,#0078d4,#2b88d8);
    border-radius:50%; display:flex;
    align-items:center; justify-content:center;
    font-size:14px; margin-top:2px;
}
.bubble-ai-inner{
    background:rgba(255,255,255,0.05);
    border:1px solid rgba(255,255,255,0.08);
    color:#e2e8f0; padding:12px 16px;
    border-radius:4px 18px 18px 18px;
    max-width:75%; font-size:14px;
}
.bubble-meta{
    font-size:10px;
    color:rgba(255,255,255,0.3);
    margin-top:4px;
}
.chat-area{
    min-height:300px; max-height:420px;
    overflow-y:auto; padding:10px;
    background:rgba(255,255,255,0.01);
    border:1px solid rgba(255,255,255,0.05);
    border-radius:12px; margin-bottom:10px;
}

/* ── Copilot input bar ── */
.input-bar-wrap{
    position:relative;
    background:rgba(255,255,255,0.05);
    border:1px solid rgba(255,255,255,0.12);
    border-radius:24px; padding:4px 8px;
    display:flex; align-items:center; gap:8px;
    margin-bottom:10px;
}

/* ── Document box ── */
.doc-box{
    background:rgba(0,0,0,0.3);
    border:1px solid rgba(255,255,255,0.08);
    border-radius:10px; padding:16px;
    font-family:'Courier New',monospace;
    font-size:12px; color:#a5b4fc;
    white-space:pre-wrap; line-height:1.6;
    max-height:450px; overflow-y:auto;
    margin:10px 0;
}

/* ── HITL banners ── */
.hitl-pending{background:rgba(251,191,36,0.07);border:2px solid rgba(251,191,36,0.3);border-radius:10px;padding:14px;margin:10px 0;}
.hitl-approved{background:rgba(74,222,128,0.07);border:2px solid rgba(74,222,128,0.3);border-radius:10px;padding:14px;margin:10px 0;}

/* ── SNOMED result ── */
.snomed-card{
    background:rgba(168,85,247,0.07);
    border:1px solid rgba(168,85,247,0.2);
    border-radius:8px; padding:8px 12px;
    margin:3px 0;
}
.snomed-id{font-family:monospace;color:#c084fc;font-weight:700;font-size:12px;}
.snomed-term{color:#e2e8f0;font-size:13px;margin-left:8px;}
.snomed-fsn{color:rgba(255,255,255,0.4);font-size:11px;font-style:italic;}

/* ── ICD-10 result ── */
.icd-card{
    background:rgba(0,120,212,0.07);
    border:1px solid rgba(0,120,212,0.2);
    border-radius:8px; padding:8px 12px;
    margin:3px 0; display:flex;
    align-items:center; gap:8px;
}
.icd-code{font-family:monospace;color:#60a5fa;font-weight:700;font-size:12px;min-width:60px;}
.icd-desc{color:#e2e8f0;font-size:13px;}

/* ── Access denied ── */
.access-denied{
    background:rgba(239,68,68,0.07);
    border:1px solid rgba(239,68,68,0.2);
    border-radius:10px; padding:24px;
    text-align:center; margin:20px 0;
}

/* ── Tabs ── */
[data-testid="stTabs"] [role="tablist"]{
    background:rgba(255,255,255,0.03);
    border-radius:8px; padding:3px;
    border:1px solid rgba(255,255,255,0.06);
    gap:2px;
}
[data-testid="stTabs"] button{
    color:rgba(255,255,255,0.45) !important;
    border-radius:6px !important;
    font-size:12px !important;
    padding:4px 10px !important;
}
[data-testid="stTabs"] button[aria-selected="true"]{
    background:rgba(0,120,212,0.3) !important;
    color:white !important;
}

/* ── Buttons ── */
.stButton button{
    background:linear-gradient(135deg,#0078d4,#2b88d8) !important;
    color:white !important; border:none !important;
    border-radius:8px !important; font-weight:600 !important;
    font-size:13px !important;
}
.stButton button:disabled{
    background:rgba(255,255,255,0.07) !important;
    color:rgba(255,255,255,0.25) !important;
}
.stTextInput input,.stTextArea textarea{
    background:rgba(255,255,255,0.05) !important;
    border:1px solid rgba(255,255,255,0.1) !important;
    color:white !important; border-radius:8px !important;
}
.stSelectbox>div>div{
    background:rgba(255,255,255,0.05) !important;
    color:white !important; border-radius:8px !important;
}
p,label,span{color:#e2e8f0;}
h1,h2,h3{color:white !important;}
.stMarkdown td,.stMarkdown th{
    border-color:rgba(255,255,255,0.1) !important;
    color:#e2e8f0 !important;
}
.sec-label{
    font-size:10px; font-weight:700;
    text-transform:uppercase; letter-spacing:1.5px;
    color:rgba(255,255,255,0.25); margin:10px 0 5px;
}
.risk-flag{
    font-size:12px; color:rgba(251,146,60,0.9);
    margin:2px 0; display:block;
}
</style>
""", unsafe_allow_html=True)

# ── Helpers ───────────────────────────────────────────────────────
def api_post(endpoint, data, timeout=600):
    try:
        r = requests.post(
            f"{API_URL}/{endpoint}",
            json=data, timeout=timeout
        )
        return r.json()
    except Exception as e:
        return {"error": str(e)}

def api_get(endpoint, params=None, timeout=5):
    try:
        r = requests.get(
            f"{API_URL}/{endpoint}",
            params=params, timeout=timeout
        )
        return r.json()
    except:
        return {}

def safe_html(text):
    return (text
        .replace("&","&amp;").replace("<","&lt;")
        .replace(">","&gt;").replace('"',"&quot;")
    )

def risk_badge(overall):
    if "CRITICAL" in overall:
        return '<span class="risk-critical">🔴 CRITICAL</span>'
    elif "HIGH" in overall:
        return '<span class="risk-high">🟠 HIGH</span>'
    elif "MODERATE" in overall:
        return '<span class="risk-moderate">🟡 MODERATE</span>'
    return '<span class="risk-low">🟢 LOW RISK</span>'

def risk_color(overall):
    if "CRITICAL" in overall: return "#f87171"
    elif "HIGH"    in overall: return "#fb923c"
    elif "MODERATE"in overall: return "#fbbf24"
    return "#4ade80"

def has_perm(role, perm):
    PERMS = {
        "doctor":["records:read","records:write",
                  "soap:generate","discharge:generate",
                  "discharge:approve","labs:read",
                  "audit:read","audit:export",
                  "llm:use","coding:search","fhir:read"],
        "nurse" :["records:read","labs:read",
                  "llm:use","coding:search","fhir:read"],
        "admin" :["records:read","audit:read","audit:export"],
        "viewer":["records:read","labs:read"]
    }
    return perm in PERMS.get(role,[])

# ── Session state ─────────────────────────────────────────────────
for key, val in [
    ("role",              "doctor"),
    ("messages",          []),
    ("selected_id",       None),
    ("selected_name",     None),
    ("patient_alerts",    []),
    ("alert_source",      ""),
    ("patient_summary",   None),
    ("pending_question",  None),
    ("is_processing",     False),
    ("last_q_time",       0.0),
    ("discharge_summary", None),
    ("discharge_filename",""),
    ("discharge_status",  ""),
    ("soap_note",         None),
    ("soap_filename",     ""),
    ("soap_status",       ""),
    ("snomed_results",    None),
    ("coding_results",    None),
    ("audit_entries",     []),
    ("fhir_status",       None),
    ("fhir_patients",     None),
    ("lab_result",        None),
]:
    if key not in st.session_state:
        st.session_state[key] = val

@st.cache_data(ttl=60)
def get_health():
    try:
        r = requests.get(f"{API_URL}/health",timeout=4)
        return r.json()
    except:
        return {}

@st.cache_data(ttl=3600)
def load_patient_list():
    res = api_get("patient_list")
    return res.get("patients",[])

all_patients_list = load_patient_list()
health = get_health()
n_pats = health.get("patients",0)
api_ok = health.get("status") == "ok"
feats  = health.get("features",{})
role   = st.session_state.role

ROLE_META = {
    "doctor":{"label":"👨‍⚕️ Doctor","color":"#4ade80",
               "perms":["Generate SOAP/Discharge","Approve docs",
                        "Clinical Q&A","SNOMED/ICD-10","Audit log"]},
    "nurse" :{"label":"👩‍⚕️ Nurse","color":"#60a5fa",
               "perms":["Clinical Q&A","SNOMED/ICD-10","View records"]},
    "admin" :{"label":"👤 Admin","color":"#c084fc",
               "perms":["View audit log","Export audit CSV"]},
    "viewer":{"label":"👁️ Viewer","color":"#94a3b8",
               "perms":["View records","View labs"]},
}

# ── HEADER ────────────────────────────────────────────────────────
rc   = ROLE_META.get(role,{}).get("color","#94a3b8")
rlbl = ROLE_META.get(role,{}).get("label",role)
fhir_online = feats.get("fhir_r4", False)

st.markdown(f"""
<div class="copilot-header">
  <div class="copilot-logo">🏥</div>
  <div>
    <p class="copilot-title">
      Healthcare AI Co-Pilot
      <span style="font-size:12px;color:{rc};
        margin-left:8px">{rlbl}</span>
    </p>
    <p class="copilot-sub">
      Llama 3 · RAG · {n_pats} Patients · v2.4
    </p>
  </div>
  <div class="feature-pills">
    <span class="pill pill-green">
      {"● Online" if api_ok else "○ Offline"}</span>
    <span class="pill pill-blue">💊 FDA</span>
    <span class="pill pill-purple">🏥 ICD-10</span>
    <span class="pill pill-purple">🔬 SNOMED</span>
    <span class="pill pill-{"blue" if fhir_online else "yellow"}">
      🏥 FHIR {"R4" if fhir_online else "?"}</span>
    <span class="pill pill-green">🔒 PHI</span>
    <span class="pill pill-red">🔐 RBAC</span>
    <span class="pill pill-yellow">⚠️ Demo</span>
  </div>
</div>
""", unsafe_allow_html=True)

# ── SIDEBAR ───────────────────────────────────────────────────────
with st.sidebar:
    # Role selector
    st.markdown(
        '<p class="sec-label">🔐 Role</p>',
        unsafe_allow_html=True
    )
    roles_map = {
        "👨‍⚕️ Doctor":"doctor","👩‍⚕️ Nurse":"nurse",
        "👤 Admin":"admin","👁️ Viewer":"viewer"
    }
    role_choice = st.selectbox(
        "Role",
        options=list(roles_map.keys()),
        index=list(roles_map.values()).index(
            st.session_state.role
        ),
        label_visibility="collapsed",
        key="role_selector"
    )
    new_role = roles_map[role_choice]
    if new_role != st.session_state.role:
        st.session_state.role             = new_role
        st.session_state.messages         = []
        st.session_state.patient_summary  = None
        st.session_state.patient_alerts   = []
        st.session_state.discharge_summary= None
        st.session_state.soap_note        = None
        st.session_state.coding_results   = None
        st.rerun()

    rm   = ROLE_META.get(new_role,{})
    rc2  = rm.get("color","#94a3b8")
    role = new_role

    st.markdown(
        f'<div class="role-info">'
        f'<p style="color:{rc2};font-size:11px;'
        f'font-weight:700;margin:0 0 4px">'
        f'{rm.get("label","")}</p>'
        + "".join([
            f'<p style="font-size:10px;'
            f'color:rgba(255,255,255,0.45);'
            f'margin:1px 0">✅ {p}</p>'
            for p in rm.get("perms",[])
        ])
        + '</div>',
        unsafe_allow_html=True
    )

    st.markdown("---")
    st.markdown(
        '<p style="font-size:14px;font-weight:700;'
        'color:white;margin:0 0 8px">👥 Patients</p>',
        unsafe_allow_html=True
    )
    st.markdown(
        '<p class="sec-label">Search</p>',
        unsafe_allow_html=True
    )
    search = st.text_input(
        "Search",placeholder="Filter patients...",
        label_visibility="collapsed",
        key="patient_search"
    )
    filtered = [
        p for p in all_patients_list
        if search.lower() in p["name"].lower()
    ] if search else all_patients_list

    st.markdown(
        f'<p class="sec-label">'
        f'Select ({len(filtered)} shown)</p>',
        unsafe_allow_html=True
    )
    if filtered:
        patient_names = [p["name"] for p in filtered]
        current_idx   = 0
        if st.session_state.selected_name in patient_names:
            current_idx = patient_names.index(
                st.session_state.selected_name
            )
        selected_name = st.selectbox(
            "Patient", options=patient_names,
            index=current_idx,
            label_visibility="collapsed",
            key="patient_selectbox"
        )
        if st.button("📂 Load Patient",
                     use_container_width=True,
                     type="primary"):
            if selected_name != st.session_state.selected_name:
                match = next(
                    (p for p in filtered
                     if p["name"] == selected_name), None
                )
                if match:
                    for k in ["selected_id","selected_name",
                               "messages","patient_alerts",
                               "patient_summary","discharge_summary",
                               "discharge_status","soap_note",
                               "soap_status","snomed_results",
                               "coding_results","lab_result",
                               "fhir_patients","pending_question",
                               "is_processing","alert_source"]:
                        default = {
                            "selected_id"       : match["id"],
                            "selected_name"     : match["name"],
                            "messages"          : [],
                            "patient_alerts"    : [],
                            "patient_summary"   : None,
                            "discharge_summary" : None,
                            "discharge_status"  : "",
                            "soap_note"         : None,
                            "soap_status"       : "",
                            "snomed_results"    : None,
                            "coding_results"    : None,
                            "lab_result"        : None,
                            "fhir_patients"     : None,
                            "pending_question"  : None,
                            "is_processing"     : False,
                            "alert_source"      : "",
                        }
                        st.session_state[k] = default[k]
                    st.session_state.last_q_time = 0.0
                    st.rerun()

    # Patient summary card
    if st.session_state.selected_id:
        p_id   = st.session_state.selected_id
        p_name = st.session_state.selected_name
        st.markdown("---")

        if st.session_state.patient_summary is None:
            with st.spinner("Loading..."):
                s = api_post("patient_summary",{
                    "patient_id": p_id, "role": role
                }, timeout=30)
                st.session_state.patient_summary = s

        s  = st.session_state.patient_summary or {}
        rc3= risk_color(s.get("risk_overall",""))

        st.markdown(f"""
        <div class="patient-card">
          <p style="font-weight:700;font-size:13px;
            color:white;margin:0 0 4px">
            👤 {p_name[:24]}</p>
          <p style="font-size:11px;
            color:rgba(255,255,255,0.45);margin:2px 0">
            🎂 {s.get("age","?")} yrs ·
            ⚥ {s.get("gender","?").title()} ·
            🏥 {s.get("last_visit","?")}</p>
          <div class="stat-row">
            <div class="stat-box">
              <div style="font-size:15px;font-weight:700;color:{rc3}">
                {s.get("risk_score",0)}</div>
              <div style="font-size:9px;color:rgba(255,255,255,0.35)">Risk</div>
            </div>
            <div class="stat-box">
              <div style="font-size:15px;font-weight:700;color:#818cf8">
                {s.get("n_conditions",0)}</div>
              <div style="font-size:9px;color:rgba(255,255,255,0.35)">Conds</div>
            </div>
            <div class="stat-box">
              <div style="font-size:15px;font-weight:700;color:#34d399">
                {s.get("n_medications",0)}</div>
              <div style="font-size:9px;color:rgba(255,255,255,0.35)">Meds</div>
            </div>
            <div class="stat-box">
              <div style="font-size:15px;font-weight:700;color:#f87171">
                {s.get("n_alerts",0)}</div>
              <div style="font-size:9px;color:rgba(255,255,255,0.35)">Alerts</div>
            </div>
          </div>
          <div style="margin-top:8px">
            {risk_badge(s.get("risk_overall","🟢 LOW RISK"))}
          </div>
        </div>
        """, unsafe_allow_html=True)

        # Top risks
        for r in s.get("top_risks",[]):
            st.markdown(
                f'<span class="risk-flag">⚠️ {r}</span>',
                unsafe_allow_html=True
            )

        # Drug alerts
        if not st.session_state.patient_alerts:
            with st.spinner("FDA check..."):
                ar = api_post("drug_interactions",{
                    "patient_id":p_id,"role":role
                }, timeout=30)
                st.session_state.patient_alerts = (
                    ar.get("alerts",[])
                )
                st.session_state.alert_source = (
                    ar.get("source","")
                )

        st.markdown(
            '<p class="sec-label">Drug Alerts</p>',
            unsafe_allow_html=True
        )
        src = st.session_state.alert_source
        if src:
            sc = "#60a5fa" if "FDA" in src else "#94a3b8"
            st.markdown(
                f'<p style="font-size:10px;'
                f'color:{sc};margin:0 0 4px">'
                f'📡 {src}</p>',
                unsafe_allow_html=True
            )
        if st.session_state.patient_alerts:
            for a in st.session_state.patient_alerts:
                sev  = a.get("severity","LOW")
                icon = "🔴" if sev=="HIGH" else "🟡" if sev=="MEDIUM" else "🟢"
                st.markdown(f"""
                <div class="alert-{sev.lower()}">
                  <p class="alert-title">{icon} {a["drug1"]} + {a["drug2"]}</p>
                  <p class="alert-desc">{a["description"][:90]}</p>
                  <p class="alert-src">📡 {a.get("source","")}</p>
                </div>""", unsafe_allow_html=True)
        else:
            st.markdown(
                '<p style="font-size:11px;'
                'color:rgba(255,255,255,0.35)">'
                '✅ No interactions</p>',
                unsafe_allow_html=True
            )

        st.markdown("---")
        if st.button("🗑️ Clear Chat",
                     use_container_width=True):
            st.session_state.messages        = []
            st.session_state.pending_question= None
            st.session_state.is_processing   = False
            st.session_state.last_q_time     = 0.0
            st.rerun()

# ── MAIN ──────────────────────────────────────────────────────────
if not st.session_state.selected_id:
    # Welcome screen
    st.markdown("""
    <div style="text-align:center;padding:60px 20px 40px">
      <div style="font-size:56px;margin-bottom:12px">🏥</div>
      <h2 style="color:white;font-weight:600;
                 font-size:24px;margin-bottom:8px">
        Healthcare AI Co-Pilot</h2>
      <p style="color:rgba(255,255,255,0.4);
                font-size:14px;max-width:520px;
                margin:0 auto 24px">
        Industry-grade clinical AI combining Llama 3,
        RAG, FDA drug data, SNOMED CT, ICD-10, FHIR R4,
        RBAC, HITL approval, and full audit logging.
      </p>
      <div style="display:flex;justify-content:center;
                  gap:8px;flex-wrap:wrap;margin-bottom:32px">
        <span class="pill pill-blue">💊 FDA RxNorm API</span>
        <span class="pill pill-purple">🏥 ICD-10-CM 2024</span>
        <span class="pill pill-purple">🔬 SNOMED CT Live</span>
        <span class="pill pill-blue">🏥 FHIR R4</span>
        <span class="pill pill-green">🔒 PHI Safe</span>
        <span class="pill pill-red">🔐 RBAC</span>
        <span class="pill pill-green">📝 Audit Log</span>
        <span class="pill pill-yellow">✋ HITL</span>
        <span class="pill pill-blue">🤖 Medical Coding AI</span>
      </div>
    </div>
    """, unsafe_allow_html=True)

    # Feature cards
    cols = st.columns(3)
    cards = [
        ("💬","Clinical Q&A","RAG-powered answers from patient records"),
        ("📋","Discharge Summary","ICD-10 + SNOMED coded · HITL approved"),
        ("📝","SOAP Notes","Structured clinical notes · Auto-coded"),
        ("🔬","Lab Results","Sorted by date · Most recent first"),
        ("🏥","Medical Coding","ICD-10 + SNOMED suggestions"),
        ("🔎","SNOMED Search","Live Snowstorm CT search"),
        ("🏥","FHIR R4","Live HAPI FHIR sandbox"),
        ("📊","Patient Records","Full history + reports"),
        ("📝","Audit Log","Every action logged + exported"),
    ]
    for i, (icon, title, desc) in enumerate(cards):
        with cols[i % 3]:
            st.markdown(
                f'<div style="background:rgba(255,255,255,0.03);'
                f'border:1px solid rgba(255,255,255,0.07);'
                f'border-radius:10px;padding:16px;'
                f'margin-bottom:10px;text-align:center">'
                f'<div style="font-size:24px;'
                f'margin-bottom:6px">{icon}</div>'
                f'<p style="color:white;font-weight:600;'
                f'font-size:13px;margin:0 0 4px">{title}</p>'
                f'<p style="color:rgba(255,255,255,0.4);'
                f'font-size:11px;margin:0">{desc}</p>'
                f'</div>',
                unsafe_allow_html=True
            )

    st.markdown(
        '<p style="text-align:center;'
        'color:rgba(255,255,255,0.3);font-size:13px">'
        '👈 Select your role and load a patient to begin'
        '</p>',
        unsafe_allow_html=True
    )

else:
    p_name = st.session_state.selected_name
    p_id   = st.session_state.selected_id

    tabs = st.tabs([
        "💬 Clinical Q&A",
        "📋 Discharge",
        "📝 SOAP Notes",
        "🔬 Lab Results",
        "🏥 Medical Coding",
        "🔎 SNOMED Search",
        "🏥 FHIR R4",
        "📊 Records",
        "📝 Audit Log",
    ])

    # ── TAB 1: Clinical Q&A ───────────────────────────
    with tabs[0]:
        if not has_perm(role,"llm:use"):
            st.markdown("""
            <div class="access-denied">
              <p style="font-size:28px;margin:0">🔒</p>
              <p style="color:#f87171;font-weight:700;margin:8px 0 4px">Access Denied</p>
              <p style="color:rgba(255,255,255,0.5);font-size:13px;margin:0">
                Clinical Q&A requires Doctor or Nurse role.</p>
            </div>""", unsafe_allow_html=True)
        else:
            # Chat history
            chat_html = '<div class="chat-area"><div class="chat-wrap">'
            if not st.session_state.messages:
                first = p_name.split()[0]
                chat_html += f"""
                <div class="chat-bubble-ai">
                  <div class="bubble-ai-avatar">🏥</div>
                  <div>
                    <div class="bubble-ai-inner">
                      <b>Patient loaded: {first}</b><br><br>
                      Ready to assist. Try asking:<br>
                      • What conditions does this patient have?<br>
                      • What medications are prescribed?<br>
                      • What are the latest lab results?<br>
                      • What procedures has this patient had?
                    </div>
                    <div class="bubble-meta">
                      🤖 Healthcare AI · 🔒 PHI Protected · 🔐 {role}</div>
                  </div>
                </div>"""

            for msg in st.session_state.messages:
                if msg["role"] == "user":
                    chat_html += f"""
                    <div class="chat-bubble-user">
                      <div class="bubble-user-inner">
                        {safe_html(msg["content"])}
                        <div class="bubble-meta" style="color:rgba(255,255,255,0.6)">
                          👤 {ROLE_META.get(role,{}).get("label","Clinician")}</div>
                      </div>
                    </div>"""
                else:
                    conf     = msg.get("confidence",0)
                    conf_pct = int(conf * 100)
                    conf_col = "#4ade80" if conf>=0.8 else "#fbbf24" if conf>=0.6 else "#f87171"
                    sec      = msg.get("section","")
                    phi      = msg.get("phi_protected",False)
                    safe_ans = safe_html(msg["content"]).replace("\n","<br>")
                    chat_html += f"""
                    <div class="chat-bubble-ai">
                      <div class="bubble-ai-avatar">🏥</div>
                      <div>
                        <div class="bubble-ai-inner">{safe_ans}</div>
                        <div class="bubble-meta">
                          🤖 AI Co-Pilot {f"· 📂 {sec}" if sec else ""}
                          · <span style="color:{conf_col};font-weight:700">{conf_pct}%</span>
                          {"· 🔒 PHI masked" if phi else ""}
                        </div>
                      </div>
                    </div>"""

            chat_html += '</div></div>'
            st.markdown(chat_html, unsafe_allow_html=True)

            # Input area
            processing = st.session_state.is_processing
            col1, col2 = st.columns([5,1])
            with col1:
                typed = st.text_input(
                    "Message",
                    placeholder=(
                        "⏳ Processing..." if processing
                        else f"Ask about {p_name.split()[0]}..."
                    ),
                    label_visibility="collapsed",
                    key="chat_input",
                    disabled=processing
                )
            with col2:
                ask_btn = st.button(
                    "⏳" if processing else "➤ Send",
                    use_container_width=True,
                    type="primary",
                    disabled=processing
                )

            # Quick questions
            st.markdown(
                '<p class="sec-label">Quick Questions</p>',
                unsafe_allow_html=True
            )
            qcols = st.columns(4)
            quick_qs = [
                "What conditions does this patient have?",
                "What medications are prescribed?",
                "What are the latest lab results?",
                "What procedures has this patient had?",
            ]
            for i,(col,q) in enumerate(zip(qcols,quick_qs)):
                with col:
                    if st.button(q, key=f"quick_{i}",
                                 use_container_width=True,
                                 disabled=processing):
                        now = time.time()
                        if (not st.session_state.pending_question
                                and not processing
                                and now-st.session_state.last_q_time>10):
                            st.session_state.pending_question = q
                            st.session_state.is_processing    = True
                            st.session_state.last_q_time      = now
                            st.rerun()

            if ask_btn and typed and typed.strip():
                now = time.time()
                if (not st.session_state.pending_question
                        and not processing
                        and now-st.session_state.last_q_time>10):
                    st.session_state.pending_question = typed.strip()
                    st.session_state.is_processing    = True
                    st.session_state.last_q_time      = now
                    st.rerun()

            if (st.session_state.pending_question
                    and st.session_state.is_processing):
                question = st.session_state.pending_question
                st.session_state.pending_question = None
                st.session_state.messages.append(
                    {"role":"user","content":question}
                )
                with st.spinner("🤖 Analysing..."):
                    res    = api_post("qa",{
                        "question"  : question,
                        "patient_id": p_id,
                        "role"      : role
                    })
                    answer    = res.get("answer","Unable to process.")
                    conf      = res.get("confidence_score",0.0)
                    sec       = res.get("section","")
                    phi_prot  = res.get("phi_protected",False)
                st.session_state.messages.append({
                    "role":"assistant","content":answer,
                    "confidence":conf,"section":sec,
                    "phi_protected":phi_prot
                })
                st.session_state.is_processing = False
                st.rerun()

    # ── TAB 2: Discharge Summary ──────────────────────
    with tabs[1]:
        st.markdown("### 📋 Discharge Summary")
        st.markdown(
            "<p style='color:rgba(255,255,255,0.4);font-size:12px'>"
            "ICD-10-CM · SNOMED CT · Medical Coding Agent · "
            "HITL approval required</p>",
            unsafe_allow_html=True
        )
        if not has_perm(role,"discharge:generate"):
            st.markdown('<div class="access-denied"><p style="font-size:28px;margin:0">🔒</p><p style="color:#f87171;font-weight:700;margin:8px 0 4px">Access Denied</p><p style="color:rgba(255,255,255,0.5);font-size:13px;margin:0">Doctor role required.</p></div>', unsafe_allow_html=True)
        else:
            col1,col2 = st.columns([2,1])
            with col1:
                if st.button("⚡ Generate Discharge Summary",
                             type="primary",use_container_width=True,
                             key="gen_discharge"):
                    with st.spinner("Generating..."):
                        res = api_post("discharge_summary",{
                            "patient_id":p_id,"role":role
                        }, timeout=30)
                        st.session_state.discharge_summary = res.get("summary","")
                        st.session_state.discharge_filename= res.get("filename","")
                        st.session_state.discharge_status  = res.get("status","pending_approval")
                        st.rerun()
            with col2:
                if st.session_state.discharge_summary:
                    st.download_button("📥 Download Draft",
                        data=st.session_state.discharge_summary,
                        file_name=f"{p_name.split()[0]}_discharge_draft.txt",
                        mime="text/plain",use_container_width=True)

            if st.session_state.discharge_summary:
                status = st.session_state.discharge_status
                if status == "pending_approval":
                    st.markdown('<div class="hitl-pending"><p style="color:#fbbf24;font-weight:700;font-size:14px;margin:0 0 4px">✋ Awaiting Clinician Approval</p><p style="color:rgba(255,255,255,0.55);font-size:12px;margin:0">Review below, then approve or reject. Only approved documents are saved to patient records.</p></div>', unsafe_allow_html=True)
                    comments = st.text_area("Comments",placeholder="Add review notes...",height=50,key="discharge_comments")
                    ca,cr = st.columns(2)
                    with ca:
                        if st.button("✅ Approve & Save",type="primary",use_container_width=True,key="approve_discharge"):
                            res = api_post("discharge_summary/approve",{
                                "patient_id":p_id,"role":role,
                                "filename":st.session_state.discharge_filename,
                                "action":"approve","comments":comments
                            }, timeout=15)
                            if res.get("status") == "approved":
                                st.session_state.discharge_status = "approved"
                                st.success("✅ Approved and saved!")
                                st.rerun()
                    with cr:
                        if st.button("❌ Reject",use_container_width=True,key="reject_discharge"):
                            api_post("discharge_summary/approve",{
                                "patient_id":p_id,"role":role,
                                "filename":st.session_state.discharge_filename,
                                "action":"reject","comments":comments
                            }, timeout=15)
                            st.session_state.discharge_summary = None
                            st.session_state.discharge_status  = "rejected"
                            st.warning("❌ Rejected.")
                            st.rerun()
                elif status == "approved":
                    st.markdown('<div class="hitl-approved"><p style="color:#4ade80;font-weight:700;font-size:14px;margin:0">✅ Approved — Saved to Records</p></div>', unsafe_allow_html=True)

                st.markdown(
                    f'<div class="doc-box">'
                    f'{safe_html(st.session_state.discharge_summary)}'
                    f'</div>',
                    unsafe_allow_html=True
                )
            else:
                st.info("Generate a discharge summary to begin the HITL approval workflow.")

    # ── TAB 3: SOAP Notes ─────────────────────────────
    with tabs[2]:
        st.markdown("### 📝 SOAP Clinical Note")
        st.markdown(
            "<p style='color:rgba(255,255,255,0.4);font-size:12px'>"
            "S/O/A/P format · ICD-10 + SNOMED coded · HITL approval</p>",
            unsafe_allow_html=True
        )
        if not has_perm(role,"soap:generate"):
            st.markdown('<div class="access-denied"><p style="font-size:28px;margin:0">🔒</p><p style="color:#f87171;font-weight:700;margin:8px 0 4px">Access Denied</p><p style="color:rgba(255,255,255,0.5);font-size:13px;margin:0">Doctor role required.</p></div>', unsafe_allow_html=True)
        else:
            col1,col2 = st.columns([2,1])
            with col1:
                if st.button("📝 Generate SOAP Note",type="primary",
                             use_container_width=True,key="gen_soap"):
                    with st.spinner("Generating..."):
                        res = api_post("soap_note",{
                            "patient_id":p_id,"role":role
                        }, timeout=30)
                        st.session_state.soap_note     = res.get("soap","")
                        st.session_state.soap_filename = res.get("filename","")
                        st.session_state.soap_status   = res.get("status","pending_approval")
                        st.rerun()
            with col2:
                if st.session_state.soap_note:
                    st.download_button("📥 Download Draft",
                        data=st.session_state.soap_note,
                        file_name=f"{p_name.split()[0]}_soap_draft.txt",
                        mime="text/plain",use_container_width=True)

            if st.session_state.soap_note:
                soap_status = st.session_state.soap_status
                if soap_status == "pending_approval":
                    st.markdown('<div class="hitl-pending"><p style="color:#fbbf24;font-weight:700;font-size:14px;margin:0 0 4px">✋ Awaiting Clinician Approval</p></div>', unsafe_allow_html=True)
                    sc = st.text_area("Comments",placeholder="Review notes...",height=50,key="soap_comments")
                    sa,sr = st.columns(2)
                    with sa:
                        if st.button("✅ Approve & Save",type="primary",use_container_width=True,key="approve_soap"):
                            import shutil
                            pending  = f"/content/drive/MyDrive/healthcare_copilot/pending/{st.session_state.soap_filename}"
                            approved = f"/content/drive/MyDrive/healthcare_copilot/reports/{st.session_state.soap_filename}"
                            try:
                                os.makedirs("/content/drive/MyDrive/healthcare_copilot/reports",exist_ok=True)
                                shutil.move(pending,approved)
                            except:
                                pass
                            st.session_state.soap_status = "approved"
                            st.success("✅ SOAP note approved!")
                            st.rerun()
                    with sr:
                        if st.button("❌ Reject",use_container_width=True,key="reject_soap"):
                            st.session_state.soap_note   = None
                            st.session_state.soap_status = "rejected"
                            st.warning("❌ Rejected.")
                            st.rerun()
                elif soap_status == "approved":
                    st.markdown('<div class="hitl-approved"><p style="color:#4ade80;font-weight:700;font-size:14px;margin:0">✅ Approved — Saved to Records</p></div>', unsafe_allow_html=True)

                st.markdown(
                    f'<div class="doc-box">'
                    f'{safe_html(st.session_state.soap_note)}'
                    f'</div>',
                    unsafe_allow_html=True
                )
            else:
                st.info("Generate a SOAP note to begin the HITL approval workflow.")

    # ── TAB 4: Lab Results ────────────────────────────
    with tabs[3]:
        st.markdown("### 🔬 Lab Results")
        if not has_perm(role,"labs:read"):
            st.markdown('<div class="access-denied"><p style="font-size:28px;margin:0">🔒</p><p style="color:#f87171;font-weight:700;margin:8px 0 4px">Access Denied</p></div>', unsafe_allow_html=True)
        else:
            st.markdown(
                f"<p style='color:rgba(255,255,255,0.4);font-size:12px'>"
                f"Most recent results for <b style='color:white'>"
                f"{p_name.split()[0]}</b></p>",
                unsafe_allow_html=True
            )
            if has_perm(role,"llm:use"):
                if st.button("🔄 Load Latest Labs",type="primary",key="load_labs"):
                    with st.spinner("Loading..."):
                        res = api_post("qa",{
                            "question":"What are the latest lab results?",
                            "patient_id":p_id,"role":role
                        }, timeout=600)
                        st.session_state.lab_result = {
                            "content"   : res.get("answer","No results."),
                            "confidence": res.get("confidence_score",0.0)
                        }
                        st.rerun()

            lab = st.session_state.lab_result
            if lab:
                conf     = int(lab.get("confidence",0)*100)
                conf_col = "#4ade80" if conf>=80 else "#fbbf24" if conf>=60 else "#f87171"
                st.markdown(
                    f'<p style="font-size:12px;color:{conf_col};font-weight:700;margin-bottom:6px">'
                    f'Confidence: {conf}%</p>',
                    unsafe_allow_html=True
                )
                st.markdown(
                    f'<div class="doc-box">{safe_html(lab["content"])}</div>',
                    unsafe_allow_html=True
                )
            else:
                st.info("Click 'Load Latest Labs' to retrieve laboratory results.")

    # ── TAB 5: Medical Coding Agent ───────────────────
    with tabs[4]:
        st.markdown("### 🏥 Medical Coding Agent")
        st.markdown(
            "<p style='color:rgba(255,255,255,0.4);font-size:12px'>"
            "Auto-suggest ICD-10-CM codes + SNOMED CT concepts "
            "from patient conditions</p>",
            unsafe_allow_html=True
        )
        if not has_perm(role,"coding:search"):
            st.markdown('<div class="access-denied"><p style="font-size:28px;margin:0">🔒</p><p style="color:#f87171;font-weight:700;margin:8px 0 4px">Access Denied</p><p style="color:rgba(255,255,255,0.5);font-size:13px;margin:0">Doctor or Nurse role required.</p></div>', unsafe_allow_html=True)
        else:
            if st.button("🤖 Run Medical Coding Agent",
                         type="primary",
                         use_container_width=False,
                         key="run_coding"):
                with st.spinner("Analysing patient conditions..."):
                    res = api_post("medical_coding",{
                        "patient_id":p_id,"role":role
                    }, timeout=30)
                    st.session_state.coding_results = res
                    st.rerun()

            cr = st.session_state.coding_results
            if cr:
                src = cr.get("source","")
                st.markdown(
                    f'<p style="font-size:11px;color:#60a5fa;margin:4px 0 12px">'
                    f'📡 {src}</p>',
                    unsafe_allow_html=True
                )
                col_i, col_s = st.columns(2)

                with col_i:
                    icd10 = cr.get("icd10_suggestions",[])
                    st.markdown(
                        f"<p style='font-weight:700;color:white;"
                        f"margin-bottom:8px'>🏥 ICD-10-CM Codes"
                        f" ({len(icd10)})</p>",
                        unsafe_allow_html=True
                    )
                    if icd10:
                        for s in icd10[:15]:
                            st.markdown(
                                f'<div class="icd-card">'
                                f'<span class="icd-code">{s["code"]}</span>'
                                f'<span class="icd-desc">{s["description"]}</span>'
                                f'</div>',
                                unsafe_allow_html=True
                            )
                    else:
                        st.info("No ICD-10 codes found.")

                with col_s:
                    snomed = cr.get("snomed_suggestions",[])
                    st.markdown(
                        f"<p style='font-weight:700;color:white;"
                        f"margin-bottom:8px'>🔬 SNOMED CT"
                        f" ({len(snomed)})</p>",
                        unsafe_allow_html=True
                    )
                    if snomed:
                        for c in snomed[:15]:
                            st.markdown(
                                f'<div class="snomed-card">'
                                f'<span class="snomed-id">{c["conceptId"]}</span>'
                                f'<span class="snomed-term">{c["term"]}</span><br>'
                                f'<span class="snomed-fsn">{c["fsn"]}</span>'
                                f'</div>',
                                unsafe_allow_html=True
                            )
                    else:
                        st.info("No SNOMED concepts found.")
            else:
                st.info(
                    "Click 'Run Medical Coding Agent' to automatically "
                    "suggest ICD-10 and SNOMED codes based on this "
                    "patient's active conditions."
                )

    # ── TAB 6: SNOMED Search ──────────────────────────
    with tabs[5]:
        st.markdown("### 🔎 SNOMED CT Search")
        st.markdown(
            "<p style='color:rgba(255,255,255,0.4);font-size:12px'>"
            "Live Snowstorm server · 531,000+ clinical concepts</p>",
            unsafe_allow_html=True
        )
        if not has_perm(role,"coding:search"):
            st.markdown('<div class="access-denied"><p style="font-size:28px;margin:0">🔒</p><p style="color:#f87171;font-weight:700;margin:8px 0 4px">Access Denied</p></div>', unsafe_allow_html=True)
        else:
            col1,col2,col3 = st.columns([3,1,1])
            with col1:
                snomed_term = st.text_input(
                    "Search",placeholder="e.g. hypertension, diabetes...",
                    label_visibility="collapsed",key="snomed_input"
                )
            with col2:
                snomed_limit = st.selectbox("Limit",[5,10,20],index=1,
                    label_visibility="collapsed",key="snomed_limit")
            with col3:
                search_btn = st.button("🔎 Search",type="primary",
                    use_container_width=True,key="snomed_search_btn")

            if search_btn and snomed_term:
                with st.spinner(f"Searching SNOMED CT..."):
                    res = api_post("snomed/search",{
                        "role":role,"searchTerm":snomed_term,
                        "limit":snomed_limit
                    }, timeout=15)
                    st.session_state.snomed_results = res
                    st.rerun()

            st.markdown('<p class="sec-label">Quick Search</p>',unsafe_allow_html=True)
            quick_terms = ["hypertension","diabetes","asthma",
                           "pneumonia","migraine","anxiety",
                           "obesity","anemia"]
            qc2 = st.columns(4)
            for i,term in enumerate(quick_terms):
                with qc2[i%4]:
                    if st.button(term.title(),
                                 key=f"sq_{i}",
                                 use_container_width=True):
                        with st.spinner(f"Searching..."):
                            res = api_post("snomed/search",{
                                "role":role,"searchTerm":term,"limit":10
                            }, timeout=15)
                            st.session_state.snomed_results = res
                            st.rerun()

            sr = st.session_state.snomed_results
            if sr:
                codes   = sr.get("codes",[])
                total   = sr.get("total",0)
                source  = sr.get("source","")
                exec_ms = sr.get("exec_ms",0)
                sc = "#c084fc" if "Snowstorm" in source else "#94a3b8"
                st.markdown(
                    f'<p style="font-size:11px;color:{sc};margin:8px 0">'
                    f'📡 {source} · {total} results'
                    f'{f" · {exec_ms}ms" if exec_ms else ""}</p>',
                    unsafe_allow_html=True
                )
                if codes:
                    for c in codes:
                        cid    = c.get("conceptId","")
                        active = c.get("active",True)
                        icon   = "✅" if active else "⚠️"
                        st.markdown(
                            f'<div class="snomed-card">'
                            f'{icon} <span class="snomed-id">{cid}</span>'
                            f'<span class="snomed-term">{c.get("term","")}</span><br>'
                            f'<span class="snomed-fsn">{c.get("fsn","")}</span>'
                            f'</div>',
                            unsafe_allow_html=True
                        )
                else:
                    st.info("No concepts found.")

    # ── TAB 7: FHIR R4 ───────────────────────────────
    with tabs[6]:
        st.markdown("### 🏥 FHIR R4 Integration")
        st.markdown(
            "<p style='color:rgba(255,255,255,0.4);font-size:12px'>"
            "Live HAPI FHIR R4 public sandbox · HL7 FHIR R4 standard"
            "</p>",
            unsafe_allow_html=True
        )
        if not has_perm(role,"fhir:read"):
            st.markdown('<div class="access-denied"><p style="font-size:28px;margin:0">🔒</p><p style="color:#f87171;font-weight:700;margin:8px 0 4px">Access Denied</p><p style="color:rgba(255,255,255,0.5);font-size:13px;margin:0">Doctor or Nurse role required.</p></div>', unsafe_allow_html=True)
        else:
            # FHIR status
            if st.session_state.fhir_status is None:
                try:
                    fhir_s = requests.get(
                        f"{API_URL}/fhir/status",timeout=8
                    ).json()
                    st.session_state.fhir_status = fhir_s
                except:
                    st.session_state.fhir_status = {
                        "status":"offline"
                    }

            fs = st.session_state.fhir_status or {}
            fs_online = fs.get("status") == "online"
            fs_col    = "#4ade80" if fs_online else "#f87171"
            st.markdown(
                f'<div style="background:rgba(255,255,255,0.03);'
                f'border:1px solid rgba(255,255,255,0.07);'
                f'border-radius:10px;padding:12px;margin-bottom:14px">'
                f'<p style="color:{fs_col};font-weight:700;'
                f'font-size:13px;margin:0 0 4px">'
                f'{"✅" if fs_online else "❌"} HAPI FHIR Server — '
                f'{fs.get("status","unknown").upper()}</p>'
                f'<p style="font-size:11px;color:rgba(255,255,255,0.4);margin:2px 0">'
                f'🔗 {fs.get("url","")}</p>'
                f'<p style="font-size:11px;color:rgba(255,255,255,0.4);margin:2px 0">'
                f'📋 FHIR {fs.get("fhir_version","R4")} · '
                f'{fs.get("software","HAPI FHIR")}</p>'
                f'</div>',
                unsafe_allow_html=True
            )

            # FHIR Patient Search
            st.markdown(
                "<p style='font-weight:700;color:white;"
                "margin-bottom:8px'>🔍 FHIR Patient Search</p>",
                unsafe_allow_html=True
            )
            fc1,fc2 = st.columns([3,1])
            with fc1:
                fhir_q = st.text_input(
                    "FHIR",placeholder="Search FHIR patients...",
                    label_visibility="collapsed",key="fhir_q"
                )
            with fc2:
                fhir_btn = st.button("🔍 Search",type="primary",
                    use_container_width=True,key="fhir_btn")

            if fhir_btn and fhir_q:
                with st.spinner("Querying HAPI FHIR R4..."):
                    res = api_post("fhir/patients",{
                        "role":role,"name":fhir_q
                    }, timeout=15)
                    st.session_state.fhir_patients = res
                    st.rerun()

            fp = st.session_state.fhir_patients
            if fp:
                src = fp.get("source","")
                sc  = "#60a5fa" if "FHIR" in src else "#94a3b8"
                st.markdown(
                    f'<p style="font-size:11px;color:{sc};margin:6px 0">'
                    f'📡 {src} · {fp.get("total",0)} results</p>',
                    unsafe_allow_html=True
                )
                for pt in fp.get("patients",[]):
                    st.markdown(
                        f'<div style="background:rgba(0,120,212,0.07);'
                        f'border:1px solid rgba(0,120,212,0.2);'
                        f'border-radius:8px;padding:10px 14px;margin:4px 0">'
                        f'<p style="color:white;font-weight:700;margin:0 0 3px">'
                        f'👤 {pt.get("name","Unknown")}</p>'
                        f'<p style="font-size:11px;color:rgba(255,255,255,0.45);margin:1px 0">'
                        f'🆔 {pt.get("id","")} · '
                        f'⚥ {pt.get("gender","?").title()} · '
                        f'🎂 {pt.get("birthDate","?")}</p>'
                        f'<p style="font-size:10px;color:#60a5fa;margin-top:3px">'
                        f'📡 {pt.get("source","FHIR R4")}</p>'
                        f'</div>',
                        unsafe_allow_html=True
                    )
                if not fp.get("patients"):
                    st.info("No FHIR patients found.")

            st.markdown("---")
            # Architecture table
            st.markdown(
                "<p style='font-weight:700;color:white;margin-bottom:8px'>"
                "📐 Architecture</p>",
                unsafe_allow_html=True
            )
            st.markdown("""
| Current (Demo) | Production Path |
|----------------|-----------------|
| Synthea .pkl | Live FHIR R4 EHR |
| HAPI sandbox | Hospital EHR |
| No auth | SMART on FHIR |
| CSV logs | Apache Kafka |
| ngrok | Azure APIM + VPC |
| Keyword rules | SNOMED/OMOP CDM |
            """)

    # ── TAB 8: Patient Records ────────────────────────
    with tabs[7]:
        st.markdown("### 📊 Patient Records")
        s = st.session_state.patient_summary or {}

        st.markdown(
            '<div style="display:flex;gap:6px;'
            'flex-wrap:wrap;margin-bottom:16px">'
            '<span class="pill pill-blue">💊 FDA RxNorm</span>'
            '<span class="pill pill-purple">🏥 ICD-10-CM</span>'
            '<span class="pill pill-purple">🔬 SNOMED CT</span>'
            '<span class="pill pill-green">🔒 PHI Safe</span>'
            '<span class="pill pill-yellow">⚠️ Synthea Data</span>'
            '</div>',
            unsafe_allow_html=True
        )

        c1,c2 = st.columns(2)
        with c1:
            st.markdown(
                "<p style='font-weight:700;color:white;"
                "margin-bottom:8px'>Patient Information</p>",
                unsafe_allow_html=True
            )
            st.markdown(f"""
| Field | Value |
|-------|-------|
| Name | {s.get('name',p_name)} |
| Age | {s.get('age','?')} years |
| Gender | {s.get('gender','?').title()} |
| Last Visit | {s.get('last_visit','?')} |
| Risk Score | {s.get('risk_score',0)} |
| Risk Level | {s.get('risk_overall','?')} |
            """)
        with c2:
            st.markdown(
                "<p style='font-weight:700;color:white;"
                "margin-bottom:8px'>Clinical Summary</p>",
                unsafe_allow_html=True
            )
            st.markdown(f"""
| Metric | Count |
|--------|-------|
| Active Conditions | {s.get('n_conditions',0)} |
| Medications | {s.get('n_medications',0)} |
| Drug Alerts | {s.get('n_alerts',0)} |
| Risk Score | {s.get('risk_score',0)} |
            """)

        for r in s.get("top_risks",[]):
            st.markdown(
                f'<p style="color:#fb923c;margin:3px 0">⚠️ {r}</p>',
                unsafe_allow_html=True
            )

        # Reports
        st.markdown(
            "<p style='font-weight:700;color:white;"
            "margin:14px 0 8px'>Available Reports</p>",
            unsafe_allow_html=True
        )
        REPORTS_DIR = ("/content/drive/MyDrive/"
                       "healthcare_copilot/reports")
        try:
            reports = sorted([
                f for f in os.listdir(REPORTS_DIR)
                if p_name.split()[0].lower() in f.lower()
            ], reverse=True)
            if reports:
                for rpt in reports[:5]:
                    with open(f"{REPORTS_DIR}/{rpt}","r") as rf:
                        rtext = rf.read()
                    st.download_button(
                        f"📥 {rpt}", data=rtext,
                        file_name=rpt, mime="text/plain",
                        key=f"dl_{rpt}"
                    )
            else:
                st.info("No approved reports yet.")
        except:
            st.info("Reports unavailable.")

    # ── TAB 9: Audit Log ──────────────────────────────
    with tabs[8]:
        st.markdown("### 📝 Audit Log")
        st.markdown(
            "<p style='color:rgba(255,255,255,0.4);font-size:12px'>"
            "Every action timestamped · Exportable CSV · "
            "HIPAA-ready audit trail</p>",
            unsafe_allow_html=True
        )
        if not has_perm(role,"audit:read"):
            st.markdown('<div class="access-denied"><p style="font-size:28px;margin:0">🔒</p><p style="color:#f87171;font-weight:700;margin:8px 0 4px">Access Denied</p><p style="color:rgba(255,255,255,0.5);font-size:13px;margin:0">Doctor or Admin role required.</p></div>', unsafe_allow_html=True)
        else:
            ac1,ac2 = st.columns([1,1])
            with ac1:
                if st.button("🔄 Refresh",use_container_width=True):
                    res = api_get("audit_log",
                        params={"role":role,"limit":200})
                    st.session_state.audit_entries = (
                        res.get("entries",[])
                    )
                    st.rerun()
            with ac2:
                if has_perm(role,"audit:export"):
                    try:
                        with open(
                            "/content/drive/MyDrive/"
                            "healthcare_copilot/audit_log.csv","r"
                        ) as f:
                            csv_data = f.read()
                        st.download_button(
                            "📥 Export CSV",data=csv_data,
                            file_name="audit_log.csv",
                            mime="text/csv",
                            use_container_width=True
                        )
                    except:
                        st.caption("Log unavailable")

            # Auto-load
            if not st.session_state.audit_entries:
                res = api_get("audit_log",
                    params={"role":role,"limit":200})
                st.session_state.audit_entries = (
                    res.get("entries",[])
                )

            entries = st.session_state.audit_entries
            st.markdown(
                f'<p style="font-size:12px;'
                f'color:rgba(255,255,255,0.4)">'
                f'{len(entries)} entries</p>',
                unsafe_allow_html=True
            )
            if entries:
                df = pd.DataFrame(entries)
                display_cols = [c for c in [
                    "timestamp","user_role","action",
                    "patient_name","status","execution_ms"
                ] if c in df.columns]
                st.dataframe(
                    df[display_cols],
                    use_container_width=True,
                    height=400
                )
            else:
                st.info("No audit entries yet.")
