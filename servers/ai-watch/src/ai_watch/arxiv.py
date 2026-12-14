"""Client for the arXiv API."""

import httpx
import xml.etree.ElementTree as ET
from typing import Literal

from pydantic import BaseModel

ARXIV_API_URL = "https://export.arxiv.org/api/query"

NAMESPACES = {
    "atom": "http://www.w3.org/2005/Atom",
    "arxiv": "http://arxiv.org/schemas/atom",
}

ArxivCategory = Literal["cs.AI", "cs.CL", "cs.LG", "cs.CV", "cs.IR", "cs.MA", "stat.ML"]

def build_query(keywords: str, category: str | None = None) -> str:
    """Build an arXiv search query string."""
    parts = [f"all:{word}" for word in keywords.split()]
    if category:
        parts.append(f"cat:{category}")
    return " AND ".join(parts)


async def fetch_arxiv_xml(query: str, max_results: int = 5) -> str:
    """Call the arXiv API and return the raw Atom XML response."""
    params = {
        "search_query": query,
        "max_results": max_results,
        "sortBy": "submittedDate",
        "sortOrder": "descending",
    }
    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.get(ARXIV_API_URL, params=params)
        response.raise_for_status()
        return response.text

class Paper(BaseModel):
    """A paper returned by the arXiv API."""

    arxiv_id: str
    title: str
    authors: list[str]
    published: str
    primary_category: str
    pdf_url: str
    summary: str

def _clean(text: str | None) -> str:
    """Collapse line breaks and repeated spaces into single spaces."""
    return " ".join((text or "").split())


def parse_papers(xml_text: str) -> list[Paper]:
    """Turn an arXiv Atom feed into a list of Paper objects."""
    root = ET.fromstring(xml_text)
    papers = []
    for entry in root.findall("atom:entry", NAMESPACES):
        pdf_link = entry.find("atom:link[@title='pdf']", NAMESPACES)
        category = entry.find("arxiv:primary_category", NAMESPACES)
        papers.append(
            Paper(
                arxiv_id=_clean(entry.findtext("atom:id", "", NAMESPACES)).split("/abs/")[-1],
                title=_clean(entry.findtext("atom:title", "", NAMESPACES)),
                authors=[
                    _clean(author.findtext("atom:name", "", NAMESPACES))
                    for author in entry.findall("atom:author", NAMESPACES)
                ],
                published=entry.findtext("atom:published", "", NAMESPACES)[:10],
                primary_category=category.get("term", "") if category is not None else "",
                pdf_url=pdf_link.get("href", "") if pdf_link is not None else "",
                summary=_clean(entry.findtext("atom:summary", "", NAMESPACES)),
            )
        )
    return papers


async def search_papers(keywords: str, category: ArxivCategory | None, max_results: int = 5) -> list[Paper]:
    """Search arXiv and return the matching papers."""
    query = build_query(keywords, category)
    xml_text = await fetch_arxiv_xml(query, max_results)
    return parse_papers(xml_text)