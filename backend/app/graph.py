"""
Graph LangGraph — Compilation du workflow médical multi-agents.

Définit et compile le StateGraph avec :
  - Nœuds : supervisor, diagnostic_agent, physician_review, report_agent
  - Edges conditionnels depuis le supervisor
  - Checkpointer SQLite pour la persistance des sessions
  - Compatible LangGraph Studio (langgraph.json)

Workflow :
  START → supervisor → diagnostic_agent (×5 via interrupt)
       → supervisor → physician_review (interrupt)
       → supervisor → report_agent → supervisor → END

⚠️ ACADÉMIQUE UNIQUEMENT
"""

import os
import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator

import aiosqlite
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver

from app.state import MedicalState
from app.nodes.supervisor import supervisor_node, route_supervisor
from app.nodes.diagnostic_agent import diagnostic_agent_node
from app.nodes.physician_review import physician_review_node
from app.nodes.report_agent import report_agent_node
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

# ── Configuration ────────────────────────────────────────────────────────────
SQLITE_DB_PATH = os.environ.get("SQLITE_DB_PATH", "medical_consultations.db")


def build_graph_builder() -> StateGraph:
    """
    Construit le StateGraph sans le compiler (sans checkpointer).
    Utilisé pour la compilation avec différents checkpointers (tests, prod).

    Returns:
        StateGraph configuré avec tous les nœuds et edges
    """
    builder = StateGraph(MedicalState)

    # ── Nœuds agents ─────────────────────────────────────────────────────
    builder.add_node("supervisor", supervisor_node)
    builder.add_node("diagnostic_agent", diagnostic_agent_node)
    builder.add_node("physician_review", physician_review_node)
    builder.add_node("report_agent", report_agent_node)

    # ── Edge de départ ────────────────────────────────────────────────────
    builder.add_edge(START, "supervisor")

    # ── Routing conditionnel depuis le supervisor ─────────────────────────
    # Le supervisor lit state.next et route vers le bon agent
    builder.add_conditional_edges(
        "supervisor",
        route_supervisor,
        {
            "diagnostic_agent": "diagnostic_agent",
            "physician_review": "physician_review",
            "report_agent": "report_agent",
            END: END,
        },
    )

    # ── Retours au supervisor depuis chaque agent ─────────────────────────
    # Chaque agent retourne au supervisor après son exécution
    builder.add_edge("diagnostic_agent", "supervisor")
    builder.add_edge("physician_review", "supervisor")
    builder.add_edge("report_agent", "supervisor")

    logger.info(
        "Graph LangGraph construit : "
        "supervisor → {diagnostic_agent | physician_review | report_agent | END}"
    )

    return builder


def compile_graph(checkpointer) -> any:
    """
    Compile le graph avec un checkpointer fourni.

    Args:
        checkpointer: LangGraph checkpointer (AsyncSqliteSaver, MemorySaver, etc.)

    Returns:
        CompiledStateGraph prêt à l'exécution
    """
    builder = build_graph_builder()
    graph = builder.compile(checkpointer=checkpointer)

    logger.info(f"Graph compilé avec checkpointer: {type(checkpointer).__name__}")
    return graph


@asynccontextmanager
async def get_graph_context() -> AsyncGenerator:
    """
    Context manager asynchrone pour le graph avec SQLite.

    Usage:
        async with get_graph_context() as graph:
            result = await graph.ainvoke(...)

    Yields:
        CompiledStateGraph avec AsyncSqliteSaver
    """
    async with aiosqlite.connect(SQLITE_DB_PATH) as conn:
        checkpointer = AsyncSqliteSaver(conn)
        graph = compile_graph(checkpointer)
        logger.info(f"Graph initialisé avec SQLite: {SQLITE_DB_PATH}")
        yield graph


# ── Initialisation singleton pour FastAPI ────────────────────────────────────
_graph_instance = None
_db_connection = None
_checkpointer_instance = None


async def init_graph() -> any:
    """
    Initialise le graph singleton pour l'application FastAPI.
    Doit être appelé au démarrage (lifespan).

    Returns:
        CompiledStateGraph singleton
    """
    global _graph_instance, _db_connection, _checkpointer_instance

    if _graph_instance is None:
        _db_connection = await aiosqlite.connect(SQLITE_DB_PATH)
        _checkpointer_instance = AsyncSqliteSaver(_db_connection)
        _graph_instance = compile_graph(_checkpointer_instance)
        logger.info(f"Graph singleton initialisé — DB: {SQLITE_DB_PATH}")

    return _graph_instance


async def close_graph():
    """Ferme les connexions du graph singleton."""
    global _graph_instance, _db_connection, _checkpointer_instance
    if _db_connection:
        await _db_connection.close()
        _db_connection = None
        _graph_instance = None
        _checkpointer_instance = None
        logger.info("Graph singleton fermé")


def get_graph() -> any:
    """
    Retourne l'instance singleton du graph.
    Doit être appelé après init_graph().

    Returns:
        CompiledStateGraph ou None si non initialisé
    """
    return _graph_instance
