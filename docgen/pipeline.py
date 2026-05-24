import time
import logging
from .models import DocResult, DocType
from .scanner import CodeScanner
from .agents import DocAgents
from .llm import LLMClient
from .store import DocStore

logger = logging.getLogger(__name__)


class DocPipeline:
    def __init__(self, provider: str = "mimo", db_path: str = "./data/docs.db"):
        self.scanner = CodeScanner()
        self.llm = LLMClient(provider)
        self.agents = DocAgents(self.llm)
        self.store = DocStore(db_path)

    async def generate(self, path: str, doc_types: list[str] = None) -> DocResult:
        start = time.time()
        types = doc_types or ["api_reference", "guide", "docstring"]

        logger.info(f"Scanning {path}...")
        entities = self.scanner.scan_directory(path)
        logger.info(f"Found {len(entities)} code entities")

        items = []

        if "api_reference" in types:
            api_docs = await self.agents.generate_api_docs(entities)
            items.extend(api_docs)
            logger.info(f"Generated {len(api_docs)} API docs")

        if "guide" in types:
            import os
            project_name = os.path.basename(os.path.abspath(path))
            guide = await self.agents.generate_guide(project_name, entities)
            items.append(guide)
            logger.info("Generated developer guide")

        if "docstring" in types:
            docstrings = await self.agents.generate_docstrings(entities)
            items.extend(docstrings)
            logger.info(f"Generated {len(docstrings)} docstrings")

        result = DocResult(
            project_path=path,
            items=items,
            entities_scanned=len(entities),
            files_generated=len(items),
            total_tokens=sum(i.tokens_used for i in items),
            execution_time=round(time.time() - start, 2),
        )

        self.store.save_result(result)
        return result

    async def close(self):
        await self.llm.close()
        self.store.close()
