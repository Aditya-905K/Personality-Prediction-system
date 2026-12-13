<<<<<<< HEAD
import os
import pickle

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

# =====================================
# 1. SETTINGS
# =====================================

# The saved model was trained on RAW 0-10 values (see notebook: train_test_split(X, ...)).
# Keep this False unless you retrain the model on scaler.transform(X) and re-export the pickles.
USE_SCALER = False

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

PERSONALITY_LABELS = {0: "Ambivert", 1: "Extrovert", 2: "Introvert"}

TYPE_INFO = {
    "Introvert": ("🌙", "You recharge in quiet. Small circles, deep thinking and time alone suit you best."),
    "Extrovert": ("☀️", "You recharge around people. Conversation, groups and action give you energy."),
    "Ambivert": ("🌗", "You sit in the middle. You can switch between social energy and solitude with ease."),
}

# One statement per model feature. The user rates how true it is for them (1 to 10).
QUESTIONS = {
    "social_energy": "I feel energised after spending time with people.",
    "alone_time_preference": "I need plenty of time alone to recharge.",
    "talkativeness": "I talk a lot in conversations.",
    "deep_reflection": "I often spend time reflecting deeply on my thoughts.",
    "group_comfort": "I feel comfortable in large groups.",
    "party_liking": "I enjoy parties and big social gatherings.",
    "listening_skill": "I am a good listener.",
    "empathy": "I easily understand how other people feel.",
    "organization": "I keep my things and tasks well organised.",
    "leadership": "I naturally take the lead in a group.",
    "risk_taking": "I am willing to take risks.",
    "public_speaking_comfort": "I am comfortable speaking in front of an audience.",
    "curiosity": "I am curious and love learning new things.",
    "routine_preference": "I prefer a fixed daily routine.",
    "excitement_seeking": "I seek out thrilling and exciting experiences.",
    "friendliness": "I am friendly towards people I have just met.",
    "planning": "I plan things well in advance.",
    "spontaneity": "I like doing things on the spur of the moment.",
    "adventurousness": "I love adventures and trying new things.",
    "reading_habit": "I enjoy reading regularly.",
    "sports_interest": "I am interested in sports and physical activities.",
    "online_social_usage": "I spend a lot of time on social media.",
    "travel_desire": "I have a strong desire to travel.",
    "gadget_usage": "I use gadgets and technology a lot.",
    "work_style_collaborative": "I prefer working in a team rather than alone.",
    "decision_speed": "I make decisions quickly.",
}


# =====================================
# 2. LOAD MODEL FILES
# =====================================

@st.cache_resource
def load_artifacts():
    def _load(name):
        with open(os.path.join(BASE_DIR, name), "rb") as f:
            return pickle.load(f)

    model = _load("personality_model.pkl")
    features = _load("features.pkl")
    scaler = _load("scaler.pkl") if USE_SCALER else None
    return model, scaler, features


model, scaler, features = load_artifacts()

# Page 0 = Home, pages 1..N = questions, last page = Result
N_Q = len(features)
RESULT_PAGE = N_Q + 1
N_PAGES = N_Q + 2


def card(key):
    """Bordered container with a stable CSS class (st-key-<key>) on newer Streamlit."""
    try:
        return st.container(border=True, key=key)
    except TypeError:
        return st.container(border=True)


def title_of(feature):
    return feature.replace("_", " ").title()


# =====================================
# 3. PAGE CONFIG + 3D STYLING
# =====================================

st.set_page_config(page_title="Predict Your Personality", page_icon="🧠", layout="wide")

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Sora:wght@500;700;800&family=DM+Sans:wght@400;500;700&display=swap');

html, body, [class*="css"], .stApp { font-family: 'DM Sans', sans-serif; }
.stApp {
  background: radial-gradient(1200px 700px at 15% -10%, #3b2a86 0%, transparent 60%),
              radial-gradient(900px 600px at 100% 110%, #1f5f6e 0%, transparent 55%),
              linear-gradient(160deg, #17123a 0%, #231a52 100%);
  background-attachment: fixed;
}
header[data-testid="stHeader"] { background: transparent; }
#MainMenu, footer { visibility: hidden; }
.block-container { padding-top: 2.2rem; max-width: 980px; }

/* ---------- Sidebar ---------- */
section[data-testid="stSidebar"] { background: #0f0b29; border-right: 1px solid #2d2461; }
section[data-testid="stSidebar"] * { color: #ece6ff; }
.side-title { font-family: 'Sora', sans-serif; font-weight: 800; font-size: 1.15rem; margin: 0 0 .2rem 0; }
.side-sub { font-size: .85rem; opacity: .75; margin-bottom: .6rem; }
section[data-testid="stSidebar"] div[role="radiogroup"] { gap: 4px; }
section[data-testid="stSidebar"] label[data-baseweb="radio"], section[data-testid="stSidebar"] label[data-testid="stRadioOption"] {
  padding: 8px 12px; border-radius: 12px; width: 100%;
  background: #1a1442; box-shadow: 0 3px 0 #0a0720;
  transition: transform .12s ease, background .12s ease;
}
section[data-testid="stSidebar"] label[data-baseweb="radio"]:hover, section[data-testid="stSidebar"] label[data-testid="stRadioOption"]:hover { transform: translateX(3px); background: #251c5c; }
section[data-testid="stSidebar"] label[data-baseweb="radio"]:has(input:checked), section[data-testid="stSidebar"] label[data-testid="stRadioOption"]:has(input:checked) {
  background: linear-gradient(135deg, #ff6f91, #ff9a6b); box-shadow: 0 3px 0 #b83f5e, 0 8px 16px rgba(255,111,145,.35);
  transform: translateX(6px);
}
section[data-testid="stSidebar"] label[data-baseweb="radio"]:has(input:checked) *, section[data-testid="stSidebar"] label[data-testid="stRadioOption"]:has(input:checked) * { color: #2a0a18; font-weight: 700; }
section[data-testid="stSidebar"] label[data-baseweb="radio"] > div:first-child { display: none; }
section[data-testid="stSidebar"] label[data-testid="stRadioOption"] > div > div:first-child { display: none; }
section[data-testid="stSidebar"] label[data-testid="stRadioOption"] { margin-bottom: 2px; }

/* ---------- Question card (3D slab) ---------- */
div[data-testid="stVerticalBlockBorderWrapper"], .st-key-qcard, .st-key-rcard {
  background: linear-gradient(145deg, #faf7ff, #e6dcff) !important; border: none !important; border-radius: 26px; padding: 1.2rem 1.6rem 1.4rem 1.6rem;
  box-shadow: 0 1px 0 #cfc1f7, 0 2px 0 #c8b9f4, 0 3px 0 #c1b0f1, 0 4px 0 #baa8ee, 0 5px 0 #b3a0eb, 0 6px 0 #ac98e8,
              0 7px 0 #a590e5, 0 8px 0 #9e88e2, 0 34px 50px rgba(0,0,0,.5);
  transform: perspective(1400px) rotateX(2.5deg); transition: transform .25s ease;
}
div[data-testid="stVerticalBlockBorderWrapper"]:hover, .st-key-qcard:hover, .st-key-rcard:hover { transform: perspective(1400px) rotateX(0deg) translateY(-3px); }
div[data-testid="stVerticalBlockBorderWrapper"] *, .st-key-qcard *, .st-key-rcard * { color: #1d1740; }
.qmeta { font-weight: 700; font-size: .95rem; color: #5b3fd0 !important; margin-bottom: .2rem; }
.qtitle { font-family: 'Sora', sans-serif; font-weight: 700; font-size: 1.05rem; color: #6b5ca8 !important; margin: 0 0 .6rem 0; }
.qtext { font-family: 'Sora', sans-serif; font-weight: 700; font-size: clamp(1.4rem, 3.4vw, 2rem); line-height: 1.25; margin: 0 0 1.4rem 0; max-width: 34ch; }
.scale { display: flex; justify-content: space-between; font-size: .85rem; color: #6b5ca8 !important; margin-top: -.3rem; }
[data-testid="stSlider"] div[role="slider"], [data-testid="stSlider"] div[data-rac][style*="position: absolute"] { background: #ff6f91 !important; box-shadow: 0 3px 0 #b83f5e; }
[data-testid="stSlider"] [data-testid="stSliderThumbValue"] { color: #1d1740 !important; font-weight: 700; }
[data-testid="stSlider"] input[type="range"] { accent-color: #ff6f91; }

/* ---------- 3D buttons ---------- */
.stButton > button {
  border: none; border-radius: 16px; padding: .75rem 1.6rem; font-family: 'Sora', sans-serif; font-weight: 700; font-size: 1rem;
  background: #d9ccff; color: #1d1740; box-shadow: 0 6px 0 #8d78d6, 0 14px 20px rgba(0,0,0,.35);
  transition: transform .1s ease, box-shadow .1s ease; width: 100%;
}
.stButton > button:hover { transform: translateY(-2px); box-shadow: 0 8px 0 #8d78d6, 0 18px 24px rgba(0,0,0,.4); color: #1d1740; }
.stButton > button:active { transform: translateY(5px); box-shadow: 0 1px 0 #8d78d6, 0 4px 8px rgba(0,0,0,.35); }
.stButton > button:focus-visible { outline: 3px solid #3ddbc2; outline-offset: 3px; }
.stButton > button:disabled { opacity: .45; transform: none; box-shadow: 0 6px 0 #8d78d6; }
.stButton > button[kind="primary"], .stButton > button[data-testid="stBaseButton-primary"] {
  background: linear-gradient(135deg, #ff6f91, #ff9a6b); color: #2a0a18; box-shadow: 0 6px 0 #b83f5e, 0 14px 20px rgba(0,0,0,.35);
}
.stButton > button[kind="primary"]:hover, .stButton > button[data-testid="stBaseButton-primary"]:hover { box-shadow: 0 8px 0 #b83f5e, 0 18px 24px rgba(0,0,0,.4); color: #2a0a18; }
.stButton > button[kind="primary"]:active, .stButton > button[data-testid="stBaseButton-primary"]:active { box-shadow: 0 1px 0 #b83f5e, 0 4px 8px rgba(0,0,0,.35); }

/* ---------- Result ---------- */
.result-type { font-family: 'Sora', sans-serif; font-weight: 800; font-size: clamp(2.6rem, 8vw, 4.4rem); text-align: center; margin: .2rem 0 0 0;
  text-shadow: 0 1px 0 #cbbcf5, 0 2px 0 #bfaef0, 0 3px 0 #b3a0eb, 0 4px 0 #a792e6, 0 12px 18px rgba(60,40,140,.35); }
.result-emoji { text-align: center; font-size: 3rem; }
.result-desc { text-align: center; max-width: 46ch; margin: .6rem auto 1.2rem auto; font-size: 1.05rem; }
.bar-row { margin: .7rem 0; }
.bar-label { display: flex; justify-content: space-between; font-weight: 700; margin-bottom: .25rem; }
.bar-track { height: 20px; background: #d6c9fb; border-radius: 12px; box-shadow: inset 0 3px 5px rgba(60,40,140,.3); }
.bar-fill { height: 20px; border-radius: 12px; background: linear-gradient(180deg, #7be8d5, #2fbfa8); box-shadow: 0 4px 0 #1f8f7d, 0 8px 12px rgba(0,0,0,.25); }
.bar-fill.top { background: linear-gradient(180deg, #ff9fb4, #ff6f91); box-shadow: 0 4px 0 #b83f5e, 0 8px 12px rgba(0,0,0,.25); }
.note { font-size: .85rem; opacity: .75; }
.pagehint { color: #cfc6f5; text-align: center; margin-top: 1rem; font-size: .95rem; }
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


# =====================================
# 4. SESSION STATE + NAVIGATION
# =====================================

st.session_state.setdefault("page", 0)
st.session_state.setdefault("nav_radio", 0)
st.session_state.setdefault("answers", {f: 5 for f in features})
st.session_state.setdefault("seen", set())


def go(p):
    p = max(0, min(N_PAGES - 1, p))
    st.session_state.page = p
    st.session_state.nav_radio = p      # keep the sidebar highlight in sync


def sync_nav():
    st.session_state.page = st.session_state.nav_radio


def save_answer(feature):
    st.session_state.answers[feature] = st.session_state[f"w_{feature}"]


def restart():
    st.session_state.answers = {f: 5 for f in features}
    st.session_state.seen = set()
    go(0)


def nav_label(p):
    if p == 0:
        return "🏠  Home"
    if p == RESULT_PAGE:
        return "🎯  Your Result"
    return f"Q{p}.  {title_of(features[p - 1])}"


with st.sidebar:
    st.markdown("<p class='side-title'>🧠 Predict your personality</p>", unsafe_allow_html=True)
    st.markdown("<p class='side-sub'>Pick any question, or use Next and Previous.</p>", unsafe_allow_html=True)
    st.progress(len(st.session_state.seen) / N_Q, text=f"{len(st.session_state.seen)} of {N_Q} questions visited")
    st.radio("Navigation", options=list(range(N_PAGES)), index=st.session_state.page, format_func=nav_label,
             key="nav_radio", on_change=sync_nav, label_visibility="collapsed")

page = st.session_state.page



# =====================================
# 4b. HOME HERO (interactive 3D cube + title)
# =====================================

HOME_HTML = """
<!doctype html>
<html><head><meta charset="utf-8">
<style>
@import url('https://fonts.googleapis.com/css2?family=Sora:wght@700;800&display=swap');
html, body { margin: 0; height: 100%; background: transparent; overflow: hidden; }
body { display: flex; flex-direction: column; align-items: center; justify-content: center; font-family: 'Sora', sans-serif; }

.stage { width: 220px; height: 220px; perspective: 900px; cursor: grab; touch-action: none; user-select: none; -webkit-user-select: none;
  transition: transform .35s cubic-bezier(.2,.8,.2,1); margin-top: 8px; }
.stage.hover { transform: translateY(-26px) scale(1.06); }
.stage.drag { cursor: grabbing; }
.cube { position: relative; width: 100%; height: 100%; transform-style: preserve-3d; }
.face { position: absolute; inset: 0; display: flex; align-items: center; justify-content: center; border-radius: 16px;
  font-weight: 800; font-size: 1.7rem; letter-spacing: .01em; backface-visibility: hidden;
  border: 2px solid rgba(255,255,255,.65); box-shadow: inset 0 0 28px rgba(255,255,255,.35); }
/* the three personality types meet at one corner */
.f-front  { transform: translateZ(110px); background: linear-gradient(145deg,#ffd9e2,#ff9fb4); color: #4a0f22; }          /* Introvert */
.f-right  { transform: rotateY(90deg) translateZ(110px); background: linear-gradient(145deg,#d6fff5,#6fe3cd); color: #06362e; } /* Extrovert */
.f-top    { transform: rotateX(90deg) translateZ(110px); background: linear-gradient(145deg,#fff1c2,#ffcf5c); color: #4a3300; }   /* Ambivert */
/* the opposite corner carries the invitation */
.f-back   { transform: rotateY(180deg) translateZ(110px); background: linear-gradient(145deg,#2b2266,#18123f); color: #f6f1ff; }
.f-left   { transform: rotateY(-90deg) translateZ(110px); background: linear-gradient(145deg,#352a7d,#1d1648); color: #f6f1ff; }
.f-bottom { transform: rotateX(-90deg) translateZ(110px); background: linear-gradient(145deg,#41338f,#241b57); color: #f6f1ff; }

.shadow { width: 170px; height: 24px; margin-top: 34px; border-radius: 50%;
  background: radial-gradient(closest-side, rgba(0,0,0,.6), transparent); filter: blur(5px);
  transition: transform .35s ease, opacity .35s ease; }
.shadow.hover { transform: scale(.72); opacity: .55; }

.title { text-align: center; color: #f6f1ff; font-weight: 800; line-height: 1.02; margin: 26px 0 0 0;
  font-size: clamp(3rem, 10vw, 6.4rem);
  text-shadow: 0 1px 0 #6c58c9, 0 2px 0 #6451c0, 0 3px 0 #5c49b6, 0 4px 0 #5441ac, 0 5px 0 #4c39a2, 0 6px 0 #44319a, 0 18px 30px rgba(0,0,0,.55); }
.hint { margin-top: 14px; color: #bdb2ee; font-size: .95rem; font-weight: 700; opacity: .85; }
</style></head>
<body>
<div class="stage" id="stage"><div class="cube" id="cube">
  <div class="face f-front">Introvert</div>
  <div class="face f-right">Extrovert</div>
  <div class="face f-top">Ambivert</div>
  <div class="face f-back">Let&rsquo;s</div>
  <div class="face f-left">Find</div>
  <div class="face f-bottom">Yours</div>
</div></div>
<div class="shadow" id="shadow"></div>
<div class="title">Predict your<br>personality</div>
<div class="hint">Hover and drag the cube</div>
<script>
(function () {
  var stage = document.getElementById('stage'), cube = document.getElementById('cube'), shadow = document.getElementById('shadow');
  var rx = -28, ry = -35, vx = 0, vy = 0, hover = false, drag = false, lx = 0, ly = 0;
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  function render() { cube.style.transform = 'rotateX(' + rx + 'deg) rotateY(' + ry + 'deg)'; }

  function tick() {
    if (!drag) {
      if (hover || Math.abs(vx) > 0.02 || Math.abs(vy) > 0.02) {
        ry += vx; rx += vy; vx *= 0.94; vy *= 0.94;         // coast after a flick
      } else if (!reduce) {
        ry -= 0.22;                                          // slow idle spin
      }
    }
    render();
    requestAnimationFrame(tick);
  }

  function setHover(on) {
    hover = on;
    if (reduce) return;
    stage.classList.toggle('hover', on); shadow.classList.toggle('hover', on);
  }
  stage.addEventListener('pointerenter', function () { setHover(true); });
  stage.addEventListener('pointerleave', function () { if (!drag) setHover(false); });

  stage.addEventListener('pointerdown', function (e) {
    drag = true; lx = e.clientX; ly = e.clientY; vx = vy = 0;
    stage.classList.add('drag'); stage.setPointerCapture(e.pointerId);
  });
  stage.addEventListener('pointermove', function (e) {
    if (!drag) return;
    var dx = e.clientX - lx, dy = e.clientY - ly; lx = e.clientX; ly = e.clientY;
    ry += dx * 0.6; rx -= dy * 0.6; vx = dx * 0.6; vy = -dy * 0.6;
  });
  function end(e) {
    if (!drag) return;
    drag = false; stage.classList.remove('drag');
    try { stage.releasePointerCapture(e.pointerId); } catch (err) {}
    if (!stage.matches(':hover')) setHover(false);
  }
  stage.addEventListener('pointerup', end);
  stage.addEventListener('pointercancel', end);

  render(); tick();
})();
</script>
</body></html>
"""

# =====================================
# 5. PAGES
# =====================================

def home_page():
    # st.iframe exists in newer Streamlit; older versions use components.html
    if hasattr(st, "iframe"):
        st.iframe(HOME_HTML, height=640)
    else:
        components.html(HOME_HTML, height=640)
    _, mid, _ = st.columns([1, 1, 1])
    with mid:
        st.button("Start", type="primary", on_click=go, args=(1,), use_container_width=True)


def question_page(p):
    feature = features[p - 1]
    st.session_state.seen.add(p - 1)

    with card("qcard"):
        st.markdown(
            f"<div class='qmeta'>Question {p} of {N_Q}</div>"
            f"<div class='qtitle'>{title_of(feature)}</div>"
            f"<div class='qtext'>{QUESTIONS.get(feature, title_of(feature))}</div>",
            unsafe_allow_html=True,
        )
        st.slider(
            title_of(feature), min_value=1, max_value=10,
            value=st.session_state.answers[feature], key=f"w_{feature}",
            on_change=save_answer, args=(feature,), label_visibility="collapsed",
        )
        st.markdown("<div class='scale'><span>1 · Not like me</span><span>10 · Exactly like me</span></div>",
                    unsafe_allow_html=True)

    st.write("")
    left, right = st.columns(2)
    with left:
        st.button("◀  Previous", on_click=go, args=(p - 1,), use_container_width=True, key="prev")
    with right:
        last = p == N_Q
        st.button("See result  ▶" if last else "Next  ▶", type="primary",
                  on_click=go, args=(p + 1,), use_container_width=True, key="next")


def result_page():
    skipped = N_Q - len(st.session_state.seen)

    with card("rcard"):
        if skipped:
            st.markdown(f"<p class='note'>You have not opened {skipped} question(s). They use the default value of 5.</p>",
                        unsafe_allow_html=True)

        input_df = pd.DataFrame([st.session_state.answers], columns=features)
        data = scaler.transform(input_df) if (USE_SCALER and scaler is not None) else input_df

        prediction = model.predict(data)[0]
        result = PERSONALITY_LABELS.get(prediction, f"Class {prediction}")
        emoji, desc = TYPE_INFO.get(result, ("🧠", ""))

        st.markdown(
            f"<div class='result-emoji'>{emoji}</div><div class='result-type'>{result}</div>"
            f"<div class='result-desc'>{desc}</div>",
            unsafe_allow_html=True,
        )

        if hasattr(model, "predict_proba"):
            probs = model.predict_proba(data)[0]
            rows = sorted(zip([PERSONALITY_LABELS.get(c, str(c)) for c in model.classes_], probs * 100),
                          key=lambda x: -x[1])
            html = ""
            for i, (name, val) in enumerate(rows):
                cls = "bar-fill top" if i == 0 else "bar-fill"
                html += (f"<div class='bar-row'><div class='bar-label'><span>{name}</span><span>{val:.1f}%</span></div>"
                         f"<div class='bar-track'><div class='{cls}' style='width:{max(val, 1.5):.1f}%'></div></div></div>")
            st.markdown(html, unsafe_allow_html=True)

        st.markdown("<p class='note'>Model estimate for fun and learning, not a psychological diagnosis.</p>",
                    unsafe_allow_html=True)

    st.write("")
    left, right = st.columns(2)
    with left:
        st.button("◀  Previous", on_click=go, args=(N_Q,), use_container_width=True, key="prev_r")
    with right:
        st.button("Start over", type="primary", on_click=restart, use_container_width=True, key="restart")


if page == 0:
    home_page()
elif page == RESULT_PAGE:
    result_page()
else:
    question_page(page)
=======
import os
import pickle

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

# =====================================
# 1. SETTINGS
# =====================================

# The saved model was trained on RAW 0-10 values (see notebook: train_test_split(X, ...)).
# Keep this False unless you retrain the model on scaler.transform(X) and re-export the pickles.
USE_SCALER = False

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

PERSONALITY_LABELS = {0: "Ambivert", 1: "Extrovert", 2: "Introvert"}

TYPE_INFO = {
    "Introvert": ("🌙", "You recharge in quiet. Small circles, deep thinking and time alone suit you best."),
    "Extrovert": ("☀️", "You recharge around people. Conversation, groups and action give you energy."),
    "Ambivert": ("🌗", "You sit in the middle. You can switch between social energy and solitude with ease."),
}

# One statement per model feature. The user rates how true it is for them (1 to 10).
QUESTIONS = {
    "social_energy": "I feel energised after spending time with people.",
    "alone_time_preference": "I need plenty of time alone to recharge.",
    "talkativeness": "I talk a lot in conversations.",
    "deep_reflection": "I often spend time reflecting deeply on my thoughts.",
    "group_comfort": "I feel comfortable in large groups.",
    "party_liking": "I enjoy parties and big social gatherings.",
    "listening_skill": "I am a good listener.",
    "empathy": "I easily understand how other people feel.",
    "organization": "I keep my things and tasks well organised.",
    "leadership": "I naturally take the lead in a group.",
    "risk_taking": "I am willing to take risks.",
    "public_speaking_comfort": "I am comfortable speaking in front of an audience.",
    "curiosity": "I am curious and love learning new things.",
    "routine_preference": "I prefer a fixed daily routine.",
    "excitement_seeking": "I seek out thrilling and exciting experiences.",
    "friendliness": "I am friendly towards people I have just met.",
    "planning": "I plan things well in advance.",
    "spontaneity": "I like doing things on the spur of the moment.",
    "adventurousness": "I love adventures and trying new things.",
    "reading_habit": "I enjoy reading regularly.",
    "sports_interest": "I am interested in sports and physical activities.",
    "online_social_usage": "I spend a lot of time on social media.",
    "travel_desire": "I have a strong desire to travel.",
    "gadget_usage": "I use gadgets and technology a lot.",
    "work_style_collaborative": "I prefer working in a team rather than alone.",
    "decision_speed": "I make decisions quickly.",
}


# =====================================
# 2. LOAD MODEL FILES
# =====================================

@st.cache_resource
def load_artifacts():
    def _load(name):
        with open(os.path.join(BASE_DIR, name), "rb") as f:
            return pickle.load(f)

    model = _load("personality_model.pkl")
    features = _load("features.pkl")
    scaler = _load("scaler.pkl") if USE_SCALER else None
    return model, scaler, features


model, scaler, features = load_artifacts()

# Page 0 = Home, pages 1..N = questions, last page = Result
N_Q = len(features)
RESULT_PAGE = N_Q + 1
N_PAGES = N_Q + 2


def card(key):
    """Bordered container with a stable CSS class (st-key-<key>) on newer Streamlit."""
    try:
        return st.container(border=True, key=key)
    except TypeError:
        return st.container(border=True)


def title_of(feature):
    return feature.replace("_", " ").title()


# =====================================
# 3. PAGE CONFIG + 3D STYLING
# =====================================

st.set_page_config(page_title="Predict Your Personality", page_icon="🧠", layout="wide")

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Sora:wght@500;700;800&family=DM+Sans:wght@400;500;700&display=swap');

html, body, [class*="css"], .stApp { font-family: 'DM Sans', sans-serif; }
.stApp {
  background: radial-gradient(1200px 700px at 15% -10%, #3b2a86 0%, transparent 60%),
              radial-gradient(900px 600px at 100% 110%, #1f5f6e 0%, transparent 55%),
              linear-gradient(160deg, #17123a 0%, #231a52 100%);
  background-attachment: fixed;
}
header[data-testid="stHeader"] { background: transparent; }
#MainMenu, footer { visibility: hidden; }
.block-container { padding-top: 2.2rem; max-width: 980px; }

/* ---------- Sidebar ---------- */
section[data-testid="stSidebar"] { background: #0f0b29; border-right: 1px solid #2d2461; }
section[data-testid="stSidebar"] * { color: #ece6ff; }
.side-title { font-family: 'Sora', sans-serif; font-weight: 800; font-size: 1.15rem; margin: 0 0 .2rem 0; }
.side-sub { font-size: .85rem; opacity: .75; margin-bottom: .6rem; }
section[data-testid="stSidebar"] div[role="radiogroup"] { gap: 4px; }
section[data-testid="stSidebar"] label[data-baseweb="radio"], section[data-testid="stSidebar"] label[data-testid="stRadioOption"] {
  padding: 8px 12px; border-radius: 12px; width: 100%;
  background: #1a1442; box-shadow: 0 3px 0 #0a0720;
  transition: transform .12s ease, background .12s ease;
}
section[data-testid="stSidebar"] label[data-baseweb="radio"]:hover, section[data-testid="stSidebar"] label[data-testid="stRadioOption"]:hover { transform: translateX(3px); background: #251c5c; }
section[data-testid="stSidebar"] label[data-baseweb="radio"]:has(input:checked), section[data-testid="stSidebar"] label[data-testid="stRadioOption"]:has(input:checked) {
  background: linear-gradient(135deg, #ff6f91, #ff9a6b); box-shadow: 0 3px 0 #b83f5e, 0 8px 16px rgba(255,111,145,.35);
  transform: translateX(6px);
}
section[data-testid="stSidebar"] label[data-baseweb="radio"]:has(input:checked) *, section[data-testid="stSidebar"] label[data-testid="stRadioOption"]:has(input:checked) * { color: #2a0a18; font-weight: 700; }
section[data-testid="stSidebar"] label[data-baseweb="radio"] > div:first-child { display: none; }
section[data-testid="stSidebar"] label[data-testid="stRadioOption"] > div > div:first-child { display: none; }
section[data-testid="stSidebar"] label[data-testid="stRadioOption"] { margin-bottom: 2px; }

/* ---------- Question card (3D slab) ---------- */
div[data-testid="stVerticalBlockBorderWrapper"], .st-key-qcard, .st-key-rcard {
  background: linear-gradient(145deg, #faf7ff, #e6dcff) !important; border: none !important; border-radius: 26px; padding: 1.2rem 1.6rem 1.4rem 1.6rem;
  box-shadow: 0 1px 0 #cfc1f7, 0 2px 0 #c8b9f4, 0 3px 0 #c1b0f1, 0 4px 0 #baa8ee, 0 5px 0 #b3a0eb, 0 6px 0 #ac98e8,
              0 7px 0 #a590e5, 0 8px 0 #9e88e2, 0 34px 50px rgba(0,0,0,.5);
  transform: perspective(1400px) rotateX(2.5deg); transition: transform .25s ease;
}
div[data-testid="stVerticalBlockBorderWrapper"]:hover, .st-key-qcard:hover, .st-key-rcard:hover { transform: perspective(1400px) rotateX(0deg) translateY(-3px); }
div[data-testid="stVerticalBlockBorderWrapper"] *, .st-key-qcard *, .st-key-rcard * { color: #1d1740; }
.qmeta { font-weight: 700; font-size: .95rem; color: #5b3fd0 !important; margin-bottom: .2rem; }
.qtitle { font-family: 'Sora', sans-serif; font-weight: 700; font-size: 1.05rem; color: #6b5ca8 !important; margin: 0 0 .6rem 0; }
.qtext { font-family: 'Sora', sans-serif; font-weight: 700; font-size: clamp(1.4rem, 3.4vw, 2rem); line-height: 1.25; margin: 0 0 1.4rem 0; max-width: 34ch; }
.scale { display: flex; justify-content: space-between; font-size: .85rem; color: #6b5ca8 !important; margin-top: -.3rem; }
[data-testid="stSlider"] div[role="slider"], [data-testid="stSlider"] div[data-rac][style*="position: absolute"] { background: #ff6f91 !important; box-shadow: 0 3px 0 #b83f5e; }
[data-testid="stSlider"] [data-testid="stSliderThumbValue"] { color: #1d1740 !important; font-weight: 700; }
[data-testid="stSlider"] input[type="range"] { accent-color: #ff6f91; }

/* ---------- 3D buttons ---------- */
.stButton > button {
  border: none; border-radius: 16px; padding: .75rem 1.6rem; font-family: 'Sora', sans-serif; font-weight: 700; font-size: 1rem;
  background: #d9ccff; color: #1d1740; box-shadow: 0 6px 0 #8d78d6, 0 14px 20px rgba(0,0,0,.35);
  transition: transform .1s ease, box-shadow .1s ease; width: 100%;
}
.stButton > button:hover { transform: translateY(-2px); box-shadow: 0 8px 0 #8d78d6, 0 18px 24px rgba(0,0,0,.4); color: #1d1740; }
.stButton > button:active { transform: translateY(5px); box-shadow: 0 1px 0 #8d78d6, 0 4px 8px rgba(0,0,0,.35); }
.stButton > button:focus-visible { outline: 3px solid #3ddbc2; outline-offset: 3px; }
.stButton > button:disabled { opacity: .45; transform: none; box-shadow: 0 6px 0 #8d78d6; }
.stButton > button[kind="primary"], .stButton > button[data-testid="stBaseButton-primary"] {
  background: linear-gradient(135deg, #ff6f91, #ff9a6b); color: #2a0a18; box-shadow: 0 6px 0 #b83f5e, 0 14px 20px rgba(0,0,0,.35);
}
.stButton > button[kind="primary"]:hover, .stButton > button[data-testid="stBaseButton-primary"]:hover { box-shadow: 0 8px 0 #b83f5e, 0 18px 24px rgba(0,0,0,.4); color: #2a0a18; }
.stButton > button[kind="primary"]:active, .stButton > button[data-testid="stBaseButton-primary"]:active { box-shadow: 0 1px 0 #b83f5e, 0 4px 8px rgba(0,0,0,.35); }

/* ---------- Result ---------- */
.result-type { font-family: 'Sora', sans-serif; font-weight: 800; font-size: clamp(2.6rem, 8vw, 4.4rem); text-align: center; margin: .2rem 0 0 0;
  text-shadow: 0 1px 0 #cbbcf5, 0 2px 0 #bfaef0, 0 3px 0 #b3a0eb, 0 4px 0 #a792e6, 0 12px 18px rgba(60,40,140,.35); }
.result-emoji { text-align: center; font-size: 3rem; }
.result-desc { text-align: center; max-width: 46ch; margin: .6rem auto 1.2rem auto; font-size: 1.05rem; }
.bar-row { margin: .7rem 0; }
.bar-label { display: flex; justify-content: space-between; font-weight: 700; margin-bottom: .25rem; }
.bar-track { height: 20px; background: #d6c9fb; border-radius: 12px; box-shadow: inset 0 3px 5px rgba(60,40,140,.3); }
.bar-fill { height: 20px; border-radius: 12px; background: linear-gradient(180deg, #7be8d5, #2fbfa8); box-shadow: 0 4px 0 #1f8f7d, 0 8px 12px rgba(0,0,0,.25); }
.bar-fill.top { background: linear-gradient(180deg, #ff9fb4, #ff6f91); box-shadow: 0 4px 0 #b83f5e, 0 8px 12px rgba(0,0,0,.25); }
.note { font-size: .85rem; opacity: .75; }
.pagehint { color: #cfc6f5; text-align: center; margin-top: 1rem; font-size: .95rem; }
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


# =====================================
# 4. SESSION STATE + NAVIGATION
# =====================================

st.session_state.setdefault("page", 0)
st.session_state.setdefault("nav_radio", 0)
st.session_state.setdefault("answers", {f: 5 for f in features})
st.session_state.setdefault("seen", set())


def go(p):
    p = max(0, min(N_PAGES - 1, p))
    st.session_state.page = p
    st.session_state.nav_radio = p      # keep the sidebar highlight in sync


def sync_nav():
    st.session_state.page = st.session_state.nav_radio


def save_answer(feature):
    st.session_state.answers[feature] = st.session_state[f"w_{feature}"]


def restart():
    st.session_state.answers = {f: 5 for f in features}
    st.session_state.seen = set()
    go(0)


def nav_label(p):
    if p == 0:
        return "🏠  Home"
    if p == RESULT_PAGE:
        return "🎯  Your Result"
    return f"Q{p}.  {title_of(features[p - 1])}"


with st.sidebar:
    st.markdown("<p class='side-title'>🧠 Predict your personality</p>", unsafe_allow_html=True)
    st.markdown("<p class='side-sub'>Pick any question, or use Next and Previous.</p>", unsafe_allow_html=True)
    st.progress(len(st.session_state.seen) / N_Q, text=f"{len(st.session_state.seen)} of {N_Q} questions visited")
    st.radio("Navigation", options=list(range(N_PAGES)), index=st.session_state.page, format_func=nav_label,
             key="nav_radio", on_change=sync_nav, label_visibility="collapsed")

page = st.session_state.page



# =====================================
# 4b. HOME HERO (interactive 3D cube + title)
# =====================================

HOME_HTML = """
<!doctype html>
<html><head><meta charset="utf-8">
<style>
@import url('https://fonts.googleapis.com/css2?family=Sora:wght@700;800&display=swap');
html, body { margin: 0; height: 100%; background: transparent; overflow: hidden; }
body { display: flex; flex-direction: column; align-items: center; justify-content: center; font-family: 'Sora', sans-serif; }

.stage { width: 220px; height: 220px; perspective: 900px; cursor: grab; touch-action: none; user-select: none; -webkit-user-select: none;
  transition: transform .35s cubic-bezier(.2,.8,.2,1); margin-top: 8px; }
.stage.hover { transform: translateY(-26px) scale(1.06); }
.stage.drag { cursor: grabbing; }
.cube { position: relative; width: 100%; height: 100%; transform-style: preserve-3d; }
.face { position: absolute; inset: 0; display: flex; align-items: center; justify-content: center; border-radius: 16px;
  font-weight: 800; font-size: 1.7rem; letter-spacing: .01em; backface-visibility: hidden;
  border: 2px solid rgba(255,255,255,.65); box-shadow: inset 0 0 28px rgba(255,255,255,.35); }
/* the three personality types meet at one corner */
.f-front  { transform: translateZ(110px); background: linear-gradient(145deg,#ffd9e2,#ff9fb4); color: #4a0f22; }          /* Introvert */
.f-right  { transform: rotateY(90deg) translateZ(110px); background: linear-gradient(145deg,#d6fff5,#6fe3cd); color: #06362e; } /* Extrovert */
.f-top    { transform: rotateX(90deg) translateZ(110px); background: linear-gradient(145deg,#fff1c2,#ffcf5c); color: #4a3300; }   /* Ambivert */
/* the opposite corner carries the invitation */
.f-back   { transform: rotateY(180deg) translateZ(110px); background: linear-gradient(145deg,#2b2266,#18123f); color: #f6f1ff; }
.f-left   { transform: rotateY(-90deg) translateZ(110px); background: linear-gradient(145deg,#352a7d,#1d1648); color: #f6f1ff; }
.f-bottom { transform: rotateX(-90deg) translateZ(110px); background: linear-gradient(145deg,#41338f,#241b57); color: #f6f1ff; }

.shadow { width: 170px; height: 24px; margin-top: 34px; border-radius: 50%;
  background: radial-gradient(closest-side, rgba(0,0,0,.6), transparent); filter: blur(5px);
  transition: transform .35s ease, opacity .35s ease; }
.shadow.hover { transform: scale(.72); opacity: .55; }

.title { text-align: center; color: #f6f1ff; font-weight: 800; line-height: 1.02; margin: 26px 0 0 0;
  font-size: clamp(3rem, 10vw, 6.4rem);
  text-shadow: 0 1px 0 #6c58c9, 0 2px 0 #6451c0, 0 3px 0 #5c49b6, 0 4px 0 #5441ac, 0 5px 0 #4c39a2, 0 6px 0 #44319a, 0 18px 30px rgba(0,0,0,.55); }
.hint { margin-top: 14px; color: #bdb2ee; font-size: .95rem; font-weight: 700; opacity: .85; }
</style></head>
<body>
<div class="stage" id="stage"><div class="cube" id="cube">
  <div class="face f-front">Introvert</div>
  <div class="face f-right">Extrovert</div>
  <div class="face f-top">Ambivert</div>
  <div class="face f-back">Let&rsquo;s</div>
  <div class="face f-left">Find</div>
  <div class="face f-bottom">Yours</div>
</div></div>
<div class="shadow" id="shadow"></div>
<div class="title">Predict your<br>personality</div>
<div class="hint">Hover and drag the cube</div>
<script>
(function () {
  var stage = document.getElementById('stage'), cube = document.getElementById('cube'), shadow = document.getElementById('shadow');
  var rx = -28, ry = -35, vx = 0, vy = 0, hover = false, drag = false, lx = 0, ly = 0;
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  function render() { cube.style.transform = 'rotateX(' + rx + 'deg) rotateY(' + ry + 'deg)'; }

  function tick() {
    if (!drag) {
      if (hover || Math.abs(vx) > 0.02 || Math.abs(vy) > 0.02) {
        ry += vx; rx += vy; vx *= 0.94; vy *= 0.94;         // coast after a flick
      } else if (!reduce) {
        ry -= 0.22;                                          // slow idle spin
      }
    }
    render();
    requestAnimationFrame(tick);
  }

  function setHover(on) {
    hover = on;
    if (reduce) return;
    stage.classList.toggle('hover', on); shadow.classList.toggle('hover', on);
  }
  stage.addEventListener('pointerenter', function () { setHover(true); });
  stage.addEventListener('pointerleave', function () { if (!drag) setHover(false); });

  stage.addEventListener('pointerdown', function (e) {
    drag = true; lx = e.clientX; ly = e.clientY; vx = vy = 0;
    stage.classList.add('drag'); stage.setPointerCapture(e.pointerId);
  });
  stage.addEventListener('pointermove', function (e) {
    if (!drag) return;
    var dx = e.clientX - lx, dy = e.clientY - ly; lx = e.clientX; ly = e.clientY;
    ry += dx * 0.6; rx -= dy * 0.6; vx = dx * 0.6; vy = -dy * 0.6;
  });
  function end(e) {
    if (!drag) return;
    drag = false; stage.classList.remove('drag');
    try { stage.releasePointerCapture(e.pointerId); } catch (err) {}
    if (!stage.matches(':hover')) setHover(false);
  }
  stage.addEventListener('pointerup', end);
  stage.addEventListener('pointercancel', end);

  render(); tick();
})();
</script>
</body></html>
"""

# =====================================
# 5. PAGES
# =====================================

def home_page():
    # st.iframe exists in newer Streamlit; older versions use components.html
    if hasattr(st, "iframe"):
        st.iframe(HOME_HTML, height=640)
    else:
        components.html(HOME_HTML, height=640)
    _, mid, _ = st.columns([1, 1, 1])
    with mid:
        st.button("Start", type="primary", on_click=go, args=(1,), use_container_width=True)


def question_page(p):
    feature = features[p - 1]
    st.session_state.seen.add(p - 1)

    with card("qcard"):
        st.markdown(
            f"<div class='qmeta'>Question {p} of {N_Q}</div>"
            f"<div class='qtitle'>{title_of(feature)}</div>"
            f"<div class='qtext'>{QUESTIONS.get(feature, title_of(feature))}</div>",
            unsafe_allow_html=True,
        )
        st.slider(
            title_of(feature), min_value=1, max_value=10,
            value=st.session_state.answers[feature], key=f"w_{feature}",
            on_change=save_answer, args=(feature,), label_visibility="collapsed",
        )
        st.markdown("<div class='scale'><span>1 · Not like me</span><span>10 · Exactly like me</span></div>",
                    unsafe_allow_html=True)

    st.write("")
    left, right = st.columns(2)
    with left:
        st.button("◀  Previous", on_click=go, args=(p - 1,), use_container_width=True, key="prev")
    with right:
        last = p == N_Q
        st.button("See result  ▶" if last else "Next  ▶", type="primary",
                  on_click=go, args=(p + 1,), use_container_width=True, key="next")


def result_page():
    skipped = N_Q - len(st.session_state.seen)

    with card("rcard"):
        if skipped:
            st.markdown(f"<p class='note'>You have not opened {skipped} question(s). They use the default value of 5.</p>",
                        unsafe_allow_html=True)

        input_df = pd.DataFrame([st.session_state.answers], columns=features)
        data = scaler.transform(input_df) if (USE_SCALER and scaler is not None) else input_df

        prediction = model.predict(data)[0]
        result = PERSONALITY_LABELS.get(prediction, f"Class {prediction}")
        emoji, desc = TYPE_INFO.get(result, ("🧠", ""))

        st.markdown(
            f"<div class='result-emoji'>{emoji}</div><div class='result-type'>{result}</div>"
            f"<div class='result-desc'>{desc}</div>",
            unsafe_allow_html=True,
        )

        if hasattr(model, "predict_proba"):
            probs = model.predict_proba(data)[0]
            rows = sorted(zip([PERSONALITY_LABELS.get(c, str(c)) for c in model.classes_], probs * 100),
                          key=lambda x: -x[1])
            html = ""
            for i, (name, val) in enumerate(rows):
                cls = "bar-fill top" if i == 0 else "bar-fill"
                html += (f"<div class='bar-row'><div class='bar-label'><span>{name}</span><span>{val:.1f}%</span></div>"
                         f"<div class='bar-track'><div class='{cls}' style='width:{max(val, 1.5):.1f}%'></div></div></div>")
            st.markdown(html, unsafe_allow_html=True)

        st.markdown("<p class='note'>Model estimate for fun and learning, not a psychological diagnosis.</p>",
                    unsafe_allow_html=True)

    st.write("")
    left, right = st.columns(2)
    with left:
        st.button("◀  Previous", on_click=go, args=(N_Q,), use_container_width=True, key="prev_r")
    with right:
        st.button("Start over", type="primary", on_click=restart, use_container_width=True, key="restart")


if page == 0:
    home_page()
elif page == RESULT_PAGE:
    result_page()
else:
    question_page(page)
>>>>>>> a91e0152c6de5a795d069107a6ec15e808476d02
