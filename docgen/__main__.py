import asyncio
import click
from rich.console import Console
from rich.table import Table
from .pipeline import DocPipeline

console = Console()


@click.command()
@click.option("--path", "-p", required=True, help="Source directory to document")
@click.option("--type", "-t", "doc_type", multiple=True, help="Doc types: api_reference, guide, docstring")
@click.option("--provider", default="mimo", help="LLM provider")
def main(path, doc_type, provider):
    """Generate documentation for a codebase."""
    asyncio.run(_run(path, list(doc_type) if doc_type else None, provider))


async def _run(path, doc_type, provider):
    pipeline = DocPipeline(provider=provider)
    try:
        result = await pipeline.generate(path, doc_type)
        table = Table(title="Documentation Generated")
        table.add_column("Type", style="cyan")
        table.add_column("Title")
        table.add_column("Tokens", justify="right")
        for item in result.items:
            table.add_row(item.doc_type.value, item.title, str(item.tokens_used))
        console.print(table)
        console.print(f"\nEntities scanned: {result.entities_scanned}")
        console.print(f"Docs generated: {result.files_generated}")
        console.print(f"Total tokens: {result.total_tokens}")
        console.print(f"Time: {result.execution_time}s")
    finally:
        await pipeline.close()


if __name__ == "__main__":
    main()
