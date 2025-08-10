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

st.header("📌 Smart Business Idea Generator")
interest = st.text_input("What's your interest or skill?")
location = st.text_input("Target Location (optional)")
budget = st.text_input("Budget (optional)")
if st.button("Generate Idea"):
    prompt = f"Suggest 3 unique, low-cost business ideas for someone with skills: {interest}. Location: {location}. Budget: {budget}. Provide business name, 5 step starter plan, and quick revenue estimate."
    with st.spinner("Thinking..."):
        out = ask_ai(prompt, max_tokens=400)
        st.markdown(out)
