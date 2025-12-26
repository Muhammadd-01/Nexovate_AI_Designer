# Nexovate Creative Intelligence System

AI-powered creative content generation for social media marketing.

## Features

- 🧠 **Brand Brain** - Enforces Nexovate brand guidelines on all outputs
- 🎨 **Pattern Engine** - Learns effective content patterns (never copies)
- 🎯 **Intent Understanding** - Parses natural language requests
- 📱 **Multi-Platform** - Instagram, Facebook, Twitter/X support
- 🖼️ **Asset Guidance** - Stable Diffusion prompts & Figma specs

## Tech Stack

- **Backend**: Python + FastAPI
- **Database**: SQLite (dev) / PostgreSQL (prod)
- **Vector DB**: FAISS
- **LLM**: Ollama + Mistral (local, free)
- **Frontend**: Streamlit dashboard

## Quick Start

### 1. Install Dependencies

```bash
cd backend
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

### 2. Install Ollama (Local LLM)

Download from [ollama.ai](https://ollama.ai), then:
```bash
ollama pull mistral
```

### 3. Run Backend

```bash
cd backend
uvicorn app.main:app --reload
```

### 4. Run Dashboard

```bash
cd frontend
streamlit run app.py
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/generate` | Generate content from prompt |
| GET | `/patterns` | List all content patterns |
| POST | `/patterns` | Add new pattern |
| GET | `/brand/rules` | Get brand guidelines |

## Project Structure

```
nexovate-creative-ai/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI entry
│   │   ├── config.py            # Configuration
│   │   ├── modules/             # Core modules
│   │   ├── prompts/             # LLM prompts
│   │   └── data/                # Brand rules, patterns
│   └── requirements.txt
├── frontend/
│   └── app.py                   # Streamlit dashboard
└── README.md
```

## License

MIT License - Free for commercial use
