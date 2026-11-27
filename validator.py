import json
from pathlib import Path
from pydantic import BaseModel, Field, ValidationError, field_validator


class DocumentSchema(BaseModel):
    id: str
    title: str = Field(min_length=1)
    content: str
    tags: list[str] = Field(default_factory=list)

    @field_validator("content")
    @classmethod
    def content_must_not_be_blank(cls, v: str) -> str:
        cleaned = v.strip()
        if not cleaned:
            raise ValueError("Document content cannot be empty or whitespace")
        return cleaned


def load_and_validate_docs(folder_path: str) -> list[DocumentSchema]:
    valid_docs: list[DocumentSchema] = []
    folder = Path(folder_path)

    for file_path in sorted(folder.glob("*.json")):
        try:
            raw_text = file_path.read_text(encoding="utf-8")
            data = json.loads(raw_text)
            doc = DocumentSchema(**data)
            valid_docs.append(doc)
        except json.JSONDecodeError:
            print(f"[SKIP] {file_path.name}: Invalid JSON syntax")
        except ValidationError as e:
            err_msg = e.errors()[0]["msg"]
            print(f"[SKIP] {file_path.name}: Validation failed -> {err_msg}")

    return valid_docs


if __name__ == "__main__":
    docs = load_and_validate_docs("raw_docs")
    print(f"\nSuccessfully validated {len(docs)} documents.")