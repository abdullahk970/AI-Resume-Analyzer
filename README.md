# 📄 AI Resume Analyzer

> An AI-powered Resume Analyzer that compares resumes with job descriptions using semantic search, vector embeddings, and local LLMs to generate ATS-style insights and personalized feedback — all running completely offline.

![Python](https://img.shields.io/badge/Python-3.11-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-green)
![Streamlit](https://img.shields.io/badge/Streamlit-Frontend-red)
![LangChain](https://img.shields.io/badge/LangChain-AI-orange)
![ChromaDB](https://img.shields.io/badge/ChromaDB-VectorDB-purple)
![Ollama](https://img.shields.io/badge/Ollama-Local%20LLM-black)
![License](https://img.shields.io/badge/License-MIT-yellow)

---

# 🚀 Overview

AI Resume Analyzer is a lightweight AI application that evaluates resumes against job descriptions using semantic similarity, vector search, and local language models.

Instead of relying only on keyword matching, the application understands contextual similarities between a candidate's resume and a target job description to provide intelligent ATS-style analysis.

Designed for low-resource systems, the project runs entirely offline using Ollama and requires no cloud AI services.

---

# ✨ Features

* 📄 PDF Resume Parsing
* 🤖 AI-Powered Resume Analysis
* 🎯 ATS Match Score
* 🧠 Semantic Similarity Search
* 📊 Skill Match & Gap Analysis
* 💡 Personalized Improvement Suggestions
* 📚 Local Vector Database with Chroma
* 🔍 Resume Section Retrieval
* ⚡ Lightweight & Offline AI
* 🌐 REST API with FastAPI
* 🖥️ Interactive Streamlit Dashboard

---

# 🏗️ Tech Stack

### Backend

* FastAPI
* Python
* Pydantic
* pdfplumber
* pypdf

### AI & NLP

* LangChain
* Ollama
* Phi
* all-minilm Embeddings

### Vector Database

* ChromaDB

### Frontend

* Streamlit

---

# 🧠 System Workflow

```text
Resume PDF
      │
      ▼
PDF Text Extraction
      │
      ▼
Text Cleaning & Chunking
      │
      ▼
Ollama Embeddings
      │
      ▼
Chroma Vector Database
      │
      ▼
Job Description Embedding
      │
      ▼
Semantic Matching
      │
      ▼
Skill Analysis
      │
      ▼
AI Feedback Generation
      │
      ▼
ATS Score + Recommendations
```

---

# 📂 Project Structure

```text
AI Resume Analyzer/
│
├── backend/
│   ├── api/
│   ├── core/
│   ├── schemas/
│   ├── services/
│   ├── utils/
│   └── main.py
│
├── frontend/
│   └── streamlit_app.py
│
├── data/
│   ├── uploads/
│   └── vector_db/
│
├── scripts/
├── tests/
├── requirements.txt
└── README.md
```

---

# ⚙️ Installation

## Clone Repository

```bash
git clone https://github.com/yourusername/AI-Resume-Analyzer.git

cd AI-Resume-Analyzer
```

---

## Create Virtual Environment

```bash
python -m venv .venv
```

Windows

```bash
.venv\Scripts\activate
```

Linux / macOS

```bash
source .venv/bin/activate
```

---

## Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Install Ollama Models

```bash
ollama pull all-minilm

ollama pull phi
```

Verify installation

```bash
ollama list
```

---

## Run Backend

```bash
uvicorn backend.app.main:app --reload
```

---

## Run Frontend

```bash
streamlit run frontend/streamlit_app.py
```

---

# 📡 API Endpoints

| Method | Endpoint        | Description    |
| ------ | --------------- | -------------- |
| GET    | /api/v1/health  | Health Check   |
| POST   | /api/v1/analyze | Analyze Resume |

---

# 📊 Analysis Output

The analyzer generates:

* ATS Match Score
* Semantic Similarity Score
* Skill Overlap Score
* Matched Skills
* Missing Skills
* Resume Highlights
* Personalized Recommendations
* Overall Assessment

Example Response

```json
{
  "match_score": 86,
  "semantic_score": 0.88,
  "skill_overlap_score": 82,
  "matched_skills": [
    "Python",
    "FastAPI",
    "SQL"
  ],
  "missing_skills": [
    "Docker",
    "AWS"
  ]
}
```

---

# 📸 Screenshots

Add screenshots inside a **screenshots/** folder.

Example

```text
screenshots/
├── home.png
├── analysis.png
├── report.png
```

Display them

```md
![Dashboard](screenshots/home.png)

![Analysis](screenshots/analysis.png)
```

---

# 🎯 Use Cases

* Job Seekers
* Students
* Recruiters
* HR Teams
* Career Coaches
* Resume Optimization
* ATS Resume Evaluation

---

# ⚡ Performance Optimizations

* Lightweight embedding model
* Offline inference with Ollama
* Local Chroma Vector Database
* Configurable chunk limits
* Automatic PDF cleanup
* Low memory footprint
* Modular architecture

---

# 🔮 Future Improvements

* Multi Resume Ranking
* JWT Authentication
* Batch Resume Processing
* Recruiter Dashboard
* Export PDF Reports
* Docker Support
* Kubernetes Deployment
* Multi-LLM Support
* Interview Question Generation

---

# 🤝 Contributing

Contributions are welcome.

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push your branch
5. Open a Pull Request

---
---

# 👨‍💻 Author

**Muhammad Abdullah Khan**

---

## ⭐ Support

If you found this project useful, consider giving it a **Star ⭐** on GitHub.
