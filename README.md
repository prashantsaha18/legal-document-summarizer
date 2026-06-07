# ⚖ LexBrief — Indian Legal Document Summarizer

AI-powered summarization of Indian court judgements using Gemini 1.5 Flash.

## Features

- **Multiple summary types** — Comprehensive brief, Quick digest, Headnotes, Ratio Decidendi, Obiter Dicta
- **3 input methods** — Upload PDF, paste text, or fetch from Indian Kanoon URL
- **Legal domain awareness** — Constitutional, Criminal, Civil, IP, Tax, Labour, etc.
- **Follow-up Q&A** — Ask questions about the loaded judgement
- **Citation detection** — Auto-detects SCC, AIR, SCR citations
- **Download** — Export summary as .txt

## Setup & Deploy

### Local

```bash
pip install -r requirements.txt
streamlit run app.py
```

### Streamlit Community Cloud

1. Push this folder to a GitHub repo
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect your repo, set `app.py` as the main file
4. No secrets needed — API key is entered in the sidebar UI at runtime

## Usage

1. Enter your **Gemini API key** in the sidebar (get one free at aistudio.google.com)
2. Choose **Summary Type** and **Output Format**
3. Load a judgement (PDF upload, paste, or Kanoon URL)
4. Click **Generate Summary**
5. Use the **Follow-up Q&A** to ask specific questions

## Notes

- Supports PDFs up to 50 MB
- Text is truncated at ~28,000 characters for API limits (covers ~100 pages)
- For educational/research use only — not legal advice
