import re

SKILL_KEYWORDS = {
    "python",
    "java",
    "javascript",
    "typescript",
    "sql",
    "nosql",
    "fastapi",
    "flask",
    "django",
    "streamlit",
    "langchain",
    "llm",
    "pytorch",
    "tensorflow",
    "pandas",
    "numpy",
    "scikit-learn",
    "docker",
    "kubernetes",
    "aws",
    "azure",
    "gcp",
    "git",
    "linux",
    "rest",
    "graphql",
    "microservices",
    "nlp",
    "machine learning",
    "deep learning",
    "prompt engineering",
    "ollama",
    "chroma",
    "faiss",
    "mongodb",
    "postgresql",
    "mysql",
    "redis",
    "rabbitmq",
    "kafka",
    "ci/cd",
    "pytest",
    "unit testing",
    "c++",
    "c#",
    "go",
    "rust",
    "node.js",
}


def normalize_text(text: str) -> str:
    """Normalize whitespace and remove noisy null characters."""
    cleaned = text.replace("\x00", " ")
    cleaned = re.sub(r"[\t\r]+", " ", cleaned)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    cleaned = re.sub(r"[ ]{2,}", " ", cleaned)
    return cleaned.strip()


def chunk_text(text: str, chunk_size: int = 700, overlap: int = 120) -> list[str]:
    """Split long resume text into overlapping chunks for retrieval."""
    if not text:
        return []

    text = normalize_text(text)
    if len(text) <= chunk_size:
        return [text]

    chunks: list[str] = []
    start = 0
    while start < len(text):
        end = min(len(text), start + chunk_size)
        if end < len(text):
            split_at = text.rfind(" ", start, end)
            if split_at > start + int(chunk_size * 0.6):
                end = split_at

        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)

        if end >= len(text):
            break
        start = max(0, end - overlap)

    return chunks


def extract_email(text: str) -> str | None:
    match = re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text)
    return match.group(0) if match else None


def extract_phone(text: str) -> str | None:
    match = re.search(r"(?:\+?\d{1,3}[\s.-]?)?(?:\(?\d{2,4}\)?[\s.-]?)\d{3,4}[\s.-]?\d{3,4}", text)
    return match.group(0) if match else None


def extract_candidate_name(text: str) -> str | None:
    """Use first meaningful line as a lightweight heuristic for candidate name."""
    for raw_line in text.splitlines()[:8]:
        line = raw_line.strip()
        if not line:
            continue
        words = line.split()
        if 1 < len(words) <= 5 and all(token.replace(".", "").isalpha() for token in words):
            lowered = line.lower()
            if "resume" not in lowered and "curriculum" not in lowered:
                return line
    return None


def extract_skills(text: str) -> list[str]:
    lowered = text.lower()
    found: list[str] = []

    for skill in SKILL_KEYWORDS:
        escaped = re.escape(skill)
        escaped = escaped.replace(r"\ ", r"\s+")

        if skill in {"c++", "c#", "node.js", "ci/cd"}:
            pattern = escaped
        else:
            pattern = rf"\b{escaped}\b"

        if re.search(pattern, lowered):
            found.append(skill)

    return sorted(set(found))
