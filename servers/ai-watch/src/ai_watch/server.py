from typing import Annotated

from mcp.server import MCPServer
from pydantic import Field

from ai_watch.arxiv import ArxivCategory, Paper, search_papers

mcp = MCPServer("AI Watch", version="0.3.0")


@mcp.tool()
async def search_arxiv(
    keywords: Annotated[
        str,
        Field(
            min_length=1,
            description=(
                "Plain keywords describing the topic, e.g. 'LLM agents' "
                "or 'retrieval augmented generation'. No special syntax."
            ),
        ),
    ],
    category: Annotated[
        ArxivCategory | None,
        Field(
            description=(
                "Optional arXiv category to narrow the search: "
                "cs.AI (artificial intelligence), cs.CL (natural language processing), "
                "cs.LG (machine learning), cs.CV (computer vision), "
                "cs.IR (information retrieval), cs.MA (multi-agent systems), "
                "stat.ML (statistical machine learning)."
            )
        ),
    ] = None,
    max_results: Annotated[
        int,
        Field(ge=1, le=10, description="Number of papers to return. 5 is usually enough."),
    ] = 5,
) -> list[Paper]:
    """Search arXiv for the most recent papers about a topic."""
    return await search_papers(keywords, category, max_results)