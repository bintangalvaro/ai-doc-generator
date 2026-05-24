import pytest
from docgen.models import CodeEntity, DocItem, DocType, DocResult
from docgen.scanner import CodeScanner


class TestModels:
    def test_doc_item(self):
        item = DocItem(doc_type=DocType.API_REFERENCE, title="test_func", content="# test_func\nDoes stuff")
        assert item.doc_type == DocType.API_REFERENCE
        assert item.title == "test_func"

    def test_doc_result(self):
        result = DocResult(project_path="./src", entities_scanned=10, files_generated=5)
        assert result.entities_scanned == 10
        assert result.files_generated == 5

    def test_code_entity(self):
        entity = CodeEntity(name="hello", kind="function", file_path="main.py", line=1)
        assert entity.name == "hello"


class TestScanner:
    def test_scan_python(self, tmp_path):
        code = 'def hello(name: str) -> str:\n    """Say hello."""\n    return f"Hello, {name}"\n\nclass Greeter:\n    """A greeter."""\n    def greet(self):\n        pass\n'
        (tmp_path / "main.py").write_text(code)
        scanner = CodeScanner()
        entities = scanner.scan_directory(str(tmp_path))
        names = [e.name for e in entities]
        assert "hello" in names
        assert "Greeter" in names
        hello = next(e for e in entities if e.name == "hello")
        assert hello.kind == "function"
        assert hello.docstring is not None

    def test_scan_typescript(self, tmp_path):
        code = 'export function calc(items: number[]): number {\n    return items.length;\n}\n\nexport class Cart {\n    items: number[] = [];\n}\n'
        (tmp_path / "cart.ts").write_text(code)
        scanner = CodeScanner()
        entities = scanner.scan_directory(str(tmp_path))
        names = [e.name for e in entities]
        assert "calc" in names
        assert "Cart" in names

    def test_scan_empty_dir(self, tmp_path):
        scanner = CodeScanner()
        entities = scanner.scan_directory(str(tmp_path))
        assert entities == []

    def test_ignores_non_code(self, tmp_path):
        (tmp_path / "readme.txt").write_text("not code")
        scanner = CodeScanner()
        entities = scanner.scan_directory(str(tmp_path))
        assert entities == []


class TestStore:
    def test_save_and_stats(self, tmp_path):
        from docgen.store import DocStore
        store = DocStore(str(tmp_path / "test.db"))
        result = DocResult(project_path="./src", entities_scanned=5, total_tokens=1000)
        store.save_result(result)
        stats = store.get_stats()
        assert stats["total_generations"] == 1
        assert stats["total_tokens"] == 1000
        store.close()

    def test_empty_stats(self, tmp_path):
        from docgen.store import DocStore
        store = DocStore(str(tmp_path / "empty.db"))
        stats = store.get_stats()
        assert stats["total_generations"] == 0
        store.close()
