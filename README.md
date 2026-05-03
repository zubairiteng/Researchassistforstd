# ResearchAssist AI - Streamlit Version

A complete Streamlit-only Generative AI research assistant for students and PhD scholars.

## Features

- Research topic suggestions
- Research design generation
- Academic writing assistant
- AI humanizer
- Transparent AI-likelihood heuristic
- PDF upload and paper quality scoring
- JSON and text downloads

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env
```

Add your Gemini API key in `.env`:

```bash
GEMINI_API_KEY=your_key_here
```

## Run

```bash
streamlit run streamlit_app.py
```

Then open the URL shown by Streamlit, usually:

```text
http://localhost:8501
```
