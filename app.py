
import streamlit as st
import plotly.graph_objects as go
from google import genai

st.set_page_config(
    page_title="F1 PitWall | Race Intelligence",
    page_icon="🏁",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ---------- DESIGN SYSTEM ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');

:root {
    --bg: #0b0d10;
    --panel: #12161b;
    --panel2: #171c22;
    --line: #252c34;
    --muted: #87919d;
    --white: #f0f2f4;
    --red: #ed3345;
    --green: #7bc6a4;
}

.stApp {
    background: var(--bg);
    color: var(--white);
    font-family: 'DM Sans', sans-serif;
}

.block-container {
    max-width: 1500px;
    padding: 2rem 3rem 3rem;
}

h1, h2, h3 {
    font-family: 'Space Grotesk', sans-serif !important;
    letter-spacing: -0.6px;
}

#MainMenu, footer, header {
    visibility: hidden;
}

[data-testid="stSidebar"] { display: none; }

[data-testid="stSidebar"] .block-container {
    padding: 2rem 1.2rem;
}

[data-testid="stSidebar"] label,
[data-testid="stSidebar"] p {
    color: #b6bec7 !important;
}

[data-testid="stMetric"] {
    background: transparent;
    border: none;
    padding: 0;
}

[data-testid="stMetricLabel"] {
    color: var(--muted) !important;
    font-family: 'DM Mono', monospace;
    font-size: 10px;
    text-transform: uppercase;
    letter-spacing: 1px;
}

[data-testid="stMetricValue"] {
    color: var(--white) !important;
    font-family: 'Space Grotesk', sans-serif;
    font-size: 25px;
}

[data-testid="stVerticalBlockBorderWrapper"] {
    background: var(--panel);
    border: 1px solid var(--line);
    border-radius: 10px;
}

.stTextInput input, .stNumberInput input,
.stSelectbox div[data-baseweb="select"] {
    background: #171c22 !important;
    border-color: #303943 !important;
    color: var(--white) !important;
}

.stButton > button {
    background: var(--red);
    color: white;
    border: 1px solid var(--red);
    border-radius: 5px;
    min-height: 42px;
    font-family: 'DM Sans', sans-serif;
    font-weight: 700;
    letter-spacing: .4px;
    transition: .2s;
}

.stButton > button:hover {
    background: #c92537;
    border-color: #c92537;
    color: white;
}

.stTabs [data-baseweb="tab-list"] {
    gap: 24px;
    border-bottom: 1px solid var(--line);
}

.stTabs [data-baseweb="tab"] {
    color: var(--muted);
    font-weight: 600;
    background: transparent;
}

.stTabs [aria-selected="true"] {
    color: white !important;
    border-bottom: 2px solid var(--red) !important;
}

label {
    color: #b6bec7 !important;
    font-size: 12px !important;
}

hr {
    border-color: var(--line);
}

.small-label {
    font-family: 'DM Mono', monospace;
    color: var(--muted);
    font-size: 10px;
    letter-spacing: 1.4px;
    text-transform: uppercase;
}

.page-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 32px;
    font-weight: 700;
    color: var(--white);
    letter-spacing: -1.2px;
    margin-bottom: 2px;
}

.page-subtitle {
    color: var(--muted);
    font-size: 13px;
}

.panel-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 16px;
    font-weight: 600;
    color: var(--white);
    margin-bottom: 4px;
}

.panel-caption {
    color: var(--muted);
    font-size: 11px;
    margin-bottom: 16px;
}

.data-card {
    background: var(--panel);
    border: 1px solid var(--line);
    border-radius: 9px;
    padding: 16px 18px;
    min-height: 92px;
}

.data-card .label {
    color: var(--muted);
    font-family: 'DM Mono', monospace;
    font-size: 9px;
    letter-spacing: 1.1px;
    text-transform: uppercase;
}

.data-card .value {
    color: var(--white);
    font-family: 'Space Grotesk', sans-serif;
    font-size: 23px;
    font-weight: 600;
    margin-top: 8px;
}

.data-card .note {
    color: var(--muted);
    font-size: 10px;
    margin-top: 2px;
}

.red-text { color: var(--red) !important; }

.status-dot {
    display: inline-block;
    height: 7px;
    width: 7px;
    border-radius: 50%;
    background: var(--green);
    margin-right: 7px;
}

div[data-testid="stAlert"] {
    border-radius: 7px;
}


/* INTERACTIVE WORKSPACE NAVIGATION */
[data-testid="stSidebar"] [role="radiogroup"] {
    gap: 9px;
}

[data-testid="stSidebar"] [role="radiogroup"] > label {
    background: #171c23;
    border: 1px solid transparent;
    border-radius: 9px;
    padding: 11px 13px;
    transition: background 180ms ease, border-color 180ms ease,
                transform 180ms ease, box-shadow 180ms ease;
    cursor: pointer;
}

[data-testid="stSidebar"] [role="radiogroup"] > label:hover {
    background: #242b35;
    border-color: #3a424d;
    transform: translateX(3px);
}

[data-testid="stSidebar"] [role="radiogroup"] > label:has(input:checked) {
    background: linear-gradient(100deg, #382027, #201a20);
    border: 1px solid #73323d;
    box-shadow: inset 3px 0 0 #ed3345, 0 4px 16px rgba(237, 51, 69, 0.08);
    transform: translateX(2px);
}

[data-testid="stSidebar"] [role="radiogroup"] > label:has(input:checked) p {
    color: #ffffff !important;
    font-weight: 700;
}

[data-testid="stSidebar"] [role="radiogroup"] > label p {
    font-size: 13px;
    transition: color 180ms ease;
}

.stButton > button {
    transition: transform 180ms ease, box-shadow 180ms ease,
                background 180ms ease;
}

.stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 5px 18px rgba(237, 51, 69, 0.22);
}



/* WORKSPACE VISUAL SYSTEM — shared by all engineering stations */
[data-testid="stAppViewContainer"] { background:#0b0d10; }
[data-testid="stMainBlockContainer"] { padding-top:1.35rem; }
.stSelectbox, .stNumberInput, .stSlider, .stTextInput, .stTextArea { margin-bottom:.35rem; }
[data-testid="stForm"] { background:linear-gradient(145deg,#151a20,#101419); border:1px solid #303943; border-radius:12px; padding:20px 20px 12px; }
[data-testid="stDataFrame"] { border:1px solid #303943; border-radius:9px; overflow:hidden; }
[data-testid="stMetric"] { background:linear-gradient(145deg,#171c22,#11151a); border:1px solid #303943; border-radius:9px; padding:14px 16px; min-height:94px; }
[data-testid="stMetricDelta"] { font-family:'DM Mono',monospace; }
.stTabs [data-baseweb="tab-list"] { background:#11161c; border:1px solid #2c333c; border-radius:9px; padding:5px; gap:5px; }
.stTabs [data-baseweb="tab"] { border-radius:6px; padding:9px 15px; }
.stTabs [aria-selected="true"] { background:#302027 !important; border:1px solid #71333e !important; }
[data-testid="stChatMessage"] { border:1px solid #2d3540; border-radius:12px; background:#141920; padding:14px 16px; }
[data-testid="stChatInput"] { border:1px solid #444d59; border-radius:10px; }
[data-testid="stExpander"] { border:1px solid #303943; border-radius:9px; background:#12171d; }
.workspace-hero { position:relative; overflow:hidden; border:1px solid #343b45; border-radius:12px; padding:23px 25px; margin:8px 0 19px; background:radial-gradient(ellipse at 88% 40%,rgba(237,51,69,.15),transparent 34%),linear-gradient(110deg,#191e25,#101419 70%,#1a1115); }
.workspace-hero:before { content:''; position:absolute; top:0; left:0; height:3px; width:100%; background:linear-gradient(90deg,#ed3345 0 26%,transparent 76%); }
.workspace-hero .eyebrow { font:10px 'DM Mono',monospace; letter-spacing:2px; color:#aab4bf; text-transform:uppercase; }
.workspace-hero h1 { font:700 clamp(29px,3.2vw,43px) 'Space Grotesk',sans-serif; letter-spacing:-1.6px; margin:10px 0 5px; color:#f1f3f5; }
.workspace-hero p { color:#9da8b4; font-size:12px; margin:0; max-width:760px; line-height:1.65; }
.workspace-hero .hero-code { position:absolute; right:22px; bottom:17px; font:10px 'DM Mono',monospace; letter-spacing:1.5px; color:#727e8b; }
.section-kicker { font:10px 'DM Mono',monospace; letter-spacing:1.7px; color:#e18b95; text-transform:uppercase; margin:4px 0 6px; }
.section-heading { font:600 20px 'Space Grotesk',sans-serif; color:#edf0f3; margin:0 0 3px; }
.section-note { font-size:11px; color:#87919d; margin-bottom:12px; }
.engineer-banner { border:1px solid #3a414b; border-left:3px solid #ed3345; border-radius:10px; padding:16px 18px; background:linear-gradient(110deg,#191e25,#12161c); margin:13px 0 18px; }
.engineer-banner strong { display:block; font:600 18px 'Space Grotesk',sans-serif; color:#f1f3f5; margin:5px 0; }
.engineer-banner span { color:#929eaa; font-size:11px; }

</style>
""", unsafe_allow_html=True)


# ---------- APP STATE & NAVIGATION ----------
if "workspace" not in st.session_state:
    st.session_state["workspace"] = "Home"

page = st.session_state["workspace"]


def navigate_to(destination):
    st.session_state["workspace"] = destination


# ---------- GLOBAL HEADER ----------
st.markdown("""
<div style="display:flex;justify-content:space-between;align-items:center;
 border-bottom:1px solid #252c34;padding-bottom:15px;margin-bottom:20px;">
  <div>
    <div style="font-family:Space Grotesk;font-size:23px;font-weight:700;">
      PITWALL<span style="color:#ed3345;">.</span>
    </div>
    <div class="small-label">RACE INTELLIGENCE SYSTEM</div>
  </div>
  <div style="font-family:DM Mono;font-size:10px;color:#87919d;">
    <span class="status-dot"></span> HISTORICAL DATA / ANALYSIS MODE
  </div>
</div>
""", unsafe_allow_html=True)

# Keep the credential in a non-widget session key so it remains available
# to the AI Race Engineer after navigating away from Strategy Lab.
if "gemini_api_key" not in st.session_state:
    st.session_state["gemini_api_key"] = ""


def save_strategy_api_key():
    st.session_state["gemini_api_key"] = st.session_state.get(
        "strategy_gemini_key_input", ""
    )

api_key = st.session_state.get("gemini_api_key", "")

if page != "Home":
    back_col, title_col = st.columns([1, 5])
    with back_col:
        st.button("←  BACK TO HOME", key="back_to_home", on_click=navigate_to, args=("Home",), use_container_width=True)
    with title_col:
        st.markdown(f"<div class='small-label' style='padding-top:12px;'>PITWALL WORKSPACE / {page.upper()}</div>", unsafe_allow_html=True)

# ---------- REUSABLE AI FUNCTION ----------
def ask_gemini(prompt):
    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )
    return response.text


# ---------- RACE OVERVIEW ----------
if page == "Race Control":
    from race_control import render_race_control
    render_race_control()

elif page == "Driver Comparison":
    from driver_comparison import render_driver_comparison_workspace
    render_driver_comparison_workspace()

elif page == "Home":
    # Race Command home: editorial motorsport layout, not a generic card dashboard.
    st.markdown("""
    <style>
    .pitwall-hero {
      position:relative; overflow:hidden; min-height:285px; padding:28px 30px;
      border:1px solid #343a43; border-radius:13px;
      background:radial-gradient(ellipse at 82% 48%, rgba(237,51,69,.16), transparent 37%),
                 linear-gradient(112deg,#171b21 0%,#101318 58%,#1a1014 100%);
      margin:12px 0 17px 0;
    }
    .pitwall-hero:after { content:""; position:absolute; left:0; top:0; height:3px; width:100%;
      background:linear-gradient(90deg,#ed3345 0%,#ed3345 24%,transparent 72%); }
    .hero-kicker {font:10px 'DM Mono',monospace;letter-spacing:2px;color:#b1bac4;text-transform:uppercase;}
    .hero-title {font:700 clamp(32px,4vw,53px) 'Space Grotesk',sans-serif;letter-spacing:-2px;line-height:1.02;color:#f3f4f6;margin:16px 0 9px;}
    .hero-title span {color:#ed3345;}
    .hero-copy {max-width:520px;color:#a7b0ba;font-size:13px;line-height:1.7;}
    .hero-bottom {display:flex;gap:20px;flex-wrap:wrap;margin-top:25px;color:#c5cbd2;font:10px 'DM Mono',monospace;letter-spacing:1px;}
    .hero-bottom b {color:#fff;font-weight:500;}
    .circuit-wrap {position:absolute;right:2%;top:8%;width:43%;height:84%;opacity:.9;pointer-events:none;}
    .circuit-line {fill:none;stroke:#ed3345;stroke-width:3;stroke-linecap:round;stroke-linejoin:round;stroke-dasharray:10 8;animation:trackFlow 16s linear infinite;}
    .circuit-glow {fill:none;stroke:#ed3345;stroke-width:13;opacity:.10;filter:blur(7px);}
    @keyframes trackFlow {to {stroke-dashoffset:-360;}}
    .workspace-heading {display:flex;justify-content:space-between;align-items:end;gap:12px;margin:25px 0 10px;}
    .workspace-heading small {font:10px 'DM Mono',monospace;letter-spacing:1.5px;color:#84909d;}
    .workspace-card {position:relative;min-height:168px;padding:18px 19px 15px;border:1px solid #303741;border-radius:10px;
      background:linear-gradient(145deg,#171c22,#111419);transition:transform .2s ease,border-color .2s ease,box-shadow .2s ease;}
    .workspace-card:hover {transform:translateY(-4px);border-color:#8b3541;box-shadow:0 12px 28px rgba(0,0,0,.28),inset 3px 0 #ed3345;}
    .workspace-card .wc-icon {font-size:20px;color:#ed3345;margin-bottom:12px;}
    .workspace-card .wc-tag {font:9px 'DM Mono',monospace;letter-spacing:1.4px;color:#87919d;text-transform:uppercase;}
    .workspace-card h3 {font:600 21px 'Space Grotesk',sans-serif;color:#f0f2f4;margin:7px 0 5px;}
    .workspace-card p {font-size:11px;line-height:1.6;color:#929ca8;min-height:34px;margin:0 0 12px;}
    .workspace-card .wc-arrow {position:absolute;right:17px;top:16px;color:#77818c;font-size:17px;transition:transform .2s,color .2s;}
    .workspace-card:hover .wc-arrow {transform:translate(3px,-3px);color:#ed3345;}
    .stButton > button[kind="secondary"] {background:#191e25;border:1px solid #39414b;color:#e8ebef;}
    .stButton > button[kind="secondary"]:hover {background:#29212a;border-color:#9a3a47;color:white;}
    .telemetry-strip {display:grid;grid-template-columns:repeat(3,1fr);border:1px solid #2c333c;border-radius:8px;overflow:hidden;background:#11151a;margin:15px 0 8px;}
    .telemetry-cell {padding:12px 15px;border-right:1px solid #2c333c;}
    .telemetry-cell:last-child {border-right:0;}
    .telemetry-cell label {font:9px 'DM Mono',monospace;letter-spacing:1.2px;color:#84909d;text-transform:uppercase;}
    .telemetry-cell strong {display:block;font:600 16px 'Space Grotesk',sans-serif;color:#f1f3f5;margin-top:4px;}
    .telemetry-cell em {font:10px 'DM Sans',sans-serif;color:#8c98a5;font-style:normal;}
    @media(max-width:750px){.circuit-wrap{opacity:.22;width:65%;}.pitwall-hero{padding:22px 18px}.telemetry-strip{grid-template-columns:1fr}.telemetry-cell{border-right:0;border-bottom:1px solid #2c333c}}
    </style>
    <section class="pitwall-hero">
      <div class="hero-kicker">F1 PITWALL / RACE INTELLIGENCE PLATFORM</div>
      <div class="hero-title">READ THE RACE<span>.</span><br>MAKE THE CALL.</div>
      <div class="hero-copy">A focused engineering workspace for race timing, driver performance, tyre strategy and AI-assisted race analysis.</div>
      <div class="hero-bottom"><span><b>01</b> · RACE DATA</span><span><b>02</b> · PERFORMANCE</span><span><b>03</b> · STRATEGY</span></div>
      <svg class="circuit-wrap" viewBox="0 0 520 250" aria-hidden="true">
        <path class="circuit-glow" d="M42 154 L65 70 Q73 42 106 49 L171 63 Q193 68 202 94 L218 136 Q226 157 252 151 L322 132 Q351 123 365 95 L390 47 Q404 23 432 37 L473 58 Q498 72 481 98 L451 143 Q437 164 410 163 L356 160 Q331 158 317 183 L292 215 Q275 235 248 222 L197 196 Q175 185 154 199 L104 225 Q77 239 62 213 Z"/>
        <path class="circuit-line" d="M42 154 L65 70 Q73 42 106 49 L171 63 Q193 68 202 94 L218 136 Q226 157 252 151 L322 132 Q351 123 365 95 L390 47 Q404 23 432 37 L473 58 Q498 72 481 98 L451 143 Q437 164 410 163 L356 160 Q331 158 317 183 L292 215 Q275 235 248 222 L197 196 Q175 185 154 199 L104 225 Q77 239 62 213 Z"/>
        <circle cx="42" cy="154" r="6" fill="#f0f2f4"/><circle cx="42" cy="154" r="12" fill="none" stroke="#ed3345" stroke-width="1.5"/>
        <text x="58" y="174" fill="#aab3bd" font-size="10" font-family="monospace" letter-spacing="2">TRACK MAP / ILLUSTRATIVE</text>
      </svg>
    </section>
    <div class="telemetry-strip">
      <div class="telemetry-cell"><label>DATA FEED</label><strong>OPENF1</strong><em>Historical sessions where available</em></div>
      <div class="telemetry-cell"><label>ENGINEERING ASSIST</label><strong>GEMINI AI</strong><em>On-demand scenario analysis</em></div>
      <div class="telemetry-cell"><label>OPERATING MODE</label><strong>ANALYTICS</strong><em>Not a live race-control feed</em></div>
    </div>
    <div class="workspace-heading"><div><h2 style="margin:0;font-family:'Space Grotesk';">Choose your workspace</h2><div style="color:#87919d;font-size:12px;margin-top:4px;">Select a station to open its tools and data.</div></div><small>FOUR ENGINEERING STATIONS</small></div>
    """, unsafe_allow_html=True)

    cards = [
        ("RACE CONTROL", "Race Control", "Timing tower, driver positions, tyre stints and recorded pit stops.", "◉", "Race Control", "OPEN RACE CONTROL"),
        ("STRATEGY & SIMULATION", "Strategy Lab", "Build a race scenario, compare tyre choices and request an AI briefing.", "⌁", "Strategy Lab", "OPEN STRATEGY LAB"),
        ("ENGINEERING DESK", "AI Race Engineer", "Ask technical questions about race strategy, vehicle behaviour and F1 engineering.", "✳", "AI Race Engineer", "CONTACT ENGINEER"),
        ("DRIVER PERFORMANCE", "Driver Comparison", "Compare two drivers with matching lap selections, animated GPS circuit traces and telemetry overlays.", "⇄", "Driver Comparison", "OPEN DRIVER COMPARISON")
    ]
    c1, c2 = st.columns(2, gap="medium")
    for idx, card in enumerate(cards):
        col = c1 if idx % 2 == 0 else c2
        with col:
            with st.container():
                st.markdown(f"<div class='workspace-card'><div class='wc-arrow'>↗</div><div class='wc-icon'>{card[3]}</div><div class='wc-tag'>{card[0]}</div><h3>{card[1]}</h3><p>{card[2]}</p></div>", unsafe_allow_html=True)
                st.button(card[5] + "  →", key=f"home_open_{idx}", use_container_width=True, on_click=navigate_to, args=(card[4],))

    st.markdown("""
    <div style="display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin-top:20px;padding:13px 15px;border:1px solid #333941;border-left:3px solid #ed3345;background:#14181e;border-radius:7px;">
      <div><div style="font:10px 'DM Mono';letter-spacing:1.4px;color:#e99aa3;">DATA & MODEL INTEGRITY</div><div style="font-size:11px;color:#aab2bc;margin-top:5px;">Historical OpenF1 records and user-defined scenarios are distinct from live timing. AI outputs are estimates, not verified team instructions.</div></div>
      <div style="font:9px 'DM Mono';color:#7e8995;white-space:nowrap;">INDEPENDENT PROTOTYPE</div>
    </div>
    """, unsafe_allow_html=True)


# ---------- STRATEGY LAB ----------
elif page == "Strategy Lab":

    st.markdown("""
    <section class="workspace-hero">
      <div class="eyebrow">02 / Strategy & Simulation</div>
      <h1>Strategy Lab<span style="color:#ed3345">.</span></h1>
      <p>Build a race scenario, evaluate tyre and pit-window choices, and generate a structured engineering briefing.</p>
      <div class="hero-code">SCENARIO MODE / GEMINI ENGINE</div>
    </section>
    """, unsafe_allow_html=True)
    st.markdown('<div class="section-kicker">Race modelling desk</div><div class="section-heading">Configure the scenario</div><div class="section-note">Inputs below are user-defined; recommendations are AI-generated estimates, not live team instructions.</div>', unsafe_allow_html=True)

    st.write("")

    # Gemini credentials are configured in Strategy Lab, not on the home screen.
    with st.expander("⚙  Gemini connection", expanded=not bool(api_key)):
        st.text_input(
            "Gemini API Key",
            type="password",
            placeholder="Paste your Gemini API key",
            help="Stored only for this Streamlit session. Never share it or commit it to GitHub.",
            key="strategy_gemini_key_input",
            value=st.session_state.get("gemini_api_key", ""),
            on_change=save_strategy_api_key
        )
        st.caption("Used by Strategy Lab and AI Race Engineer for on-demand analysis. OpenF1 historical data is separate from live race timing.")

    api_key = st.session_state.get("gemini_api_key", "")

    # Driver choices are linked to the selected constructor.
    team_drivers = {
        "McLaren": ["Lando Norris", "Oscar Piastri"],
        "Ferrari": ["Charles Leclerc", "Lewis Hamilton"],
        "Mercedes": ["George Russell", "Andrea Kimi Antonelli"],
        "Red Bull Racing": ["Max Verstappen", "Yuki Tsunoda", "Liam Lawson"],
        "Aston Martin": ["Fernando Alonso", "Lance Stroll"],
        "Alpine": ["Pierre Gasly", "Jack Doohan", "Franco Colapinto"],
        "Williams": ["Alexander Albon", "Carlos Sainz"],
        "Haas": ["Esteban Ocon", "Oliver Bearman"],
        "Racing Bulls": ["Isack Hadjar", "Liam Lawson"],
        "Audi": ["Nico Hülkenberg", "Gabriel Bortoleto"],
        "Cadillac": ["Driver lineup not yet configured"]
    }

    circuits = [
        "Albert Park (Australia)", "Shanghai (China)", "Suzuka (Japan)",
        "Bahrain International Circuit", "Jeddah Corniche Circuit",
        "Miami International Autodrome", "Imola (Emilia-Romagna)",
        "Circuit de Monaco", "Circuit de Barcelona-Catalunya",
        "Red Bull Ring (Austria)", "Silverstone (Great Britain)",
        "Spa-Francorchamps (Belgium)", "Hungaroring (Hungary)",
        "Zandvoort (Netherlands)", "Monza (Italy)",
        "Baku City Circuit (Azerbaijan)", "Marina Bay (Singapore)",
        "Circuit of The Americas (United States)", "Autódromo Hermanos Rodríguez (Mexico)",
        "Interlagos (São Paulo)", "Las Vegas Strip Circuit",
        "Lusail International Circuit (Qatar)", "Yas Marina Circuit (Abu Dhabi)"
    ]

    st.markdown("#### Race Configuration")
    c1, c2, c3 = st.columns(3)

    with c1:
        team = st.selectbox(
            "CONSTRUCTOR",
            [
                "McLaren", "Ferrari", "Mercedes", "Red Bull Racing",
                "Aston Martin", "Alpine", "Williams", "Haas",
                "Racing Bulls", "Audi", "Cadillac"
            ],
            key="strategy_team"
        )
        driver_options = team_drivers[team]
        driver = st.selectbox(
            "DRIVER",
            driver_options,
            key=f"strategy_driver_{team}"
        )

    with c2:
        circuit = st.selectbox(
            "CIRCUIT",
            circuits,
            index=10,
            key="strategy_circuit"
        )
        position = st.number_input("CURRENT POSITION", 1, 22, 5)

    with c3:
        total_laps = st.number_input("TOTAL LAPS", 1, 100, 58)
        current_lap = st.number_input("CURRENT LAP", 1, 100, 20)

    with st.form("strategy_form"):
        st.markdown("---")
        st.markdown('<div class="section-kicker">02 / Vehicle & conditions</div><div class="section-heading">Tyre & Track Conditions</div>', unsafe_allow_html=True)

        t1, t2, t3 = st.columns(3)

        with t1:
            tyre = st.selectbox(
                "CURRENT COMPOUND",
                ["Soft", "Medium", "Hard", "Intermediate", "Wet"]
            )
            tyre_age = st.slider("TYRE AGE (LAPS)", 0, 60, 10)

        with t2:
            weather = st.selectbox(
                "WEATHER",
                ["Dry", "Light Rain", "Heavy Rain", "Variable"]
            )
            track = st.selectbox(
                "TRACK EVOLUTION",
                ["Improving", "Stable", "Deteriorating", "Unknown"]
            )

        with t3:
            race_status = st.selectbox(
                "RACE STATUS",
                ["Green Flag", "Safety Car", "Virtual Safety Car", "Red Flag"]
            )
            gap = st.number_input(
                "GAP TO CAR AHEAD (SEC)",
                min_value=0.0,
                max_value=120.0,
                value=2.5,
                step=0.1
            )

        submitted = st.form_submit_button(
            "GENERATE STRATEGY REPORT",
            use_container_width=True
        )

    if submitted:

        if not api_key:
            st.error("Open the Gemini connection panel above and enter your API key.")

        elif not driver.strip() or not circuit.strip():
            st.warning("Enter the driver and circuit before analysis.")

        elif current_lap > total_laps:
            st.error("Current lap cannot exceed total race laps.")

        else:
            prompt = f"""
You are a Formula One race strategy analyst.

Analyse this hypothetical or user-provided race scenario.

Team: {team}
Driver: {driver}
Circuit: {circuit}
Position: {position}
Current lap: {current_lap}
Total laps: {total_laps}
Tyre: {tyre}
Tyre age: {tyre_age}
Weather: {weather}
Track evolution: {track}
Race status: {race_status}
Gap to car ahead: {gap} seconds

Write a concise, professional race-engineering briefing in Markdown.
Use these exact section headings:

### Executive Summary
Start with a 2-3 sentence overview and clearly label this as a scenario-based estimate.

### Race Situation
Summarise the supplied position, lap, gap, tyre age, weather and race status.

### Pit Window & Strategy
Give a suggested window only as an estimate. Explain the assumptions behind it.

### Tyre Options
Compare plausible compound choices in a compact Markdown table. Do not invent measured degradation rates.

### Undercut / Overcut
Explain when each option could make sense and what information is missing.

### Safety Car & Weather Contingencies
Describe how the plan could change.

### Risks & Missing Information
List the key uncertainties. Do not imply access to live timing, telemetry, weather radar,
team radio, tyre allocation or competitor data.

### Final Recommendation
Give one conditional recommendation and state what would cause the team to revise it.

Use clear, concise engineering language. Distinguish supplied inputs from assumptions.
Do not invent telemetry, actual timing, live race information, tyre degradation figures,
track-specific corner advice, or guaranteed outcomes. If a value cannot be calculated
from the supplied inputs, say so rather than fabricating it.
"""

            with st.spinner("Analysing race scenario..."):
                try:
                    result = ask_gemini(prompt)
                    st.session_state["strategy_result"] = result
                    st.session_state["strategy_context"] = (
                        f"{team} | {driver} | {circuit}"
                    )
                except Exception as e:
                    st.error(f"Gemini request failed: {e}")

    if "strategy_result" in st.session_state:
        st.markdown("---")
        st.markdown("<div class='small-label'>ENGINEERING BRIEFING</div>",
                    unsafe_allow_html=True)
        st.markdown("## Strategy Report")
        st.markdown('<div class="section-note">ENGINEERING OUTPUT / REVIEW ASSUMPTIONS BEFORE USE</div>', unsafe_allow_html=True)
        st.caption(st.session_state["strategy_context"])

        st.markdown("""
        <div style="display:flex;align-items:center;gap:9px;flex-wrap:wrap;
                    padding:10px 13px;margin:10px 0 18px 0;
                    background:#211a1d;border:1px solid #60313a;border-radius:8px;">
            <span style="width:7px;height:7px;border-radius:50%;background:#ed3345;"></span>
            <span style="font-size:12px;color:#f0c4c9;font-weight:600;">SCENARIO-BASED AI ANALYSIS</span>
            <span style="font-size:11px;color:#a9aeb7;">Not live race data or a verified team strategy.</span>
        </div>
        """, unsafe_allow_html=True)

        with st.container(border=True):
            st.markdown(st.session_state["strategy_result"])

        st.download_button(
            "DOWNLOAD STRATEGY BRIEFING",
            data=st.session_state["strategy_result"],
            file_name="pitwall_strategy_briefing.md",
            mime="text/markdown",
            use_container_width=True
        )


# ---------- AI RACE ENGINEER ----------
elif page == "AI Race Engineer":

    st.markdown("""
    <section class="workspace-hero">
      <div class="eyebrow">03 / Engineering Desk</div>
      <h1>AI Race Engineer<span style="color:#ed3345">.</span></h1>
      <p>A technical conversation space for race strategy, vehicle behaviour, tyre management and Formula One engineering.</p>
      <div class="hero-code">ENGINEER COMMS / GEMINI</div>
    </section>
    <div class="engineer-banner"><div class="small-label">ENGINEER COMMUNICATION CHANNEL</div><strong>Think clearly. Make the call.</strong><span>Ask a question or describe a race scenario. Responses are generated from your prompt and general F1 knowledge—not a live team radio or timing feed.</span></div>
    """, unsafe_allow_html=True)

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    if not st.session_state.chat_history:
        st.markdown('<div class="section-kicker">Start a technical briefing</div>', unsafe_allow_html=True)
        q1, q2, q3 = st.columns(3)
        if q1.button("Explain an undercut", use_container_width=True):
            st.session_state["pitwall_suggested_question"] = "Explain when an undercut works in Formula One and what variables matter."
        if q2.button("Read tyre degradation", use_container_width=True):
            st.session_state["pitwall_suggested_question"] = "Explain how teams assess tyre degradation during a race."
        if q3.button("Analyse telemetry", use_container_width=True):
            st.session_state["pitwall_suggested_question"] = "How should an engineer interpret speed, throttle and brake telemetry across a lap?"

    for role, message in st.session_state.chat_history:
        with st.chat_message(role):
            st.markdown(message)

    suggested_question = st.session_state.pop("pitwall_suggested_question", None)
    question = st.chat_input("Transmit a question to the race engineer...")
    if suggested_question and not question:
        question = suggested_question

    if question:
        if not api_key:
            st.error("Open the Gemini connection panel above and enter your API key.")
        else:
            st.session_state.chat_history.append(("user", question))

            with st.chat_message("user"):
                st.markdown(question)

            with st.chat_message("assistant"):
                with st.spinner("Thinking..."):
                    try:
                        history_text = "\n".join(
                            f"{r}: {m}" for r, m in st.session_state.chat_history
                        )
                        answer = ask_gemini(
                            "You are an expert Formula One race engineer. "
                            "Give accurate, clear and technically useful answers. "
                            "Distinguish general knowledge from hypothetical scenarios. "
                            "Never pretend to have live race data.\n\n"
                            + history_text
                        )
                        st.markdown(answer)
                        st.session_state.chat_history.append(
                            ("assistant", answer)
                        )
                    except Exception as e:
                        st.error(f"AI request failed: {e}")

    if st.button("CLEAR CONVERSATION"):
        st.session_state.chat_history = []
        st.rerun()


# ---------- FOOTER ----------
st.markdown("<br><hr>", unsafe_allow_html=True)
st.markdown("""
<div style="display:flex;justify-content:space-between;
color:#65717d;font-family:DM Mono;font-size:9px;
letter-spacing:1px;">
    <span>F1 PITWALL AI / RACE INTELLIGENCE</span>
    <span>INDEPENDENT PROTOTYPE / 2026</span>
</div>
""", unsafe_allow_html=True)
