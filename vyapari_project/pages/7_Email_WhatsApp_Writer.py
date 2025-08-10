import streamlit as st
import requests, os, json
st.set_page_config(layout="centered")
API_KEY = os.getenv("OPENROUTER_API_KEY", "")  # Set via `setx OPENROUTER_API_KEY "sk-..."`
API_URL = "https://openrouter.ai/api/v1/chat/completions"
MODEL = "deepseek/deepseek-chat"  # OpenRouter-compatible model id
def ask_ai(prompt, max_tokens=500):
    if not API_KEY:
        return "❌ API key missing. Set OPENROUTER_API_KEY environment variable."
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": "You are VyapariBot, a helpful business assistant for Indian small businesses."},
            {"role": "user", "content": prompt}
        ],
        "max_tokens": max_tokens
    }
    try:
        r = requests.post(API_URL, headers=headers, json=payload, timeout=60)
        r.raise_for_status()
        data = r.json()
        # Support different response shapes
        if "choices" in data and len(data["choices"])>0:
            return data["choices"][0].get("message",{}).get("content","")
        if "output" in data:
            return json.dumps(data["output"])
        return str(data)
    except Exception as e:
        return f"❌ API Error: {str(e)}\nResponse: {getattr(e, 'response', '')}"

st.header("📨 Email & WhatsApp Writer")
audience = st.text_input("Audience (e.g., customer, investor, supplier)")
purpose = st.text_area("What is the message about?")
tone = st.selectbox("Tone", ["Professional", "Friendly", "Persuasive"])
if st.button("Generate Message"):
    prompt = f"Write a {tone.lower()} email and a short WhatsApp message for {audience} about: {purpose}"
    st.markdown(ask_ai(prompt, max_tokens=350))
