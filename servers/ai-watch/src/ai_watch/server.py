from typing import Annotated

from mcp.server import MCPServer
from pydantic import Field

from ai_watch.arxiv import Paper, search_papers

mcp = MCPServer("AI Watch", version="0.2.0")


@mcp.tool()
async def search_arxiv(
    query: Annotated[
        str,
        Field(
            description=(
                "arXiv search query using field prefixes: ti (title), au (author), "
                "abs (abstract), cat (category), all (all fields). "
                "Examples: 'all:\"model context protocol\"', 'cat:cs.CL', 'au:hinton'."
            )
        ),
    ],
    max_results: Annotated[
        int, Field(ge=1, le=20, description="Maximum number of papers to return.")
    ] = 5,
) -> list[Paper]:
    """Search arXiv for the most recent papers matching a query."""
    return await search_papers(query, max_results)