VyapariBot - multi-tool Streamlit project
========================================

How to run:
1. Unzip the project folder.
2. Open Command Prompt and cd into the project folder.
3. Install dependencies (if not installed):
   pip install -r requirements.txt
4. Set your OpenRouter API key (Windows):
   setx OPENROUTER_API_KEY "sk-or-..."
   Then open a new Command Prompt window.
5. Run:
   streamlit run vyapari.py
6. Open browser at http://localhost:8501

Notes:
- The code reads OPENROUTER_API_KEY from environment variables.
- MODEL is set to deepseek/deepseek-chat by default.
- If you prefer, you can directly edit the files to paste your API key (not recommended).
