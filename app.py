import os
import uuid
import streamlit as st
from google import genai
from google.genai import types
from openai import OpenAI
import firebase_admin
from firebase_admin import credentials, firestore

st.set_page_config(page_title="Antigravity AI Studio", page_icon="✦", layout="wide")

st.markdown("""
<style>
    .stApp { background-color: #131314; color: #e3e3e3; font-family: 'Segoe UI', sans-serif; }
    [data-testid="stSidebar"] { background-color: #1e1f20; border-right: 1px solid #2d2f31; }
    .stButton > button {
        background-color: #282a2c; color: #e3e3e3; border: 1px solid #3c4043;
        border-radius: 20px; padding: 6px 16px; width: 100%; text-align: left;
    }
    .stButton > button:hover { background-color: #333537; border-color: #ffd700; }
    .hero-title {
        font-size: 2.4rem; font-weight: 600;
        background: linear-gradient(90deg, #ffd700, #ffb700, #9b72cb);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
        margin-bottom: 0.2rem;
    }
    .stChatInputContainer { border-radius: 28px !important; background-color: #1e1f20 !important; }

    /* Golden Rotating Glowing Orbs Loader */
    .gold-loader-box {
        display: flex; align-items: center; gap: 18px; padding: 14px 20px;
        background: rgba(255, 215, 0, 0.05); border: 1px solid rgba(255, 215, 0, 0.25);
        border-radius: 16px; margin: 10px 0;
    }
    .gold-orbit { position: relative; width: 44px; height: 44px; animation: spinGold 1.4s linear infinite; }
    .gold-orb {
        position: absolute; width: 12px; height: 12px; border-radius: 50%;
        background: radial-gradient(circle at 30% 30%, #fffbe6, #ffd700 55%, #b8860b);
        box-shadow: 0 0 10px #ffd700, 0 0 20px #ffaa00, 0 0 30px rgba(255, 215, 0, 0.6);
        animation: pulseGlow 1.4s ease-in-out infinite alternate;
    }
    .orb-1 { top: 0; left: 16px; }
    .orb-2 { top: 16px; right: 0; animation-delay: 0.35s; }
    .orb-3 { bottom: 0; left: 16px; animation-delay: 0.7s; }
    .orb-4 { top: 16px; left: 0; animation-delay: 1.05s; }

    @keyframes spinGold { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }
    @keyframes pulseGlow {
        0% { transform: scale(0.85); filter: brightness(0.9); }
        100% { transform: scale(1.2); filter: brightness(1.4); }
    }
    .gold-loader-text {
        color: #ffd700; font-weight: 500; font-size: 15px;
        letter-spacing: 0.4px; text-shadow: 0 0 8px rgba(255, 215, 0, 0.4);
    }
</style>
""", unsafe_allow_html=True)

# 1. Firebase Fast Caching (එක පාරක් පමණක් සම්බන්ධ වේ - ඉතා වේගවත්)
@st.cache_resource
def init_firebase():
    if not firebase_admin._apps:
        cred = credentials.Certificate(dict(st.secrets["firebase"]))
        firebase_admin.initialize_app(cred)
    return firestore.client()

db = init_firebase()

GEMINI_KEY = st.secrets.get("GEMINI_API_KEY", os.environ.get("GEMINI_API_KEY", ""))
OPENROUTER_KEY = st.secrets.get("OPENROUTER_API_KEY", os.environ.get("OPENROUTER_API_KEY", ""))

AI_MODELS = {
    "⚡ Boron (Gemini 2.5 Flash)": {"provider": "gemini", "model": "gemini-2.5-flash", "thinking": 0, "cost": 1},
    "🧠 Neon (Gemini 2.5 Pro)": {"provider": "gemini", "model": "gemini-2.5-pro", "thinking": 8192, "cost": 5},
    "💧 Hydrogen (GPT-4 Turbo)": {"provider": "openrouter", "model": "openai/gpt-4-turbo", "cost": 7},
    "🛸 Antigravity (GPT-4o)": {"provider": "openrouter", "model": "openai/gpt-4o", "cost": 6},
    "🌌 Helium (Grok 2)": {"provider": "openrouter", "model": "x-ai/grok-2-1212", "cost": 6},
    "👑 Carbon (Claude Opus)": {"provider": "openrouter", "model": "anthropic/claude-3-opus", "cost": 8},
    "💻 Claude 3.5 Sonnet": {"provider": "openrouter", "model": "anthropic/claude-3.5-sonnet", "cost": 6},
    "🚀 DeepSeek R1 (Free)": {"provider": "openrouter", "model": "deepseek/deepseek-r1:free", "cost": 1},
    "🦙 Llama 3.3 70B (Free)": {"provider": "openrouter", "model": "meta-llama/llama-3.3-70b-instruct:free", "cost": 1},
}

AGENT_MODES = {
    "🛸 Antigravity 3D Architect": "ඔබ Antigravity 3D Game Architect (Godot 4 / GDScript) කෙනෙකි. පිරිසිදු GDScript කේත, Scene Tree සැලසුම් සහ 4GB RAM වලට ගැළපෙන ප්‍රශස්ත විසඳුම් ලබා දෙන්න.",
    "⚡ Fast Code Builder": "ඔබ Senior Godot 4 Developer කෙනෙකි. කෙලින්ම වැඩ කරන GDScript කේතය කෙටියෙන් ලබා දෙන්න.",
    "🐛 Bug Fixer & Optimizer": "ඔබ Godot 4 Debugging විශේෂඥයෙකි. කේතයේ දෝෂ නිවැරදි කර 60 FPS වේගයට සකසන්න."
}

def sync_user_data(email):
    email = email.strip().lower()
    if st.session_state.get("loaded_email") == email:
        return
    try:
        user_ref = db.collection("users").document(email)
        doc = user_ref.get(timeout=5.0)
        if doc.exists:
            st.session_state.credits = doc.to_dict().get("credits", 0)
        else:
            user_ref.set({"email": email, "credits": 25}, timeout=5.0)
            st.session_state.credits = 25

        docs = user_ref.collection("threads").limit(8).stream(timeout=5.0)
        st.session_state.saved_threads = {d.id: d.to_dict() for d in docs}
        st.session_state.loaded_email = email
    except Exception:
        st.session_state.credits = 25
        st.session_state.saved_threads = {}
        st.session_state.loaded_email = email

def update_credits_db(email, new_credits):
    st.session_state.credits = new_credits
    try:
        db.collection("users").document(email.strip().lower()).update({"credits": new_credits}, timeout=5.0)
    except Exception:
        pass

def save_thread_db(email, thread_id, title, messages):
    st.session_state.saved_threads[thread_id] = {"title": title, "messages": messages}
    try:
        db.collection("users").document(email.strip().lower()).collection("threads").document(thread_id).set({
            "title": title,
            "messages": messages,
            "updated_at": firestore.SERVER_TIMESTAMP
        }, timeout=5.0)
    except Exception:
        pass

if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid.uuid4())[:8]
if "messages" not in st.session_state:
    st.session_state.messages = []
if "thread_title" not in st.session_state:
    st.session_state.thread_title = "New Thread"
if "credits" not in st.session_state:
    st.session_state.credits = 25
if "saved_threads" not in st.session_state:
    st.session_state.saved_threads = {}

with st.sidebar:
    st.markdown("### ✦ Antigravity AI")

    if st.button("✏️  New thread"):
        st.session_state.thread_id = str(uuid.uuid4())[:8]
        st.session_state.messages = []
        st.session_state.thread_title = "New Thread"
        st.rerun()

    st.divider()
    user_email = st.text_input("👤 Email ලිපිනය:", placeholder="ඔබේ Email එක ඇතුළත් කරන්න...")
    if not user_email:
        st.info("පටන් ගැනීමට Email එක දමා Enter ඔබන්න (Credits 25ක් නොමිලේ).")
        st.stop()

    sync_user_data(user_email)
    st.metric("⚡ Cloud Credits", f"{st.session_state.credits}")

    st.divider()
    st.caption("Recent")
    for tid, tdata in st.session_state.saved_threads.items():
        if st.button(f"💬 {tdata.get('title', 'Chat')[:22]}...", key=tid):
            st.session_state.thread_id = tid
            st.session_state.messages = tdata.get("messages", [])
            st.session_state.thread_title = tdata.get("title", "Chat")
            st.rerun()

    st.divider()
    with st.expander("⚙️ Settings & AI Models", expanded=True):
        selected_name = st.selectbox("AI Model:", list(AI_MODELS.keys()))
        selected_agent = st.selectbox("Agent Mode:", list(AGENT_MODES.keys()))
        model_info = AI_MODELS[selected_name]
        st.caption(f"වැය වන Credits: **{model_info['cost']}**")

if len(st.session_state.messages) == 0:
    st.markdown('<div style="margin-top: 60px;"></div>', unsafe_allow_html=True)
    st.markdown('<p class="hero-title">Hello, 3D Creator</p>', unsafe_allow_html=True)
    st.markdown("#### අද අපි මොන වගේ 3D Game පද්ධතියක්ද හදන්නේ?")
    st.write("")
    c1, c2, c3 = st.columns(3)
    quick_prompt = None
    if c1.button("🏃 3D Player Controller"):
        quick_prompt = "Godot 4 CharacterBody3D සඳහා Camera අනුව හැරෙන 3D Player movement සහ Jump GDScript කේතය දෙන්න."
    if c2.button("🚗 3D Vehicle Physics"):
        quick_prompt = "Godot 4 VehicleBody3D සඳහා සම්පූර්ණ 3D Car driving සහ brake GDScript කේතය දෙන්න."
    if c3.button("👾 Enemy AI Navigation"):
        quick_prompt = "Godot 4 NavigationAgent3D පාවිච්චි කරලා Player පස්සෙන් එන Enemy AI කේතය දෙන්න."
else:
    quick_prompt = None
    for idx, msg in enumerate(st.session_state.messages):
        with st.chat_message(msg["role"], avatar="✦" if msg["role"] == "assistant" else "👤"):
            st.markdown(msg["content"])
            if msg["role"] == "assistant" and "```" in msg["content"]:
                if "```gdscript" in msg["content"]:
                    code_part = msg["content"].split("```gdscript")[1].split("```")[0]
                else:
                    code_part = msg["content"].split("```")[1].split("```")[0]
                st.download_button("⬇️ Download .gd Script", data=code_part.strip(), file_name=f"script_{idx}.gd", key=f"dl_{idx}")

user_input = st.chat_input("Ask anything...")
prompt = quick_prompt if quick_prompt else user_input

if prompt:
    cost = model_info["cost"]
    if st.session_state.credits < cost:
        st.error(f"⚠️ ප්‍රමාණවත් Credits නොමැත! අවශ්‍යයි: {cost}")
        st.stop()

    if len(st.session_state.messages) == 0:
        st.session_state.thread_title = prompt[:28]

    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user", avatar="👤"):
        st.markdown(prompt)

    with st.chat_message("assistant", avatar="✦"):
        loader_placeholder = st.empty()
        loader_placeholder.markdown(f"""
        <div class="gold-loader-box">
            <div class="gold-orbit">
                <div class="gold-orb orb-1"></div>
                <div class="gold-orb orb-2"></div>
