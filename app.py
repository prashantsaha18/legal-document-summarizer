import streamlit as st
import google.generativeai as genai
import PyPDF2
import io
import time
import re
import urllib.request
from html.parser import HTMLParser

# ═══════════════════════════════════════════════════════
#  HARDCODED GEMINI API KEY
# ═══════════════════════════════════════════════════════
GEMINI_API_KEY = "AIzaSyAb8RN6LWesHwyRfrVTowhUcLBWgSORU_xz8Qes0NjMK0WBivmw"

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="LexBrief — Indian Legal AI",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Massive CSS overhaul ──────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,400;0,700;0,900;1,400;1,700&family=DM+Mono:wght@300;400;500&family=Outfit:wght@300;400;500;600;700&display=swap');

:root {
    --bg:          #080a09;
    --bg2:         #0e110e;
    --surface:     #131613;
    --panel:       #181c18;
    --panel2:      #1e231e;
    --border:      #252925;
    --border2:     #2f342f;
    --gold:        #d4a843;
    --gold2:       #f0c96a;
    --gold-dim:    #7a5f25;
    --gold-glow:   rgba(212,168,67,0.15);
    --green:       #52c97f;
    --green-dim:   #1e4a32;
    --red:         #e06060;
    --blue:        #6ba3d6;
    --text:        #ece8df;
    --text2:       #b8b4aa;
    --muted:       #6a6860;
    --mono:        'DM Mono', monospace;
    --serif:       'Playfair Display', Georgia, serif;
    --sans:        'Outfit', sans-serif;
}

*, *::before, *::after { box-sizing: border-box; }

html, body, [class*="css"] {
    font-family: var(--sans);
    background: var(--bg) !important;
    color: var(--text) !important;
}

/* ── Hide default Streamlit chrome ── */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 0 !important; max-width: 100% !important; }
.main > div { padding: 0 !important; }

/* ── Animated background grid ── */
body::before {
    content: '';
    position: fixed;
    inset: 0;
    background-image:
        linear-gradient(rgba(212,168,67,0.03) 1px, transparent 1px),
        linear-gradient(90deg, rgba(212,168,67,0.03) 1px, transparent 1px);
    background-size: 40px 40px;
    pointer-events: none;
    z-index: 0;
}

/* ══════════════════════════════════
   HERO HEADER
══════════════════════════════════ */
.hero {
    background: linear-gradient(135deg, #080a09 0%, #0d130d 40%, #111608 100%);
    border-bottom: 1px solid var(--border);
    padding: 2rem 2.5rem 1.6rem;
    position: relative;
    overflow: hidden;
}
.hero::before {
    content: '⚖';
    position: absolute;
    right: -1rem;
    top: -2rem;
    font-size: 12rem;
    opacity: 0.04;
    line-height: 1;
    pointer-events: none;
}
.hero::after {
    content: '';
    position: absolute;
    bottom: 0; left: 0; right: 0;
    height: 1px;
    background: linear-gradient(90deg, transparent, var(--gold-dim), transparent);
}
.hero-row { display: flex; align-items: center; gap: 1.5rem; flex-wrap: wrap; }
.hero-badge {
    background: var(--gold);
    color: #080a09;
    font-family: var(--mono);
    font-size: 0.6rem;
    font-weight: 500;
    letter-spacing: 2px;
    text-transform: uppercase;
    padding: 0.25rem 0.7rem;
    border-radius: 2px;
    white-space: nowrap;
}
.hero-title {
    font-family: var(--serif);
    font-weight: 900;
    font-size: 3rem;
    color: var(--gold);
    letter-spacing: -1px;
    line-height: 1;
    text-shadow: 0 0 40px rgba(212,168,67,0.3);
}
.hero-title em {
    font-style: italic;
    color: var(--gold2);
}
.hero-tagline {
    font-family: var(--sans);
    font-size: 0.9rem;
    color: var(--text2);
    font-weight: 300;
    margin-top: 0.3rem;
    letter-spacing: 0.3px;
}
.hero-stats {
    display: flex;
    gap: 2rem;
    margin-top: 1.2rem;
    padding-top: 1rem;
    border-top: 1px solid var(--border);
}
.hero-stat-val {
    font-family: var(--serif);
    font-size: 1.4rem;
    font-weight: 700;
    color: var(--gold);
}
.hero-stat-lbl {
    font-family: var(--mono);
    font-size: 0.58rem;
    color: var(--muted);
    text-transform: uppercase;
    letter-spacing: 1.5px;
}

/* ══════════════════════════════════
   SIDEBAR
══════════════════════════════════ */
section[data-testid="stSidebar"] {
    background: var(--surface) !important;
    border-right: 1px solid var(--border) !important;
    min-width: 280px !important;
}
section[data-testid="stSidebar"] > div { padding-top: 0 !important; }

.sb-header {
    padding: 1.2rem 1rem 0.8rem;
    border-bottom: 1px solid var(--border);
    margin-bottom: 0.5rem;
}
.sb-title {
    font-family: var(--mono);
    font-size: 0.62rem;
    letter-spacing: 2.5px;
    text-transform: uppercase;
    color: var(--gold);
    margin-bottom: 0.2rem;
}
.sb-subtitle {
    font-size: 0.78rem;
    color: var(--muted);
    font-family: var(--sans);
}

.sb-section {
    padding: 0.8rem 1rem;
    border-bottom: 1px solid var(--border);
}
.sb-section-title {
    font-family: var(--mono);
    font-size: 0.58rem;
    letter-spacing: 2px;
    text-transform: uppercase;
    color: var(--muted);
    margin-bottom: 0.7rem;
}

/* ── Sidebar label overrides ── */
section[data-testid="stSidebar"] label {
    color: var(--text2) !important;
    font-family: var(--sans) !important;
    font-size: 0.82rem !important;
    font-weight: 500 !important;
}
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span,
section[data-testid="stSidebar"] div {
    color: var(--text) !important;
    font-family: var(--sans) !important;
}

/* ══════════════════════════════════
   INPUTS
══════════════════════════════════ */
textarea, input[type="text"], input[type="password"], input[type="url"] {
    background: var(--panel) !important;
    border: 1px solid var(--border2) !important;
    color: var(--text) !important;
    font-family: var(--mono) !important;
    font-size: 0.82rem !important;
    border-radius: 6px !important;
    transition: all 0.2s !important;
}
textarea:focus, input:focus {
    border-color: var(--gold-dim) !important;
    box-shadow: 0 0 0 3px var(--gold-glow) !important;
    background: var(--panel2) !important;
}

/* ══════════════════════════════════
   BUTTONS
══════════════════════════════════ */
.stButton > button {
    background: linear-gradient(135deg, var(--gold) 0%, #b8902e 100%) !important;
    color: #080a09 !important;
    font-family: var(--sans) !important;
    font-weight: 700 !important;
    font-size: 0.82rem !important;
    letter-spacing: 1.5px !important;
    text-transform: uppercase !important;
    border: none !important;
    border-radius: 6px !important;
    padding: 0.6rem 1.6rem !important;
    transition: all 0.2s !important;
    box-shadow: 0 2px 12px rgba(212,168,67,0.2) !important;
}
.stButton > button:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 4px 20px rgba(212,168,67,0.35) !important;
}
.stButton > button:active { transform: translateY(0) !important; }
.stButton > button:disabled {
    background: var(--panel2) !important;
    color: var(--muted) !important;
    box-shadow: none !important;
}

/* ══════════════════════════════════
   CONTENT WRAPPER
══════════════════════════════════ */
.content-wrap {
    padding: 1.8rem 2.5rem;
    position: relative;
    z-index: 1;
}

/* ══════════════════════════════════
   CARDS & PANELS
══════════════════════════════════ */
.lex-card {
    background: var(--panel);
    border: 1px solid var(--border2);
    border-radius: 10px;
    padding: 1.6rem 1.8rem;
    margin-bottom: 1.2rem;
    position: relative;
    overflow: hidden;
}
.lex-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
    background: linear-gradient(90deg, transparent, var(--gold-dim), transparent);
}
.lex-card-title {
    font-family: var(--mono);
    font-size: 0.62rem;
    font-weight: 500;
    letter-spacing: 2.5px;
    text-transform: uppercase;
    color: var(--gold);
    margin-bottom: 1rem;
    display: flex;
    align-items: center;
    gap: 0.5rem;
}
.lex-card-title::after {
    content: '';
    flex: 1;
    height: 1px;
    background: var(--border);
}
.lex-card-body {
    font-family: var(--sans);
    font-size: 0.95rem;
    line-height: 1.8;
    color: var(--text);
}

/* ── Upload zone ── */
[data-testid="stFileUploader"] {
    background: var(--panel) !important;
    border: 2px dashed var(--border2) !important;
    border-radius: 10px !important;
    transition: all 0.2s !important;
}
[data-testid="stFileUploader"]:hover {
    border-color: var(--gold-dim) !important;
    background: var(--panel2) !important;
}

/* ══════════════════════════════════
   METRIC BOXES
══════════════════════════════════ */
.metric-row {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 0.8rem;
    margin: 1rem 0;
}
.metric-box {
    background: var(--panel2);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 0.9rem 0.8rem;
    text-align: center;
    position: relative;
    overflow: hidden;
}
.metric-box::after {
    content: '';
    position: absolute;
    bottom: 0; left: 20%; right: 20%;
    height: 1px;
    background: var(--gold-dim);
}
.metric-val {
    font-family: var(--serif);
    font-size: 1.7rem;
    font-weight: 700;
    color: var(--gold);
    line-height: 1;
}
.metric-lbl {
    font-family: var(--mono);
    font-size: 0.55rem;
    color: var(--muted);
    text-transform: uppercase;
    letter-spacing: 1.5px;
    margin-top: 0.3rem;
}

/* ══════════════════════════════════
   TAGS / PILLS
══════════════════════════════════ */
.tag {
    display: inline-flex;
    align-items: center;
    gap: 0.3rem;
    font-family: var(--mono);
    font-size: 0.65rem;
    padding: 0.22rem 0.6rem;
    border-radius: 4px;
    margin: 0.15rem;
    background: var(--surface);
    border: 1px solid var(--border2);
    color: var(--muted);
    letter-spacing: 0.5px;
}
.tag-gold  { border-color: var(--gold-dim); color: var(--gold); background: rgba(212,168,67,0.06); }
.tag-green { border-color: var(--green-dim); color: var(--green); background: rgba(82,201,127,0.06); }
.tag-blue  { border-color: #2a4a6a; color: var(--blue); background: rgba(107,163,214,0.06); }

/* ══════════════════════════════════
   SELECT / RADIO / SLIDER
══════════════════════════════════ */
.stSelectbox > div > div {
    background: var(--panel) !important;
    border: 1px solid var(--border2) !important;
    color: var(--text) !important;
    border-radius: 6px !important;
    font-size: 0.85rem !important;
}
.stSelectbox > div > div:hover { border-color: var(--gold-dim) !important; }

.stRadio > div { gap: 0.5rem !important; }
.stRadio label {
    color: var(--text2) !important;
    font-family: var(--sans) !important;
    font-size: 0.84rem !important;
    background: var(--panel) !important;
    border: 1px solid var(--border) !important;
    border-radius: 6px !important;
    padding: 0.35rem 0.8rem !important;
    cursor: pointer !important;
    transition: all 0.15s !important;
}
.stRadio label:hover { border-color: var(--gold-dim) !important; color: var(--text) !important; }

.stSlider [data-baseweb="slider"] { padding: 0 !important; }
.stSlider [data-testid="stThumbValue"] {
    font-family: var(--mono) !important;
    color: var(--gold) !important;
    font-size: 0.7rem !important;
}

/* ══════════════════════════════════
   EXPANDER
══════════════════════════════════ */
details {
    background: var(--surface) !important;
    border: 1px solid var(--border) !important;
    border-radius: 8px !important;
    padding: 0 !important;
    overflow: hidden !important;
}
details summary {
    color: var(--text2) !important;
    font-family: var(--sans) !important;
    font-size: 0.82rem !important;
    font-weight: 500 !important;
    padding: 0.7rem 1rem !important;
    cursor: pointer !important;
}
details summary:hover { color: var(--gold) !important; }
details > div { padding: 0 1rem 1rem !important; }

/* ══════════════════════════════════
   SPINNER
══════════════════════════════════ */
.stSpinner > div > div {
    border-color: var(--gold) transparent transparent transparent !important;
}

/* ══════════════════════════════════
   DOWNLOAD BUTTON
══════════════════════════════════ */
[data-testid="stDownloadButton"] > button {
    background: transparent !important;
    color: var(--gold) !important;
    border: 1px solid var(--gold-dim) !important;
    font-family: var(--sans) !important;
    font-weight: 600 !important;
    font-size: 0.78rem !important;
    letter-spacing: 1px !important;
    border-radius: 6px !important;
    box-shadow: none !important;
    text-transform: uppercase !important;
}
[data-testid="stDownloadButton"] > button:hover {
    background: var(--gold-glow) !important;
    border-color: var(--gold) !important;
    transform: none !important;
    box-shadow: none !important;
}

/* ══════════════════════════════════
   INFO / SUCCESS / ERROR
══════════════════════════════════ */
[data-testid="stAlert"] {
    background: var(--panel) !important;
    border: 1px solid var(--border2) !important;
    border-radius: 8px !important;
    font-family: var(--sans) !important;
}

/* ══════════════════════════════════
   SECTION HEADINGS
══════════════════════════════════ */
.section-head {
    display: flex;
    align-items: center;
    gap: 0.7rem;
    margin-bottom: 1.2rem;
}
.section-head-text {
    font-family: var(--serif);
    font-size: 1.15rem;
    font-weight: 700;
    color: var(--text);
    font-style: italic;
}
.section-head-line {
    flex: 1;
    height: 1px;
    background: linear-gradient(90deg, var(--border2), transparent);
}
.section-head-num {
    font-family: var(--mono);
    font-size: 0.6rem;
    color: var(--gold);
    letter-spacing: 1px;
}

/* ══════════════════════════════════
   RESULT AREA
══════════════════════════════════ */
.result-container {
    background: var(--panel);
    border: 1px solid var(--border2);
    border-radius: 10px;
    overflow: hidden;
}
.result-topbar {
    background: var(--panel2);
    border-bottom: 1px solid var(--border);
    padding: 0.7rem 1.2rem;
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 0.5rem;
}
.result-topbar-label {
    font-family: var(--mono);
    font-size: 0.62rem;
    color: var(--gold);
    letter-spacing: 2px;
    text-transform: uppercase;
}
.result-body {
    padding: 1.8rem 2rem;
    font-family: var(--sans);
    font-size: 0.92rem;
    line-height: 1.85;
    color: var(--text);
}
.result-body h1, .result-body h2, .result-body h3 {
    font-family: var(--serif);
    color: var(--gold2);
}
.result-body strong { color: var(--text); }
.result-body em { color: var(--text2); }

/* ══════════════════════════════════
   STATUS DOT
══════════════════════════════════ */
.status-dot {
    width: 7px; height: 7px;
    border-radius: 50%;
    display: inline-block;
    margin-right: 0.4rem;
}
.dot-green { background: var(--green); box-shadow: 0 0 6px var(--green); animation: pulse 2s infinite; }
.dot-gold  { background: var(--gold); }
.dot-muted { background: var(--muted); }

@keyframes pulse {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.4; }
}

/* ══════════════════════════════════
   KANOON FETCH
══════════════════════════════════ */
.fetch-bar {
    display: flex;
    gap: 0.6rem;
    align-items: flex-end;
}
.fetch-bar > div:first-child { flex: 1; }

/* ══════════════════════════════════
   CAPTION / HELPER TEXT
══════════════════════════════════ */
.stCaption, small {
    font-family: var(--mono) !important;
    font-size: 0.65rem !important;
    color: var(--muted) !important;
}

/* ══════════════════════════════════
   SCROLL AREA FOR PREVIEW
══════════════════════════════════ */
.preview-text {
    background: var(--bg2);
    border: 1px solid var(--border);
    border-radius: 6px;
    padding: 1rem;
    font-family: var(--mono);
    font-size: 0.72rem;
    color: var(--text2);
    line-height: 1.6;
    max-height: 200px;
    overflow-y: auto;
    white-space: pre-wrap;
    word-break: break-word;
}

/* ══════════════════════════════════
   FOOTER
══════════════════════════════════ */
.lex-footer {
    margin-top: 3rem;
    padding: 1.5rem 2.5rem;
    border-top: 1px solid var(--border);
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 0.5rem;
}
.footer-left {
    font-family: var(--serif);
    font-style: italic;
    font-size: 0.85rem;
    color: var(--muted);
}
.footer-right {
    font-family: var(--mono);
    font-size: 0.6rem;
    color: var(--border2);
    letter-spacing: 1px;
    text-transform: uppercase;
}

/* ══════════════════════════════════
   COLUMNS SPACING
══════════════════════════════════ */
[data-testid="stHorizontalBlock"] { gap: 2rem !important; }
</style>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
#  HERO HEADER
# ══════════════════════════════════════════════════════════════════════════════
st.markdown("""
<div class="hero">
  <div class="hero-row">
    <div>
      <div style="display:flex;align-items:center;gap:0.8rem;margin-bottom:0.5rem;">
        <span class="hero-badge">AI · Legal · India</span>
        <span style="font-family:var(--mono);font-size:0.6rem;color:var(--muted);">
          <span class="status-dot dot-green"></span>GEMINI 1.5 FLASH · ACTIVE
        </span>
      </div>
      <div class="hero-title">Lex<em>Brief</em></div>
      <div class="hero-tagline">
        Indian Court Judgement Summarizer &nbsp;·&nbsp; Supreme Court · High Courts · Tribunals
      </div>
    </div>
  </div>
  <div class="hero-stats">
    <div>
      <div class="hero-stat-val">5</div>
      <div class="hero-stat-lbl">Summary Types</div>
    </div>
    <div>
      <div class="hero-stat-val">28K</div>
      <div class="hero-stat-lbl">Token Context</div>
    </div>
    <div>
      <div class="hero-stat-val">10+</div>
      <div class="hero-stat-lbl">Legal Domains</div>
    </div>
    <div>
      <div class="hero-stat-val">∞</div>
      <div class="hero-stat-lbl">Judgements</div>
    </div>
  </div>
</div>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
#  BACKEND FUNCTIONS
# ══════════════════════════════════════════════════════════════════════════════
@st.cache_resource
def get_model():
    genai.configure(api_key=GEMINI_API_KEY)
    return genai.GenerativeModel("gemini-1.5-flash")

def extract_pdf_text(uploaded_file):
    reader = PyPDF2.PdfReader(io.BytesIO(uploaded_file.read()))
    pages = [page.extract_text() for page in reader.pages if page.extract_text()]
    return "\n\n".join(p.strip() for p in pages)

def compute_stats(text):
    words = len(text.split())
    sentences = max(1, len(re.split(r'[.!?]+', text)))
    pages = max(1, round(words / 250))
    return words, sentences, pages

def extract_citations(text):
    patterns = [
        r'\(\d{4}\)\s+\d+\s+SCC\s+\d+',
        r'AIR\s+\d{4}\s+SC[A-Z]*\s+\d+',
        r'\d{4}\s+SCR\s+\d+',
        r'ILR\s+\d{4}\s+\w+\s+\d+',
        r'\(\d{4}\)\s+\d+\s+SCR\s+\d+',
    ]
    found = []
    for p in patterns:
        found.extend(re.findall(p, text, re.IGNORECASE))
    return list(dict.fromkeys(found))[:12]

def build_prompt(text, summary_type, output_format, compression, domain):
    comp_map = {1:"very detailed (800+ words)", 2:"detailed (500 words)",
                3:"moderate (300 words)", 4:"concise (150 words)", 5:"ultra-concise (75 words)"}
    fmt_map = {
        "Structured Sections": "Use clearly labeled bold headings for each section.",
        "Narrative Prose": "Write as connected flowing paragraphs without bullets.",
        "Bullet Points": "Use bullet points and numbered sub-lists throughout.",
    }
    type_map = {
        "Comprehensive Legal Brief": """Produce a complete legal brief covering all 9 sections:
1. **CASE IDENTITY** — Full citation, court, bench composition, date of judgement
2. **FACTS** — Key factual background in numbered sequence
3. **ISSUES** — Legal questions framed before the court
4. **ARGUMENTS** — Petitioner/Appellant arguments vs Respondent arguments
5. **STATUTES & PRECEDENTS** — All cited legislation and case law
6. **RATIO DECIDENDI** — The binding legal principle(s) laid down
7. **OBITER DICTA** — Significant non-binding judicial observations
8. **HOLDING & DIRECTIONS** — Final decision and specific directions
9. **SIGNIFICANCE** — Precedential value and impact on Indian law""",

        "Quick Digest (3 paragraphs)": "Summarize in exactly 3 paragraphs: ①Facts & Issues ②Court's Reasoning ③Decision & Legal Impact.",

        "Headnotes Only": "Draft 6–8 numbered headnotes in SCC/AIR reporter style. Each headnote states one legal proposition established, with the relevant statute or prior case referenced.",

        "Ratio Decidendi Focus": "Identify ONLY the ratio decidendi — the binding rule of law. Explicitly distinguish it from obiter dicta. Quote the operative paragraph number if ascertainable.",

        "Obiter Dicta Extraction": "Extract all significant obiter dicta statements. For each: state the observation, its approximate location in the judgement, and its potential significance for future cases.",
    }
    domain_str = "" if domain == "Auto-detect" else f"This is a {domain} matter. "
    return f"""You are a senior Indian legal analyst and law reporter with 20 years of experience summarizing judgements from the Supreme Court of India, High Courts, and Tribunals.
{domain_str}
TASK: {summary_type}
LENGTH: {comp_map[compression]}
FORMAT: {fmt_map[output_format]}

INSTRUCTIONS:
{type_map[summary_type]}

Critical rules:
- Use formal legal English appropriate for Indian courts
- Preserve citation formats exactly (AIR, SCC, SCR, Manu, etc.)
- Use correct Indian legal terminology (locus standi, writ petition, SLP, etc.)
- Flag unclear portions with [UNCLEAR]
- If the document is NOT a legal judgement, clearly state that and describe what it is

DOCUMENT TEXT:
\"\"\"
{text[:28000]}
\"\"\"

Begin the {summary_type} now:"""

def do_summarize(text, summary_type, output_format, compression, domain):
    model = get_model()
    prompt = build_prompt(text, summary_type, output_format, compression, domain)
    response = model.generate_content(prompt)
    return response.text

def fetch_kanoon(url):
    class TextExtractor(HTMLParser):
        def __init__(self):
            super().__init__()
            self.result, self._skip = [], False
            self.skip_tags = {"script","style","nav","header","footer","noscript"}
        def handle_starttag(self, tag, attrs):
            if tag in self.skip_tags: self._skip = True
        def handle_endtag(self, tag):
            if tag in self.skip_tags: self._skip = False
        def handle_data(self, data):
            if not self._skip and data.strip():
                self.result.append(data.strip())
    req = urllib.request.Request(url, headers={"User-Agent":"Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=15) as r:
        html = r.read().decode("utf-8", errors="ignore")
    parser = TextExtractor()
    parser.feed(html)
    return "\n".join(parser.result)

# ══════════════════════════════════════════════════════════════════════════════
#  SIDEBAR CONTROLS
# ══════════════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("""
    <div class="sb-header">
      <div class="sb-title">⚙ Configuration</div>
      <div class="sb-subtitle">Tune your analysis parameters</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="sb-section"><div class="sb-section-title">Summary Type</div>', unsafe_allow_html=True)
    summary_type = st.selectbox("Type", [
        "Comprehensive Legal Brief",
        "Quick Digest (3 paragraphs)",
        "Headnotes Only",
        "Ratio Decidendi Focus",
        "Obiter Dicta Extraction",
    ], label_visibility="collapsed")
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="sb-section"><div class="sb-section-title">Output Format</div>', unsafe_allow_html=True)
    output_format = st.radio("Format", ["Structured Sections","Narrative Prose","Bullet Points"],
                              label_visibility="collapsed")
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="sb-section"><div class="sb-section-title">Compression Level</div>', unsafe_allow_html=True)
    compression = st.slider("", 1, 5, 3, label_visibility="collapsed",
        help="1=Very Detailed · 5=Ultra Concise")
    comp_labels = {1:"Very Detailed",2:"Detailed",3:"Moderate",4:"Concise",5:"Ultra Concise"}
    st.markdown(f'<div style="font-family:var(--mono);font-size:0.62rem;color:var(--gold);text-align:center;">{comp_labels[compression]}</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="sb-section"><div class="sb-section-title">Legal Domain</div>', unsafe_allow_html=True)
    domain = st.selectbox("Domain", [
        "Auto-detect",
        "Constitutional Law",
        "Criminal Law (IPC/CrPC/BNS)",
        "Civil Law (CPC)",
        "Corporate / Company Law",
        "Intellectual Property (Patents/TM/Copyright)",
        "Labour & Employment",
        "Tax & Revenue",
        "Environmental Law",
        "Family & Succession",
        "Land Acquisition & Property",
        "Administrative / Service Law",
        "Banking & Finance",
    ], label_visibility="collapsed")
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("""
    <div style="padding:1rem;margin-top:0.5rem;">
      <div style="font-family:var(--mono);font-size:0.6rem;color:var(--border2);line-height:1.8;text-transform:uppercase;letter-spacing:1px;">
        ⚠ Educational use only<br>
        Not a substitute for legal advice<br>
        Verify all citations independently<br>
        <br>
        <span style="color:var(--gold-dim);">Powered by Gemini 1.5 Flash</span>
      </div>
    </div>
    """, unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
#  MAIN CONTENT
# ══════════════════════════════════════════════════════════════════════════════
st.markdown('<div class="content-wrap">', unsafe_allow_html=True)

col1, col2 = st.columns([1, 1], gap="large")

# ── LEFT COLUMN: INPUT ──────────────────────────────────────────────────────
with col1:
    st.markdown("""
    <div class="section-head">
      <span class="section-head-num">01</span>
      <span class="section-head-text">Load Judgement</span>
      <span class="section-head-line"></span>
    </div>
    """, unsafe_allow_html=True)

    input_method = st.radio("Source", ["📄 Upload PDF","📋 Paste Text","🔗 Indian Kanoon URL"],
                            horizontal=True, label_visibility="collapsed")

    doc_text = ""

    # ── PDF Upload ──
    if input_method == "📄 Upload PDF":
        uploaded = st.file_uploader(
            "Drop your PDF judgement here",
            type=["pdf"],
            help="Supports scanned PDFs with embedded text. Max 50 MB."
        )
        if uploaded:
            with st.spinner("Extracting text…"):
                doc_text = extract_pdf_text(uploaded)
            if doc_text:
                words, sentences, pages = compute_stats(doc_text)
                st.markdown(f"""
                <div class="metric-row">
                  <div class="metric-box">
                    <div class="metric-val">{pages}</div>
                    <div class="metric-lbl">Est. Pages</div>
                  </div>
                  <div class="metric-box">
                    <div class="metric-val">{words:,}</div>
                    <div class="metric-lbl">Words</div>
                  </div>
                  <div class="metric-box">
                    <div class="metric-val">{sentences:,}</div>
                    <div class="metric-lbl">Sentences</div>
                  </div>
                </div>
                """, unsafe_allow_html=True)

                citations = extract_citations(doc_text)
                if citations:
                    st.markdown('<div class="lex-card"><div class="lex-card-title">Detected Citations</div>', unsafe_allow_html=True)
                    tags = "".join(f'<span class="tag tag-gold">{c}</span>' for c in citations)
                    st.markdown(tags + "</div>", unsafe_allow_html=True)

                with st.expander("Preview extracted text"):
                    st.markdown(f'<div class="preview-text">{doc_text[:2000]}{"…" if len(doc_text)>2000 else ""}</div>', unsafe_allow_html=True)
            else:
                st.error("Could not extract text. The PDF may be image-only (scanned). Try copying text and using Paste mode.")

    # ── Paste Text ──
    elif input_method == "📋 Paste Text":
        doc_text = st.text_area(
            "Paste judgement text",
            height=350,
            placeholder="Paste the full text of the judgement here…\n\nYou can copy text directly from indiankanoon.org, SCC Online, Manupatra, or any legal database.",
            label_visibility="collapsed",
            key="paste_area"
        )
        if doc_text:
            words, sentences, pages = compute_stats(doc_text)
            st.markdown(f"""
            <div style="display:flex;gap:0.5rem;flex-wrap:wrap;margin-top:0.5rem;">
              <span class="tag tag-green">✓ {words:,} words loaded</span>
              <span class="tag">{pages} est. pages</span>
              <span class="tag">{sentences:,} sentences</span>
            </div>
            """, unsafe_allow_html=True)

    # ── Kanoon URL ──
    else:
        st.markdown('<div class="lex-card"><div class="lex-card-title">Fetch from Indian Kanoon</div>', unsafe_allow_html=True)
        url = st.text_input(
            "URL",
            placeholder="https://indiankanoon.org/doc/XXXXXXX/",
            label_visibility="collapsed",
            key="kanoon_url"
        )
        fetch_btn = st.button("⬇ Fetch Judgement", use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

        if fetch_btn and url:
            with st.spinner("Fetching from Indian Kanoon…"):
                try:
                    doc_text = fetch_kanoon(url)
                    st.session_state["kanoon_text"] = doc_text
                    words, *_ = compute_stats(doc_text)
                    st.success(f"✓ Fetched {words:,} words successfully.")
                except Exception as e:
                    st.error(f"Fetch failed: {e}")

        if "kanoon_text" in st.session_state and not doc_text:
            doc_text = st.session_state["kanoon_text"]

# ── RIGHT COLUMN: OUTPUT ─────────────────────────────────────────────────────
with col2:
    st.markdown("""
    <div class="section-head">
      <span class="section-head-num">02</span>
      <span class="section-head-text">AI Analysis</span>
      <span class="section-head-line"></span>
    </div>
    """, unsafe_allow_html=True)

    run = st.button(
        "⚖  Generate Legal Summary",
        disabled=not doc_text,
        use_container_width=True
    )

    if not doc_text:
        st.markdown("""
        <div class="lex-card" style="text-align:center;padding:3rem 2rem;">
          <div style="font-size:3rem;opacity:0.2;margin-bottom:1rem;">⚖</div>
          <div style="font-family:var(--serif);font-style:italic;font-size:1rem;color:var(--muted);">
            Load a judgement on the left to begin analysis
          </div>
          <div style="margin-top:1rem;font-family:var(--mono);font-size:0.62rem;color:var(--border2);">
            PDF · Paste · Indian Kanoon URL
          </div>
        </div>
        """, unsafe_allow_html=True)

    if run and doc_text:
        try:
            with st.spinner("Analysing judgement with Gemini…"):
                t0 = time.time()
                result = do_summarize(doc_text, summary_type, output_format, compression, domain)
                elapsed = time.time() - t0
            st.session_state["last_result"] = result
            st.session_state["last_doc"] = doc_text
            st.session_state["last_type"] = summary_type
            st.session_state["last_elapsed"] = elapsed

        except Exception as e:
            st.error(f"Error generating summary: {e}")

    # Show result if available
    if "last_result" in st.session_state:
        result = st.session_state["last_result"]
        elapsed = st.session_state.get("last_elapsed", 0)
        s_words, *_ = compute_stats(result)
        orig_words, *_ = compute_stats(st.session_state.get("last_doc", result))
        reduction = max(0, round((1 - s_words / max(orig_words, 1)) * 100))

        st.markdown(f"""
        <div class="result-container">
          <div class="result-topbar">
            <span class="result-topbar-label">
              <span class="status-dot dot-green"></span>
              {st.session_state.get('last_type', summary_type)}
            </span>
            <div style="display:flex;gap:0.4rem;flex-wrap:wrap;">
              <span class="tag tag-green">✓ {s_words} words</span>
              <span class="tag tag-gold">↓ {reduction}% compression</span>
              <span class="tag">{elapsed:.1f}s</span>
            </div>
          </div>
          <div class="result-body">
        """, unsafe_allow_html=True)
        st.markdown(result)
        st.markdown("</div></div>", unsafe_allow_html=True)

        c1, c2 = st.columns(2)
        with c1:
            st.download_button(
                "⬇ Download as .txt",
                data=result,
                file_name="lexbrief_summary.txt",
                mime="text/plain",
                use_container_width=True
            )
        with c2:
            header = f"LexBrief Summary — {st.session_state.get('last_type','')}\n{'='*60}\n\n"
            st.download_button(
                "⬇ Download as .md",
                data=header + result,
                file_name="lexbrief_summary.md",
                mime="text/markdown",
                use_container_width=True
            )

        # ── Follow-up Q&A ──────────────────────────────────────────────────
        st.markdown("""
        <div style="margin-top:1.5rem;">
        <div class="section-head">
          <span class="section-head-num">03</span>
          <span class="section-head-text">Ask the Judgement</span>
          <span class="section-head-line"></span>
        </div>
        </div>
        """, unsafe_allow_html=True)

        question = st.text_input(
            "Question",
            placeholder="e.g. What sections of IPC were applied? Who were the judges? What relief was granted?",
            label_visibility="collapsed",
            key="qa_input"
        )
        ask = st.button("Ask →", key="ask_btn")

        if ask and question:
            with st.spinner("Consulting the judgement…"):
                model = get_model()
                qa_prompt = f"""You are a senior Indian legal analyst. Answer this specific question about the court judgement below.

QUESTION: {question}

SUMMARY (already generated):
{result[:3000]}

ORIGINAL JUDGEMENT TEXT (excerpt):
{st.session_state.get('last_doc','')[:12000]}

Instructions:
- Answer directly and precisely in 1–4 paragraphs
- Cite paragraph numbers or page references if available
- Use formal legal terminology
- If the answer cannot be determined from the text, clearly say so"""
                qa_resp = model.generate_content(qa_prompt)

            st.markdown(f"""
            <div class="lex-card">
              <div class="lex-card-title">Answer</div>
              <div class="lex-card-body">{qa_resp.text}</div>
            </div>
            """, unsafe_allow_html=True)

st.markdown('</div>', unsafe_allow_html=True)  # close content-wrap

# ══════════════════════════════════════════════════════════════════════════════
#  FOOTER
# ══════════════════════════════════════════════════════════════════════════════
st.markdown("""
<div class="lex-footer">
  <div class="footer-left">
    "Law is reason, free from passion." &nbsp;— Aristotle
  </div>
  <div class="footer-right">
    LexBrief · Gemini 1.5 Flash · For Educational Use Only · Not Legal Advice
  </div>
</div>
""", unsafe_allow_html=True)
