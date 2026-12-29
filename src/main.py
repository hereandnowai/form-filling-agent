"""Main entry point for the form-filling agent."""

from __future__ import annotations

import argparse
import asyncio
import sys

from src.agents.graphs.job_app_graph import GraphState, create_job_app_graph
from src.agents.nodes.analyze_page import analyze_page_node
from src.agents.nodes.extract_profile import extract_profile_node
from src.agents.nodes.fill_form import fill_form_node
from src.agents.nodes.map_fields import map_fields_node
from src.agents.nodes.validate import validate_node
from src.utils.logger import get_logger

logger = get_logger(__name__)


def build_graph():
    """Build the full job application LangGraph with real node implementations.

    Supports multi-step forms: after ``validate``, the graph checks
    ``state["navigation"]`` — if a "Next" button was detected, it
    loops back to ``analyze_page`` for the next step.  Otherwise it
    proceeds to ``validate_submission`` (or END).
    """
    from langgraph.graph import END, StateGraph

    from src.agents.nodes.validate_submission import validate_submission_node

    graph = StateGraph(GraphState)

    # ---- nodes ----
    graph.add_node("extract_profile", extract_profile_node)
    graph.add_node("analyze_page", analyze_page_node)
    graph.add_node("map_fields", map_fields_node)
    graph.add_node("fill_form", fill_form_node)
    graph.add_node("validate", validate_node)
    graph.add_node("validate_submission", validate_submission_node)

    # ---- edges ----
    graph.set_entry_point("extract_profile")
    graph.add_edge("extract_profile", "analyze_page")
    graph.add_edge("analyze_page", "map_fields")
    graph.add_edge("map_fields", "fill_form")
    graph.add_edge("fill_form", "validate")

    # Conditional: loop if multi-step, else finish
    def _after_validate(state: dict) -> str:
        nav = state.get("navigation", {})
        if nav.get("has_next"):
            logger.info("Multi-step form detected — looping to next page")
            return "analyze_page"
        return "validate_submission"

    graph.add_conditional_edges("validate", _after_validate)
    graph.add_edge("validate_submission", END)

    return graph.compile()


async def run_agent(url: str) -> dict:
    """Run the job application agent for a single URL."""
    logger.info("Starting agent for URL: %s", url)

    app = build_graph()

    initial_state: GraphState = {
        "url": url,
        "user_profile": {},
        "current_step": "init",
        "page_html": "",
        "detected_fields": [],
        "filled_fields": [],
        "submission_status": "pending",
        "error_message": "",
        "screenshots": [],
        "requires_confirmation": True,
        "navigation": {},
        "platform": "generic",
        "step_count": 0,
    }

    result = await app.ainvoke(initial_state)

    status = result.get("submission_status", "unknown")
    error = result.get("error_message", "")
    filled_count = len([f for f in result.get("filled_fields", []) if f.get("value")])

    logger.info("Agent finished — status: %s, fields filled: %d", status, filled_count)
    if error:
        logger.error("Error: %s", error)

    return result


def main():
    parser = argparse.ArgumentParser(description="Form-Filling AI Agent")
    parser.add_argument("--url", required=True, help="Job application URL to fill")
    parser.add_argument(
        "--no-confirm",
        action="store_true",
        help="Skip confirmation prompt before submission",
    )
    args = parser.parse_args()

    result = asyncio.run(run_agent(args.url))

    # User confirmation before final submission (Constitution III — safety)
    status = result.get("submission_status", "unknown")
    filled = [f for f in result.get("filled_fields", []) if f.get("value")]

    print("\n=== Agent Result ===")
    print(f"Status: {status}")
    print(f"Fields filled: {len(filled)}")
    if filled:
        print("\nFilled fields:")
        for f in filled:
            label = f.get("label") or f.get("name") or f.get("selector", "?")
            print(f"  • {label}: {f['value'][:80]}")

    if result.get("error_message"):
        print(f"\nError: {result['error_message']}")

    if status == "filled" and not args.no_confirm:
        print("\n⚠️  The form has been filled but NOT submitted.")
        answer = input("Do you want to submit? [y/N] ").strip().lower()
        if answer in ("y", "yes"):
            print("Submission confirmed. (Submit logic would execute here.)")
        else:
            print("Submission cancelled by user.")


if __name__ == "__main__":
    main()
