import json
from .models import CodeEntity, DocItem, DocType
from .llm import LLMClient


API_DOC_SYSTEM = """You are a technical writer specializing in API documentation.
For each code entity, generate clear API documentation with:
1. One-line summary
2. Parameters (name, type, description, default)
3. Return value (type, description)
4. Exceptions/Errors that can be raised
5. Usage example (practical, copy-pasteable)

Output valid JSON:
{"docs": [{"entity": "name", "summary": "what it does", "parameters": [{"name": "x", "type": "int", "description": "desc", "default": "0"}], "returns": {"type": "str", "description": "desc"}, "raises": [{"type": "ValueError", "when": "if x < 0"}], "example": "result = func(42)"}]}"""

GUIDE_SYSTEM = """You are a technical writer who creates clear developer guides.
Write documentation that covers:
1. Overview — what the module/project does and why
2. Architecture — how components connect
3. Setup — installation and configuration steps
4. Usage — practical examples with code
5. Common patterns and gotchas
Use clear headings, code blocks, and bullet points."""

DOCSTRING_SYSTEM = """You are a Python docstring expert.
For each function/class, generate a Google-style docstring.
Output valid JSON:
{"docstrings": [{"entity": "func_name", "docstring": "Summary line.\\n\\n    Args:\\n        x: Description.\\n    Returns:\\n        Description."}]}"""


class DocAgents:
    def __init__(self, llm: LLMClient):
        self.llm = llm

    async def generate_api_docs(self, entities: list[CodeEntity]) -> list[DocItem]:
        prompt = self._format_entities(entities)
        try:
            resp, tokens = await self.llm.analyze(prompt, API_DOC_SYSTEM)
            resp = resp.strip()
            if resp.startswith("```"):
                resp = resp.split("\n", 1)[1].rsplit("```", 1)[0]
            data = json.loads(resp)
            items = []
            for doc in data.get("docs", []):
                md = f"### {doc['entity']}\n\n{doc.get('summary', '')}\n\n"
                if doc.get("parameters"):
                    md += "**Parameters:**\n"
                    for p in doc["parameters"]:
                        default = f" (default: `{p.get('default')}`)" if p.get("default") else ""
                        md += f"- `{p['name']}` ({p['type']}): {p['description']}{default}\n"
                if doc.get("returns"):
                    md += f"\n**Returns:** `{doc['returns']['type']}` — {doc['returns']['description']}\n"
                if doc.get("raises"):
                    md += "\n**Raises:**\n"
                    for r in doc["raises"]:
                        md += f"- `{r['type']}`: {r['when']}\n"
                if doc.get("example"):
                    md += f"\n**Example:**\n```python\n{doc['example']}\n```\n"
                items.append(DocItem(doc_type=DocType.API_REFERENCE, title=doc["entity"], content=md, tokens_used=max(1, tokens // max(1, len(data.get("docs", [1]))))))
            return items
        except Exception:
            return []

    async def generate_guide(self, project_name: str, entities: list[CodeEntity]) -> DocItem:
        entity_summary = ", ".join(f"{e.kind}:{e.name}" for e in entities[:30])
        prompt = f"Project: {project_name}\nComponents: {entity_summary}\n\nGenerate a developer guide."
        try:
            resp, tokens = await self.llm.analyze(prompt, GUIDE_SYSTEM)
            return DocItem(doc_type=DocType.GUIDE, title=f"{project_name} Developer Guide", content=resp, tokens_used=tokens)
        except Exception:
            return DocItem(doc_type=DocType.GUIDE, title=f"{project_name} Guide", content="Generation failed.")

    async def generate_docstrings(self, entities: list[CodeEntity]) -> list[DocItem]:
        funcs = [e for e in entities if e.kind in ("function", "class") and not e.docstring]
        if not funcs:
            return []
        prompt = self._format_entities(funcs[:20])
        try:
            resp, tokens = await self.llm.analyze(prompt, DOCSTRING_SYSTEM)
            resp = resp.strip()
            if resp.startswith("```"):
                resp = resp.split("\n", 1)[1].rsplit("```", 1)[0]
            data = json.loads(resp)
            items = []
            for d in data.get("docstrings", []):
                src = next((e.file_path for e in funcs if e.name == d["entity"]), "")
                items.append(DocItem(
                    doc_type=DocType.DOCSTRING, title=d["entity"],
                    content=d["docstring"], source_file=src,
                    tokens_used=max(1, tokens // max(1, len(data.get("docstrings", [1]))))
                ))
            return items
        except Exception:
            return []

    def _format_entities(self, entities: list[CodeEntity]) -> str:
        parts = []
        for e in entities[:30]:
            parts.append(f"[{e.kind}] {e.name} @ {e.file_path}:{e.line}")
            if e.signature:
                parts.append(f"  Signature: {e.signature}")
            if e.docstring:
                parts.append(f"  Docstring: {e.docstring[:200]}")
            parts.append("")
        return "\n".join(parts)
