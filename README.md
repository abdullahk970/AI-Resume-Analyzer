# 📄 AI Resume Analyzer

> An AI-powered resume analysis application that compares resumes with job descriptions using semantic similarity, embeddings, vector search, and local LLM inference.

![Python](https://img.shields.io/badge/Python-3.11-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-green)
![Streamlit](https://img.shields.io/badge/Streamlit-Frontend-red)
![LangChain](https://img.shields.io/badge/LangChain-AI-orange)
![ChromaDB](https://img.shields.io/badge/ChromaDB-VectorDB-purple)
![Ollama](https://img.shields.io/badge/Ollama-Local%20LLM-black)

---

## 📌 Overview

AI Resume Analyzer is an AI application designed to analyze resumes against job descriptions.

Instead of relying only on exact keyword matching, the system uses **semantic representations and vector search** to identify relationships between resume content and job requirements.

The application combines:

* PDF resume processing
* text extraction
* embeddings
* vector search
* semantic matching
* skill analysis
* LLM-generated feedback

The project is designed around local AI components and can be configured to use Ollama for model inference.

---

## 🎯 Problem

Traditional resume screening can rely heavily on keyword matching.

This project explores a semantic approach where resume content is represented as embeddings and compared with job requirements to identify:

* relevant skills
* missing skills
* related experience
* potentially important resume improvements

The goal is to provide **AI-assisted resume analysis**, not to replace professional recruitment or ATS systems.

---

## ✨ Features

* 📄 PDF resume parsing
* 🤖 AI-assisted resume analysis
* 🎯 Job description matching
* 🧠 Semantic similarity search
* 🔎 Vector-based retrieval
* 📊 Skill overlap analysis
* 💡 Personalized improvement suggestions
* 📚 ChromaDB vector storage
* ⚡ FastAPI backend
* 🖥️ Streamlit interface
* 🏠 Local LLM inference with Ollama

---

## 🏗️ System Architecture

```text
Resume PDF
    │
    ▼
PDF Text Extraction
    │
    ▼
Text Cleaning
    │
    ▼
Chunking
    │
    ▼
Embedding Generation
    │
    ▼
ChromaDB
    │
    ├───────────────┐
    │               │
    ▼               ▼
Resume Content   Job Description
    │               │
    └───────┬───────┘
            ▼
     Semantic Matching
            │
            ▼
      Skill Analysis
            │
            ▼
      LLM Feedback
            │
            ▼
   Analysis & Recommendations
```

---

## 🧠 How It Works

### 1. Resume Processing

The uploaded PDF is processed and converted into text.

### 2. Text Preparation

Extracted content is cleaned and divided into manageable text segments.

### 3. Embedding Generation

Resume content is converted into vector representations so that semantically related content can be compared.

### 4. Vector Storage

Embeddings are stored and retrieved through ChromaDB.

### 5. Job Matching

The job description is processed and compared with relevant resume content using semantic similarity.

### 6. Skill Analysis

The application identifies relevant and potentially missing skills based on the available resume and job information.

### 7. AI Feedback

The LLM is used to generate human-readable analysis and improvement suggestions.

---

## 🛠️ Tech Stack

### Backend

* Python
* FastAPI
* Pydantic
* pdfplumber
* pypdf

### AI / NLP

* LangChain
* Ollama
* Phi
* all-MiniLM embeddings

### Vector Database

* ChromaDB

### Frontend

* Streamlit

---

## 📂 Project Structure

```text
AI-Resume-Analyzer/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── schemas/
│   │   ├── services/
│   │   └── main.py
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

## ⚙️ Getting Started

### Prerequisites

Install:

* Python 3.11+
* Ollama
* Git

---

### 1. Clone the Repository

```bash
git clone https://github.com/abdullahk970/AI-Resume-Analyzer.git

cd AI-Resume-Analyzer
```

---

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

#### Windows

```bash
.venv\Scripts\activate
```

#### Linux / macOS

```bash
source .venv/bin/activate
```

---

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

---

### 4. Configure Ollama

Start Ollama and make the required models available locally.

Example:

```bash
ollama pull all-minilm
ollama pull phi
```

Verify installed models:

```bash
ollama list
```

> Model names should match the configuration used by the current application.

---

### 5. Start the Backend

```bash
uvicorn backend.app.main:app --reload
```

---

### 6. Start the Frontend

Open another terminal:

```bash
streamlit run frontend/streamlit_app.py
```

Use the local URL displayed by Streamlit.

---

## 📡 API

The current application exposes endpoints for health checking and resume analysis.

| Method | Endpoint          | Purpose                    |
| ------ | ----------------- | -------------------------- |
| GET    | `/api/v1/health`  | Backend health check       |
| POST   | `/api/v1/analyze` | Analyze resume information |

> Exact request and response schemas depend on the current backend implementation.

---

## 📊 Analysis Output

The application is designed to generate information such as:

* Resume/job semantic similarity
* Relevant skills
* Missing or potentially relevant skills
* Resume observations
* Improvement suggestions
* Overall analysis

Example structure:

```json
{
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

> Example values are illustrative. No benchmark score is claimed unless it has been measured against a defined evaluation dataset.

---

## 🧪 Evaluation

A useful next step for this project is to evaluate the matching system on a fixed dataset of resumes and job descriptions.

Potential evaluation areas include:

* Semantic matching quality
* Skill extraction precision
* Skill extraction recall
* Ranking quality
* False-positive rate
* Consistency of generated feedback

No numerical benchmark is presented here until the evaluation methodology and dataset are defined.

---

## 🔐 Security & Privacy

Because resumes can contain personal information, production deployments should consider:

* secure file handling
* validation of uploaded files
* safe temporary-file cleanup
* access control
* protection of stored vector data
* avoiding sensitive information in logs
* secure configuration of API services

Do not commit private resumes, credentials, or secrets to the repository.

---

## ⚠️ Limitations

The system has several limitations:

* Semantic similarity does not guarantee that a candidate is actually qualified for a role.
* AI-generated recommendations may contain incorrect or incomplete suggestions.
* Results depend on the selected embedding and language models.
* Resume parsing quality depends on the structure of the uploaded document.
* A semantic match score should not be treated as an official ATS score.
* Local model performance depends on the available system resources.

---

## 🔮 Future Improvements

Potential improvements include:

* Evaluation dataset and benchmark suite
* Better skill extraction
* Resume ranking across multiple candidates
* Batch processing
* Authentication
* PDF report generation
* Docker-based deployment
* Improved model configuration
* More robust resume parsing
* Interview-question generation
* Production monitoring and logging

---

## 🤝 Contributing

Contributions are welcome.

1. Fork the repository.
2. Create a feature branch.
3. Make your changes.
4. Test the changes.
5. Commit and push your branch.
6. Open a Pull Request.

---

## 👨‍💻 Author

**Muhammad Abdullah Khan**

* GitHub: [abdullahk970](https://github.com/abdullahk970)
* LinkedIn: [Muhammad Abdullah Khan](https://www.linkedin.com/in/muhammad-abdullah-khan-9b0980316?utm_source=share_via&utm_content=profile&utm_medium=member_android)

---

## 📄 License

This project is licensed under the MIT License.
