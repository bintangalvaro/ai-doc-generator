import os
import re
from pathlib import Path
from .models import CodeEntity

LANG_EXTS = {
    ".py": "python", ".ts": "typescript", ".tsx": "typescript",
    ".js": "javascript", ".jsx": "javascript", ".go": "go",
    ".rs": "rust", ".java": "java",
}

SKIP_DIRS = {"node_modules", ".git", "__pycache__", ".venv", "venv", "dist", "build", ".next"}


class CodeScanner:
    def scan_directory(self, path: str) -> list[CodeEntity]:
        entities = []
        for root, dirs, files in os.walk(path):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
            for f in files:
                fp = os.path.join(root, f)
                ext = Path(f).suffix
                lang = LANG_EXTS.get(ext)
                if lang:
                    entities.extend(self._parse_file(fp, lang))
        return entities

    def _parse_file(self, path, lang):
        try:
            with open(path, "r", errors="ignore") as fh:
                content = fh.read()
        except Exception:
            return []
        if lang == "python":
            return self._parse_python(path, content)
        elif lang in ("typescript", "javascript"):
            return self._parse_js_ts(path, content)
        return []

    def _parse_python(self, path, content):
        entities = []
        lines = content.split("\n")
        for i, line in enumerate(lines):
            stripped = line.strip()
            match = re.match(r"^(async\s+)?def\s+(\w+)\s*\(([^)]*)\)", stripped)
            if match:
                sig = stripped.split(":")[0]
                ds = self._extract_docstring(lines, i + 1)
                entities.append(CodeEntity(name=match.group(2), kind="function", file_path=path, line=i+1, signature=sig, docstring=ds))
            match = re.match(r"^class\s+(\w+)(?:\([^)]*\))?\s*:", stripped)
            if match:
                ds = self._extract_docstring(lines, i + 1)
                entities.append(CodeEntity(name=match.group(1), kind="class", file_path=path, line=i+1, docstring=ds))
        return entities

    def _parse_js_ts(self, path, content):
        entities = []
        lines = content.split("\n")
        for i, line in enumerate(lines):
            stripped = line.strip()
            match = re.match(r"export\s+(?:async\s+)?function\s+(\w+)", stripped)
            if not match:
                match = re.match(r"(?:async\s+)?function\s+(\w+)", stripped)
            if match:
                entities.append(CodeEntity(name=match.group(1), kind="function", file_path=path, line=i+1, signature=stripped[:80]))
            match = re.match(r"(?:export\s+)?class\s+(\w+)", stripped)
            if match:
                entities.append(CodeEntity(name=match.group(1), kind="class", file_path=path, line=i+1))
        return entities

    def _extract_docstring(self, lines, start):
        if start >= len(lines):
            return ""
        next_line = lines[start].strip()
        for q in ['"""', "'''"]:
            if next_line.startswith(q):
                if next_line.endswith(q) and len(next_line) > 6:
                    return next_line[3:-3]
                doc_lines = [next_line[3:]]
                for j in range(start + 1, min(start + 20, len(lines))):
                    if lines[j].strip().endswith(q):
                        doc_lines.append(lines[j].strip()[:-3])
                        break
                    doc_lines.append(lines[j].strip())
                return " ".join(doc_lines)
        return ""
