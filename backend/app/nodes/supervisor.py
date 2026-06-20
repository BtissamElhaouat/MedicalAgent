"""
Supervisor Agent — Orchestre le workflow médical multi-agents.

Responsabilités :
  - Lire l'état courant du workflow
  - Décider du prochain agent à activer
  - Retourner la décision de routing via state.next

Logique de routing :
  START → diagnostic_agent (collecte des 5 questions)
  diagnostic_agent (×5) → physician_review (revue médecin)
  physician_review → report_agent (génération rapport)
  report_agent → END

⚠️ ACADÉMIQUE UNIQUEMENT
"""

import logging
from app.state import MedicalState

logger = logging.getLogger(__name__)


def supervisor_node(state: MedicalState) -> dict:
    """
    Nœud Supervisor — Orchestre le workflow médical.

    Analyse l'état courant et détermine le prochain agent.
    Le routing est déterministe et basé sur l'avancement du workflow.

    Args:
        state: État complet du workflow médical

    Returns:
        Dict avec la clé `next` indiquant le prochain nœud
    """
    diagnostic_summary = state.get("diagnostic_summary", "")
    physician_treatment = state.get("physician_treatment", "")
    final_report = state.get("final_report", "")
    question_count = state.get("question_count", 0)
    current_next = state.get("next", "")

    # ── Logique de routing supervisor ─────────────────────────────────────
    if final_report:
        # Rapport final généré → fin du workflow
        next_node = "__end__"
        logger.info("SUPERVISOR → END (rapport final disponible)")

    elif physician_treatment and not final_report:
        # Médecin a donné son avis → générer le rapport
        next_node = "report_agent"
        logger.info("SUPERVISOR → report_agent (traitement médecin disponible)")

    elif diagnostic_summary and not physician_treatment:
        # Synthèse disponible → revue médecin requise
        next_node = "physician_review"
        logger.info("SUPERVISOR → physician_review (synthèse disponible)")

    elif question_count < 5 or current_next == "diagnostic_agent":
        # Collecte des symptômes en cours
        next_node = "diagnostic_agent"
        logger.info(f"SUPERVISOR → diagnostic_agent (question {question_count + 1}/5)")

    else:
        # Fallback : retour au diagnostic agent
        next_node = "diagnostic_agent"
        logger.warning(f"SUPERVISOR → diagnostic_agent (fallback, état: {state.get('status')})")

    return {"next": next_node}


def route_supervisor(state: MedicalState) -> str:
    """
    Fonction de routing conditionnel depuis le Supervisor.

    Utilisée par LangGraph add_conditional_edges() pour router
    vers le bon nœud après le passage par le supervisor.

    Args:
        state: État courant du workflow

    Returns:
        Nom du prochain nœud (str) ou END
    """
    from langgraph.graph import END

    next_node = state.get("next", "diagnostic_agent")

    if next_node in ["__end__", "end", END]:
        return END

    # Valider que le nœud cible est valide
    valid_nodes = {"diagnostic_agent", "physician_review", "report_agent"}
    if next_node not in valid_nodes:
        logger.error(f"Nœud invalide: '{next_node}' — fallback vers diagnostic_agent")
        return "diagnostic_agent"

    return next_node
