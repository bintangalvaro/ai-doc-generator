from pydantic import BaseModel, Field
from enum import Enum
from typing import Optional
from datetime import datetime
import uuid


class DocType(str, Enum):
    API_REFERENCE = "api_reference"
    ARCHITECTURE = "architecture"
    README = "readme"
    GUIDE = "guide"
    DOCSTRING = "docstring"
    CHANGELOG = "changelog"


class DocItem(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4())[:8])
    doc_type: DocType
    title: str
    content: str
    source_file: Optional[str] = None
    language: str = "markdown"
    tokens_used: int = 0


class CodeEntity(BaseModel):
    name: str
    kind: str  # function, class, endpoint, type
    file_path: str
    line: int
    signature: str = ""
    docstring: Optional[str] = None
    body: Optional[str] = None
    params: list[dict] = Field(default_factory=list)
    returns: Optional[str] = None
    decorators: list[str] = Field(default_factory=list)


class DocResult(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4())[:8])
    project_path: str
    items: list[DocItem] = Field(default_factory=list)
    entities_scanned: int = 0
    files_generated: int = 0
    total_tokens: int = 0
    execution_time: float = 0.0
    created_at: datetime = Field(default_factory=datetime.utcnow)
