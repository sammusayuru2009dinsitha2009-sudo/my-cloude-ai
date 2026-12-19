import os
import streamlit as st
from google import genai
from google.genai import types
from openai import OpenAI
import firebase_admin
from firebase_admin import credentials, firestore

st.set_page_config(page_title="3D Game Dev Cloud AI", page_icon="🎮", layout="wide")

   if not firebase_admin._apps:
   cred = credentials.Certificate(dict(st.secrets["firebase"]))
   firebase_admin.initialize_app(cred)
   db = firestore.client()

GEMINI_KEY = os.environ.get("GEMINI_API_KEY", "")
OPENROUTER_KEY = os.environ.get("OPENROUTER_API_KEY", "")

AI_MODELS = {
    "⚡ Boron (Gemini 2.5 Flash - වේගවත්)": {"provider": "gemini", "model": "gemini-2.5-flash", "thinking": 0, "cost": 1},
    "🧠 Neon (Gemini 2.5 Pro - සංකීර්ණ 3D Coding)": {"provider": "gemini", "model": "gemini-2.5-pro", "thinking": 8192, "cost": 5},
    "💻 Claude 3.5 Sonnet (වෘත්තීය Coding AI)": {"provider": "openrouter", "model": "anthropic/claude-3.5-sonnet", "cost": 6},
    "🚀 DeepSeek R1 (Free Reasoning AI)": {"provider": "openrouter", "model": "deepseek/deepseek-r1:free", "cost": 1},
    "🦙 Llama 3.3 70B (Meta AI)": {"provider": "openrouter", "model": "meta-llama/llama-3.3-70b-instruct:free", "cost": 1},
}

def get_or_create_user(email):
    user_ref = db.collection("users").document(email)
    doc = user_ref.get()
    if doc.exists:
        return doc.to_dict().get("credits", 0)
    user_ref.set({"email": email, "credits": 20})
    return 20

def update_credits(email, new_credits):
    db.collection("users").document(email).update({"credits": new_credits})

st.title("🎮 3D Game Dev Cloud AI Platform")

with st.sidebar:
    st.header("👤 ඔබේ ගිණුම")
    user_email = st.text_input("Email ලිපිනය ඇතුළත් කරන්න:")
    if not user_email:
        st.info("පටන් ගැනීමට ඔබේ Email එක ඇතුළත් කරන්න (නොමිලේ Credits 20ක් ලැබේ).")
        st.stop()
        
    current_credits = get_or_create_user(user_email)
    st.metric("ඉතිරි Credits", f"{current_credits} Credits")
    
    st.divider()
    st.header("🤖 AI මොඩලය තෝරන්න")
    selected_name = st.selectbox("AI මොඩලය:", list(AI_MODELS.keys()))
    model_info = AI_MODELS[selected_name]
    st.caption(f"වැය වන Credits ගණන: **{model_info['cost']}**")

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt := st.chat_input("ඔබට අවශ්‍ය 3D Game කේතය (Godot 4) විස්තර කරන්න..."):
    current_credits = get_or_create_user(user_email)
    cost = model_info["cost"]
    
    if current_credits < cost:
        st.error(f"⚠️ ප්‍රමාණවත් Credits නොමැත! අවශ්‍යයි: {cost}")
        st.stop()

    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner(f"{selected_name} සිතමින් පවතී..."):
            try:
                system_msg = "ඔබ Senior 3D Game Developer (Godot 4 / GDScript) කෙනෙකි. පිරිසිදු GDScript කේත, Vector3 ගණිතය සහ 3D Scene සැලසුම් ලබා දෙන්න."
                
                if model_info["provider"] == "gemini":
                    client = genai.Client(api_key=GEMINI_KEY)
                    res = client.models.generate_content(
                        model=model_info["model"],
                        contents=prompt,
                        config=types.GenerateContentConfig(
                            system_instruction=system_msg,
                            thinking_config=types.ThinkingConfig(thinking_budget=model_info["thinking"]),
                        )
                    )
                    reply = res.text
                else:
                    or_client = OpenAI(base_url="https://openrouter.ai", api_key=OPENROUTER_KEY)
                    res = or_client.chat.completions.create(
                        model=model_info["model"],
                        messages=[
                            {"role": "system", "content": system_msg},
                            {"role": "user", "content": prompt}
                        ]
                    )
                    reply = res.choices[0].message.content

                update_credits(user_email, current_credits - cost)
                st.markdown(reply)
                st.session_state.messages.append({"role": "assistant", "content": reply})
                st.rerun()
            except Exception as e:
                st.error(f"දෝෂයක් ඇති විය: {e}")
