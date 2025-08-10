import streamlit as st
from pathlib import Path
st.set_page_config(page_title="VyapariBot 💼", page_icon="💼", layout="wide")
st.title("🤖 VyapariBot – AI Business Assistant")
st.write("Your smart partner to build, grow, and market your business using AI.\n\nSet your OpenRouter API key as an environment variable:\n`setx OPENROUTER_API_KEY "sk-or-..."` (Windows) or export on Linux/Mac.")
st.sidebar.title("Tools")
st.sidebar.markdown("Use the menu to open different tools (each is a Streamlit page).")
st.markdown("---\nSelect a tool from the left to get started.")
st.info("Tip: If pages don't appear, make sure the 'pages' folder is next to this file and restart Streamlit.")    
