# vyapari.py — FINAL single-file VyapariBot (embedded SVG logo, dark/light toggle, polished UI)
# IMPORTANT: Set OPENROUTER_API_KEY in your environment before running.

import os
import io
import csv
import time
import json
import requests
import streamlit as st
from datetime import datetime
from io import StringIO

# ---------------- CONFIG ----------------
st.set_page_config(page_title="VyapariBot — Ultimate", page_icon="💼", layout="wide")
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
MODEL = os.getenv("VYAPARI_MODEL", "deepseek/deepseek-chat")
API_URL = "https://openrouter.ai/api/v1/chat/completions"

# ---------------- THEME CSS ----------------
BASE_CSS = """
:root { --radius:12px; --gap:14px; --muted: #7b8794; --accent1:#7c3aed; --accent2:#06b6d4; }
* { font-family: Inter, Roboto, system-ui, -apple-system, "Segoe UI", Arial; }
.app-header { padding:16px; border-radius:var(--radius); margin-bottom:12px; display:flex; align-items:center; gap:12px; justify-content:space-between; }
.brand-name { font-weight:700; font-size:20px; }
.subtitle { color:var(--muted); font-size:13px; margin-top:4px; }
.card { padding:14px; border-radius:10px; border:1px solid var(--border); background:var(--card-bg); box-shadow:var(--shadow); margin-bottom:12px; }
.tool-title { font-weight:700; font-size:18px; margin-bottom:6px; }
.small-muted { color:var(--muted); font-size:13px; }
.response { padding:12px; border-radius:10px; border:1px solid var(--border); background:var(--resp-bg); white-space:pre-wrap; }
.kv { color:var(--muted); font-size:13px; }
.btn { padding:8px 12px; border-radius:10px; border:none; color:white; background: linear-gradient(90deg,var(--accent1),var(--accent2)); }
.dot { display:inline-block; width:8px; height:8px; border-radius:50%; margin-right:6px; background:var(--muted); animation:bounce 1s infinite; }
.dot:nth-child(2){ animation-delay:0.12s } .dot:nth-child(3){ animation-delay:0.24s }
@keyframes bounce{0%{transform:translateY(0)}50%{transform:translateY(-6px)}100%{transform:translateY(0)}}
.footer { margin-top:12px; color:var(--muted); font-size:13px; text-align:center; }
"""

DARK_VARS = """
:root{
  --bg:#071024; --card-bg: linear-gradient(180deg, rgba(255,255,255,0.02), rgba(255,255,255,0.01));
  --resp-bg: rgba(255,255,255,0.01); --border: rgba(255,255,255,0.04);
  --muted:#94a3b8; --accent1:#7c3aed; --accent2:#06b6d4; --shadow:0 10px 30px rgba(2,6,23,0.6);
}
body, html, .stApp { background: linear-gradient(180deg,var(--bg), #04101a) !important; color: #e6eef8 !important; }
"""

LIGHT_VARS = """
:root{
  --bg:#f7fafc; --card-bg:#ffffff; --resp-bg: rgba(0,0,0,0.02); --border: rgba(0,0,0,0.06);
  --muted:#475569; --accent1:#06b6d4; --accent2:#7c3aed; --shadow:0 8px 24px rgba(14,20,30,0.06);
}
body, html, .stApp { background: linear-gradient(180deg,var(--bg), #eaf2f7) !important; color: #071024 !important; }
"""

# inject Google font
st.markdown("<link href='https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap' rel='stylesheet'>", unsafe_allow_html=True)
if "theme" not in st.session_state:
    st.session_state.theme = "dark"  # default

# apply CSS based on theme (no rerun needed; Streamlit reruns on click)
if st.session_state.theme == "light":
    st.markdown(f"<style>{BASE_CSS}{LIGHT_VARS}</style>", unsafe_allow_html=True)
else:
    st.markdown(f"<style>{BASE_CSS}{DARK_VARS}</style>", unsafe_allow_html=True)

# ---------------- embedded SVG logo ----------------
SVG_LOGO = """
<svg width="44" height="44" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
  <rect width="24" height="24" rx="5" fill="#7c3aed"/>
  <path d="M7 12h10" stroke="white" stroke-width="1.4" stroke-linecap="round"/>
  <path d="M7 16h6" stroke="white" stroke-width="1.4" stroke-linecap="round"/>
</svg>
"""

# ---------------- HELPERS ----------------
def ask_ai(prompt, max_tokens=500, temperature=0.7, retries=2, timeout=60):
    if not OPENROUTER_API_KEY:
        return "❌ API key missing. Set OPENROUTER_API_KEY env var and restart."
    headers = {"Authorization": f"Bearer {OPENROUTER_API_KEY}", "Content-Type": "application/json"}
    payload = {"model": MODEL,
               "messages": [{"role":"system","content":"You are VyapariBot — concise, actionable Indian business advisor."},
                            {"role":"user","content":prompt}],
               "max_tokens": max_tokens, "temperature": temperature}
    last_err = None
    for attempt in range(retries + 1):
        try:
            r = requests.post(API_URL, headers=headers, json=payload, timeout=timeout)
            r.raise_for_status()
            data = r.json()
            if isinstance(data, dict):
                if "error" in data:
                    return f"❌ API Error: {data['error']}"
                if "choices" in data and data["choices"]:
                    ch = data["choices"][0]
                    if isinstance(ch.get("message"), dict):
                        return ch["message"].get("content","").strip()
                    if "text" in ch:
                        return ch["text"].strip()
                    if "content" in ch:
                        return ch["content"].strip()
            return json.dumps(data)
        except requests.exceptions.HTTPError as e:
            try:
                return f"HTTP Error {r.status_code}: {r.text}"
            except:
                return f"HTTP Error: {e}"
        except requests.exceptions.RequestException as e:
            last_err = e
            time.sleep(0.6)
        except Exception as e:
            return f"❌ Unexpected error: {e}"
    return f"❌ API request failed after retries: {last_err}"

def safe_download(label, content, filename, mime="text/plain"):
    if content is None:
        st.error("Nothing to download.")
        return
    if isinstance(content, (StringIO, io.StringIO)):
        content = content.getvalue()
    if isinstance(content, bytes):
        data = content
    else:
        data = str(content).encode("utf-8")
    st.download_button(label=label, data=data, file_name=filename, mime=mime)

def push_history(title, content):
    if "history" not in st.session_state:
        st.session_state.history = []
    st.session_state.history.insert(0, {"title": title, "time": datetime.now().isoformat(timespec="seconds"), "content": content})
    st.session_state.history = st.session_state.history[:80]

def split_to_cards(text):
    if not text:
        return []
    if '---' in text:
        parts = [p.strip() for p in text.split('---') if p.strip()]
        return parts
    parts = [p.strip() for p in text.split("\n\n") if p.strip()]
    return parts

def render_card(title, body, downloadable=True):
    with st.expander(title, expanded=True):
        st.markdown(f"<div class='response'>{body}</div>", unsafe_allow_html=True)
        if downloadable:
            safe_download("📥 Download", body, f"{title.replace(' ','_')}.txt")

def thinking_placeholder():
    ph = st.empty()
    ph.markdown("<div class='small-muted'>Thinking <span class='dot'></span><span class='dot'></span><span class='dot'></span></div>", unsafe_allow_html=True)
    return ph

# ---------------- HEADER ----------------
c1, c2 = st.columns([3,1])
with c1:
    st.markdown(f"<div class='app-header card'><div style='display:flex;align-items:center;gap:12px'><div>{SVG_LOGO}</div><div><div class='brand-name'>VyapariBot • Ultimate</div><div class='subtitle'>Professional AI toolkit for MSMEs — ideas, marketing, pricing & invoices</div></div></div></div>", unsafe_allow_html=True)
with c2:
    # theme buttons (no rerun required; Streamlit reruns on interaction)
    if st.button("Dark"):
        st.session_state.theme = "dark"
    if st.button("Light"):
        st.session_state.theme = "light"

# Re-apply CSS if theme changed (Streamlit will rerun due to widget interaction)
if st.session_state.theme == "light":
    st.markdown(f"<style>{BASE_CSS}{LIGHT_VARS}</style>", unsafe_allow_html=True)
else:
    st.markdown(f"<style>{BASE_CSS}{DARK_VARS}</style>", unsafe_allow_html=True)

# ---------------- SIDEBAR (tools) ----------------
st.sidebar.markdown("## Tools")
tool = st.sidebar.radio("", [
    "💡 Business Ideas",
    "🎨 Branding",
    "📝 One-Page Plan",
    "💰 Profit Calculator",
    "🚀 Product Finder",
    "📣 Marketing Kit",
    "📨 Messages",
    "📲 App Suggestions",
    "🧾 Invoice Creator",
    "💬 Customer Replies",
    "🔎 Competitor SWOT",
    "📆 7-day Planner",
    "⚙️ Settings"
])
st.sidebar.markdown("---")
if st.sidebar.button("Clear history"):
    st.session_state.history = []
    st.sidebar.success("Cleared")
st.sidebar.markdown("**Recent outputs**")
if st.session_state.get("history"):
    for h in st.session_state.history[:6]:
        st.sidebar.markdown(f"- **{h['title']}** • {h['time']}")

# ---------------- MAIN UI ----------------
main_col, side_col = st.columns([3,1])
with main_col:
    # Business Ideas
    if tool.startswith("💡"):
        st.markdown("<div class='card'><div class='tool-title'>💡 Business Idea Generator</div><div class='small-muted'>Generate 3 focused business ideas tailored to your inputs.</div></div>", unsafe_allow_html=True)
        left, right = st.columns([2,1])
        with left:
            skills = st.text_input("Skills / experience (comma separated)")
            budget = st.text_input("Budget (INR) — optional")
            location = st.text_input("Location / city — optional")
            niche = st.text_input("Preferred niche — optional")
            extra = st.text_area("Anything else? (audience, hours)", height=100)
            simulate = st.checkbox("Show typing animation", value=True)
            if st.button("Generate 3 ideas"):
                ph = thinking_placeholder()
                prompt = f"You are a practical Indian business advisor. Provide 3 unique low-cost, high-probability business ideas for Skills: {skills}; Budget: {budget}; Location: {location}; Niche: {niche}; Extra: {extra}. For each: 1-line description; why it works in India (2025); 5 starter steps; 30-day revenue plan."
                out = ask_ai(prompt, max_tokens=700)
                ph.empty()
                parts = split_to_cards(out)
                if not parts:
                    render_card("Result", out)
                else:
                    for i,p in enumerate(parts,1):
                        render_card(f"Idea #{i}", p)
                push_history("Business Ideas", out)
        with right:
            st.markdown("<div class='card'><div style='font-weight:600'>Tips</div><div class='small-muted' style='margin-top:8px'>Be specific (budget, location, time). Use download to save results.</div></div>", unsafe_allow_html=True)

    # Branding
    elif tool.startswith("🎨"):
        st.markdown("<div class='card'><div class='tool-title'>🎨 Name & Branding</div><div class='small-muted'>Generate names, slogans and brand prompts.</div></div>", unsafe_allow_html=True)
        keyword = st.text_input("Business keyword (e.g., tiffin, kurti)")
        vibe = st.selectbox("Brand vibe", ["Modern","Traditional","Friendly","Luxury","Playful"])
        if st.button("Generate brand kit"):
            ph = thinking_placeholder()
            prompt = f"Suggest 8 creative business names and a short branding kit for a {vibe.lower()} {keyword} business in India. For each: 1-line slogan, short domain-friendly name, 3-color hex palette, font suggestion, and a logo prompt. Add 3 taglines and a 2-line brand story."
            out = ask_ai(prompt, max_tokens=600)
            ph.empty()
            parts = split_to_cards(out)
            for i,p in enumerate(parts,1):
                render_card(f"Brand option #{i}", p)
            push_history("Branding", out)

    # One-Page Plan
    elif tool.startswith("📝"):
        st.markdown("<div class='card'><div class='tool-title'>📝 One-Page Business Plan</div></div>", unsafe_allow_html=True)
        idea = st.text_area("Describe your idea (short)", height=120)
        audience = st.text_input("Target customer (one line)")
        if st.button("Create plan"):
            ph = thinking_placeholder()
            prompt = f"Write a concise one-page business plan for: {idea}. Target customer: {audience}. Include summary, market, 3 marketing channels, revenue model, break-even and 5 starter steps."
            out = ask_ai(prompt, max_tokens=700)
            ph.empty()
            render_card("One-Page Plan", out)
            push_history("One-Page Plan", out)

    # Profit Calculator
    elif tool.startswith("💰"):
        st.markdown("<div class='card'><div class='tool-title'>💰 Profit & Pricing Calculator</div></div>", unsafe_allow_html=True)
        price = st.number_input("Selling price per unit (₹)", value=199.0)
        cost = st.number_input("Cost per unit (₹)", value=70.0)
        units = st.number_input("Units sold/month", value=100)
        other = st.number_input("Other monthly costs (rent/ads) ₹", value=2000.0)
        if st.button("Calculate"):
            revenue = price * units
            cogs = cost * units
            profit = revenue - cogs - other
            margin = (profit / revenue * 100) if revenue else 0
            out = f"Monthly Revenue: ₹{revenue:,.2f}\nMonthly Profit: ₹{profit:,.2f}\nProfit margin: {margin:.2f}%"
            render_card("Profit Summary", out, )
            buf = StringIO()
            w = csv.writer(buf)
            w.writerow(["price","cost","units","other","revenue","profit","margin"])
            w.writerow([price, cost, units, other, revenue, profit, margin])
            safe_download("📥 Download CSV", buf.getvalue(), "pricing.csv", mime="text/csv")
            push_history("Profit Calc", out)

    # Product Finder
    elif tool.startswith("🚀"):
        st.markdown("<div class='card'><div class='tool-title'>🚀 Product Finder</div><div class='small-muted'>Trending product ideas.</div></div>", unsafe_allow_html=True)
        niche = st.text_input("Niche / keyword")
        market = st.selectbox("Target market", ["India","Global","Both"])
        if st.button("Find products"):
            ph = thinking_placeholder()
            prompt = f"Suggest 6 trending product ideas for niche {niche} targeting {market}. For each: sourcing tip, likely margin, and 1-line shipping note."
            out = ask_ai(prompt, max_tokens=600)
            ph.empty()
            parts = split_to_cards(out)
            for i,p in enumerate(parts,1):
                render_card(f"Product #{i}", p)
            push_history("Product Ideas", out)

    # Marketing Kit
    elif tool.startswith("📣"):
        st.markdown("<div class='card'><div class='tool-title'>📣 Marketing Assistant</div></div>", unsafe_allow_html=True)
        product = st.text_input("Product / service")
        platforms = st.multiselect("Platforms", ["Instagram","WhatsApp","Facebook","YouTube","Threads","LinkedIn"], default=["Instagram","WhatsApp"])
        tone = st.selectbox("Tone", ["Persuasive","Friendly","Professional","Funny"])
        if st.button("Generate kit"):
            ph = thinking_placeholder()
            prompt = f"For {product}. Platforms: {', '.join(platforms)}. Tone: {tone}. Provide 5 captions/hooks, 5 WhatsApp messages, 5 ad headline+description combos and a 30-day one-line content calendar."
            out = ask_ai(prompt, max_tokens=900)
            ph.empty()
            parts = split_to_cards(out)
            for i,p in enumerate(parts,1):
                render_card(f"Marketing section #{i}", p)
            push_history("Marketing Kit", out)

    # Messages
    elif tool.startswith("📨"):
        st.markdown("<div class='card'><div class='tool-title'>📨 Email & WhatsApp Writer</div></div>", unsafe_allow_html=True)
        audience = st.text_input("Audience (customer/investor/supplier)")
        purpose = st.text_input("Purpose/subject")
        tone = st.selectbox("Tone", ["Professional","Friendly","Persuasive"])
        details = st.text_area("Key details", height=80)
        if st.button("Generate messages"):
            ph = thinking_placeholder()
            prompt = f"Write a {tone.lower()} email (short) and 4 WhatsApp variations for {audience} about {purpose}. Include: {details}"
            out = ask_ai(prompt, max_tokens=450)
            ph.empty()
            parts = split_to_cards(out)
            for i,p in enumerate(parts,1):
                render_card(f"Message #{i}", p)
            push_history("Messages", out)

    # App Suggestions
    elif tool.startswith("📲"):
        st.markdown("<div class='card'><div class='tool-title'>📲 App & Website Suggestions</div></div>", unsafe_allow_html=True)
        biz = st.text_input("Business type (grocery, tutor, clothing...)")
        if st.button("Suggest features"):
            ph = thinking_placeholder()
            prompt = f"Suggest 8 features for a {biz} web/app to improve sales and retention. For each: 1-line reason and estimated uplift percent."
            out = ask_ai(prompt, max_tokens=450)
            ph.empty()
            parts = split_to_cards(out)
            for i,p in enumerate(parts,1):
                render_card(f"Feature #{i}", p)
            push_history("App Suggestions", out)

    # Invoice Creator
    elif tool.startswith("🧾"):
        st.markdown("<div class='card'><div class='tool-title'>🧾 Invoice & UPI Creator</div></div>", unsafe_allow_html=True)
        cust = st.text_input("Customer name")
        items_raw = st.text_area("Items — one per line: item,qty,rate  (e.g., Kurti,2,499)", height=140)
        upiid = st.text_input("UPI ID (optional)")
        if st.button("Generate invoice"):
            lines=[]; total=0.0
            for l in items_raw.splitlines():
                parts=[p.strip() for p in l.split(",")]
                if len(parts) >= 3:
                    try:
                        name, qty, rate = parts[0], float(parts[1]), float(parts[2])
                    except:
                        continue
                    amt = qty * rate; total += amt
                    lines.append(f"{name} x{int(qty)} @ ₹{rate:.2f} = ₹{amt:.2f}")
            text = f"Invoice for {cust}\n" + "\n".join(lines) + f"\nTotal: ₹{total:.2f}\n"
            if upiid: text += f"Pay via UPI: {upiid}\n"
            render_card("Invoice", text)
            push_history("Invoice", text)

    # Customer Replies
    elif tool.startswith("💬"):
        st.markdown("<div class='card'><div class='tool-title'>💬 Customer Reply Templates</div></div>", unsafe_allow_html=True)
        situation = st.selectbox("Situation", ["Order confirmation","Shipping delay","Return/refund","Price negotiation","Angry customer"])
        language = st.selectbox("Language style", ["Hinglish","Hindi","English"])
        if st.button("Generate templates"):
            ph = thinking_placeholder()
            prompt = f"Write 6 short ready-to-send replies in {language} for: {situation}. Tone: calming and professional."
            out = ask_ai(prompt, max_tokens=350)
            ph.empty()
            parts = split_to_cards(out)
            for i,p in enumerate(parts,1):
                render_card(f"Template #{i}", p)
            push_history("Customer Replies", out)

    # Competitor SWOT
    elif tool.startswith("🔎"):
        st.markdown("<div class='card'><div class='tool-title'>🔎 Competitor SWOT</div></div>", unsafe_allow_html=True)
        competitor = st.text_input("Competitor name or URL")
        if st.button("Analyze"):
            ph = thinking_placeholder()
            prompt = f"Provide SWOT (3 bullets each) for competitor: {competitor}. Add 3 tactical moves to exploit weaknesses."
            out = ask_ai(prompt, max_tokens=450)
            ph.empty()
            parts = split_to_cards(out)
            for i,p in enumerate(parts,1):
                render_card(f"SWOT part #{i}", p)
            push_history("Competitor SWOT", out)

    # 7-day Planner
    elif tool.startswith("📆"):
        st.markdown("<div class='card'><div class='tool-title'>📆 7-day Sales Planner</div></div>", unsafe_allow_html=True)
        business = st.text_input("Your business (one-line)")
        if st.button("Get 7-day plan"):
            ph = thinking_placeholder()
            prompt = f"Give 7 daily micro-tasks to boost sales for: {business}. Also provide 3 low-cost growth hacks and 1 motivational line."
            out = ask_ai(prompt, max_tokens=350)
            ph.empty()
            parts = split_to_cards(out)
            for i,p in enumerate(parts,1):
                render_card(f"Day/Tip #{i}", p)
            push_history("7-day Plan", out)

    # Settings
    elif tool.startswith("⚙️"):
        st.markdown("<div class='card'><div class='tool-title'>⚙️ Settings & API</div></div>", unsafe_allow_html=True)
        st.write("Model in use:", MODEL)
        st.write("API key configured:", "Yes" if OPENROUTER_API_KEY else "No")
        st.markdown("If responses are slow: change MODEL env var to a faster OpenRouter-compatible model or reduce max_tokens.")
        if st.button("Ping model"):
            ph = thinking_placeholder()
            ping = ask_ai("Say one short sentence: Hello from VyapariBot.", max_tokens=40)
            ph.empty()
            render_card("Ping", ping)
            push_history("Ping", ping)

with side_col:
    st.markdown("<div class='card'><div style='font-weight:700'>Session</div></div>", unsafe_allow_html=True)
    if st.session_state.get("history"):
        for item in st.session_state.history[:6]:
            st.markdown(f"**{item['title']}** — {item['time']}")
            st.write(item['content'][:180] + ("..." if len(item['content'])>180 else ""))
    else:
        st.write("No outputs yet. Run a tool to generate results.")

st.markdown("---")
st.markdown("<div class='footer'>VyapariBot • Professional AI toolkit — keep prompts short and specific for best results.</div>", unsafe_allow_html=True)
