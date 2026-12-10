"""Agent 2: given the extracted RFP, searches the approved knowledge library
(DuckDB semantic search tool) for relevant case studies, credentials, resumes
and past proposals, and recommends a costing model grounded in precedent.
"""

import json

from strands import Agent, tool

from model.load import load_model
from pipeline.schemas import CostingRecommendation, ResearchFindings
from pipeline.store import get_connection, semantic_search

COSTING_MODELS = [
    "Fixed Price (Fixed Fee)",
    "Time and Materials (T&M)",
    "Capped Time and Materials (Not-to-Exceed)",
    "Cost-Plus Fixed Fee (CPFF)",
    "Cost-Plus Percentage of Cost (CPPC)",
    "Cost-Plus Incentive Fee (CPIF)",
    "Milestone-Based Pricing",
    "Value-Based Pricing",
    "Retainer",
    "Unit Pricing (Per-Unit / Per-Deliverable)",
    "Dedicated Team",
]

SYSTEM_PROMPT = f"""\
You are a pitch research analyst. You have a `search_knowledge_library` tool \
over an approved library of case studies, credentials, resumes, and past \
proposal responses - every result includes a doc_id and source_path you must \
cite. Never state a claim about past work, expertise, or pricing precedent \
without a matching search result backing it. If a topic has no good matches \
(e.g. top results are all weak/irrelevant), say so explicitly as a gap - do \
not stretch a weak match to look like a fit.

When recommending a costing model, choose only from this fixed list and \
ground your recommendation in costing approaches you actually observed in \
past proposal_response search results:
{chr(10).join('- ' + m for m in COSTING_MODELS)}
"""


def _search_tool(con):
    @tool
    def search_knowledge_library(query: str, doc_types: str = "") -> str:
        """Semantic search over the approved knowledge library.

        Args:
            query: natural-language search query
            doc_types: optional comma-separated filter: credential, proposal_response, resume
        """
        types = [t.strip() for t in doc_types.split(",") if t.strip()] or None
        results = semantic_search(con, query, doc_types=types, top_k=6)
        return json.dumps(
            [
                {
                    "doc_id": r["doc_id"],
                    "doc_type": r["doc_type"],
                    "heading": r["heading"],
                    "client": r["client"],
                    "source_path": r["source_path"],
                    "text": r["text"],
                    "similarity_distance": round(r["distance"], 4),
                }
                for r in results
            ],
            indent=2,
        )

    return search_knowledge_library


def research_topics(topics: list[str]) -> list[ResearchFindings]:
    con = get_connection()
    search_tool = _search_tool(con)
    agent = Agent(model=load_model(), system_prompt=SYSTEM_PROMPT, tools=[search_tool])

    findings = []
    for topic in topics:
        result = agent(
            f"Research evidence for this topic from the knowledge library: {topic}\n"
            "Use the search tool, then return the best 2-4 pieces of evidence "
            "(or a gap_note if nothing suitable exists).",
            structured_output_model=ResearchFindings,
        )
        findings.append(result.structured_output)
    return findings


def recommend_costing(rfp_summary: str) -> CostingRecommendation:
    con = get_connection()
    search_tool = _search_tool(con)
    agent = Agent(model=load_model(), system_prompt=SYSTEM_PROMPT, tools=[search_tool])

    result = agent(
        "Based on this RFP summary, search past proposal_response documents for "
        "pricing/costing precedent, then recommend a costing model.\n\n"
        f"RFP summary:\n{rfp_summary}",
        structured_output_model=CostingRecommendation,
    )
    return result.structured_output


if __name__ == "__main__":
    import sys

    topic = sys.argv[1] if len(sys.argv) > 1 else "email design system and marketing automation"
    for f in research_topics([topic]):
        print(f.model_dump_json(indent=2))
