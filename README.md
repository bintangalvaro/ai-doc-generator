# AI Documentation Generator

Multi-agent system that automatically generates comprehensive documentation for codebases — API references, architecture guides, README files, and inline docstrings — powered by LLM reasoning.

## Architecture

```
┌──────────────────────────────────────────────┐
│           Doc Generation Pipeline             │
│    (Scanner → Analyzer → Writer → Reviewer)   │
├──────────┬──────────┬──────────┬─────────────┤
│  Code    │  API Doc │  Guide   │  Quality    │
│  Scanner │  Writer  │  Writer  │  Reviewer   │
├──────────┴──────────┴──────────┴─────────────┤
│          LLM Reasoning Layer                  │
│       (MiMo V2.5 / Claude / DeepSeek)        │
└──────────────────────────────────────────────┘
```

## How It Works

1. **Code Scanner** — Parses codebase AST, extracts functions, classes, endpoints, types
2. **API Doc Writer** — Generates OpenAPI-style references with params, returns, errors, examples
3. **Guide Writer** — Creates architecture overviews, setup guides, migration docs
4. **Quality Reviewer** — Checks docs for accuracy, completeness, and clarity
5. **Inline Writer** — Adds/improves docstrings in source code

## Quick Start

```bash
pip install -r requirements.txt

# Generate docs for a directory
python -m docgen --path ./src --output ./docs

# Generate only API reference
python -m docgen --path ./src/api --type api-reference

# Generate and insert inline docstrings
python -m docgen --path ./src --inline
```

## Supported Languages

Python, TypeScript, JavaScript, Go, Rust, Java

## Configuration

```env
MIMO_API_KEY=your_key
LLM_MODEL=mimo-v2.5-pro
OUTPUT_FORMAT=markdown
MAX_PARALLEL_AGENTS=4
```

## Tech Stack

- Python 3.11+, asyncio, Pydantic, AST parsing
- LLM: MiMo V2.5 (primary), Claude Sonnet (review), DeepSeek (generation)
- Next.js dashboard for generation history
- SQLite for doc versioning

## License

MIT
