"""Base LangGraph StateGraph for the job application workflow."""

from __future__ import annotations

from typing import TypedDict

from langgraph.graph import END, StateGraph

from src.utils.logger import get_logger

logger = get_logger(__name__)


class GraphState(TypedDict):
    """Typed state dictionary for the LangGraph workflow."""

    url: str
    user_profile: dict
    current_step: str
    page_html: str
    detected_fields: list[dict]
    filled_fields: list[dict]
    submission_status: str
    error_message: str
    screenshots: list[str]
    requires_confirmation: bool
    navigation: dict  # Output of detect_navigation_buttons
    platform: str  # ATS platform identifier
    step_count: int  # Current step number in multi-step forms


def _default_state() -> GraphState:
    """Return the default initial state."""
    return GraphState(
        url="",
        user_profile={},
        current_step="init",
        page_html="",
        detected_fields=[],
        filled_fields=[],
        submission_status="pending",
        error_message="",
        screenshots=[],
        requires_confirmation=True,
        navigation={},
        platform="generic",
        step_count=0,
    )


def create_job_app_graph() -> StateGraph:
    """Create the base StateGraph skeleton for the job application workflow.

    The graph follows this flow:
        extract_profile -> analyze_page -> map_fields -> fill_form -> validate

    Nodes are added separately and wired here.
    """
    graph = StateGraph(GraphState)

    # Placeholder nodes — replaced by real implementations in later tasks
    def _placeholder(state: GraphState) -> GraphState:
        logger.warning("Placeholder node executed — replace with real implementation")
        return state

    graph.add_node("extract_profile", _placeholder)
    graph.add_node("analyze_page", _placeholder)
    graph.add_node("map_fields", _placeholder)
    graph.add_node("fill_form", _placeholder)
    graph.add_node("validate", _placeholder)

    # Wire the edges
    graph.set_entry_point("extract_profile")
    graph.add_edge("extract_profile", "analyze_page")
    graph.add_edge("analyze_page", "map_fields")
    graph.add_edge("map_fields", "fill_form")
    graph.add_edge("fill_form", "validate")
    graph.add_edge("validate", END)

    logger.info("Job application graph created with 5 nodes")
    return graph
