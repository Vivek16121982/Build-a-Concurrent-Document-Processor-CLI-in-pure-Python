import json
from pathlib import Path

data_dir = Path("raw_docs")
data_dir.mkdir(exist_ok=True)

sample_docs = [
    {"id": "doc_1", "title": "Intro to RAG", "content": "Retrieval-Augmented Generation combines search with LLMs.", "tags": ["ai", "rag"]},
    {"id": "doc_2", "title": "Vector DBs", "content": "Embeddings map text into high-dimensional vector space.", "tags": ["vectors"]},
    {"id": "doc_3", "title": "Async Python", "content": "Asyncio prevents I/O bottlenecks during API calls.", "tags": ["python"]},
    {"id": "doc_4", "title": "Broken Doc - Empty Content", "content": "   ", "tags": ["error"]},
    {"id": "doc_5", "title": "Prompt Engineering", "content": "Structured outputs force models to return valid JSON.", "tags": ["llm"]},
    {"id": "doc_6", "title": "Tokenization", "content": "LLMs read sub-word tokens rather than raw characters.", "tags": ["nlp"]},
    {"id": "doc_7", "title": "Fine-Tuning", "content": "LoRA updates a small subset of adapter weights.", "tags": ["training"]},
    {"id": "doc_8", "title": "Agents", "content": "Agents use tools and loops to solve multi-step tasks.", "tags": ["agents"]},
]

for doc in sample_docs:
    file_path = data_dir / f"{doc['id']}.json"
    file_path.write_text(json.dumps(doc, indent=2), encoding="utf-8")

(data_dir / "doc_9.json").write_text("{bad json format: missing quotes", encoding="utf-8")
(data_dir / "doc_10.json").write_text(json.dumps({"id": "doc_10"}), encoding="utf-8")

print(f"Created 10 test files in '{data_dir}/'")